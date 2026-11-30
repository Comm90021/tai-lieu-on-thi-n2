'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { setTimeout: delay } = require('node:timers/promises');

const edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const root = path.resolve(__dirname);
const profile = path.join(root, '.edge_tmp');
const shots = path.join(root, 'shots');
const page = pathToFileURL(path.join(root, '..', 'index.html'));
// This verification opens only the workspace's local file. The host already runs the process in its workspace sandbox.
const flags = ['--headless=new', '--disable-gpu', '--in-process-gpu', '--no-sandbox', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
  '--disable-background-networking', '--disable-component-update', '--user-data-dir=' + profile];

function launch(args) {
  const process = spawn(edge, [...flags, ...args], { windowsHide: true });
  let errors = '';
  process.stderr.on('data', chunk => { errors = (errors + chunk).slice(-5000); });
  return { process, errors: () => errors.trim() };
}

async function removeProfile() {
  if (path.dirname(profile) !== root || path.basename(profile) !== '.edge_tmp') throw new Error('Unexpected Edge profile path');
  const info = await fs.lstat(profile).catch(error => {
    if (error.code !== 'ENOENT') throw error;
  });
  if (!info) return;
  assert.ok(info.isDirectory() && !info.isSymbolicLink(), 'Unexpected Edge profile type');
  assert.equal(path.relative(await fs.realpath(root), await fs.realpath(profile)), '.edge_tmp');
  await fs.rm(profile, { recursive: true, force: true, maxRetries: 7, retryDelay: 250 });
}

async function shutdown(child) {
  if (!child || child.exitCode !== null || child.killed) return;
  const closed = once(child, 'exit').catch(() => {});
  child.kill();
  await Promise.race([closed, delay(2500, null, { ref: false })]);
}

async function openClient(target) {
  const socket = new WebSocket(target);
  await Promise.race([once(socket, 'open'), delay(5000, null, { ref: false }).then(() => { throw new Error('DevTools socket timed out'); })]);
  const pending = new Map();
  let pageError;
  let sequence = 0;
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.method === 'Runtime.exceptionThrown') {
      const info = message.params.exceptionDetails;
      pageError = info.exception?.description || info.text;
    }
    if (!pending.has(message.id)) return;
    const { resolve, reject, timer } = pending.get(message.id);
    pending.delete(message.id);
    clearTimeout(timer);
    if (message.error) reject(new Error(message.error.message));
    else resolve(message.result);
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++sequence;
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(new Error(method + ' timed out'));
    }, 8000);
    pending.set(id, { resolve, reject, timer });
    socket.send(JSON.stringify({ id, method, params }));
  });
  const evaluate = async expression => {
    const result = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text);
    return result.result.value;
  };
  return { send, evaluate, close: () => socket.close(), pageError: () => pageError };
}

async function waitFor(check, message, timeout = 12000) {
  const until = Date.now() + timeout;
  while (Date.now() < until) {
    const value = await check();
    if (value) return value;
    await delay(100);
  }
  throw new Error(message);
}

async function captures() {
  const browser = launch(['--remote-debugging-port=0', 'about:blank']);
  let client;
  let launchError;
  browser.process.on('error', error => { launchError = error; });
  try {
    const port = await waitFor(async () => {
      if (launchError) throw launchError;
      if (browser.process.exitCode !== null) throw new Error('Edge exited: ' + browser.process.exitCode);
      return fs.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8').then(line => line.split(/\r?\n/)[0], () => null);
    }, 'Edge did not expose DevTools');
    const response = await fetch('http://127.0.0.1:' + port + '/json/list');
    const target = (await response.json()).find(item => item.type === 'page');
    assert.ok(target, 'Edge has no page target');
    client = await openClient(target.webSocketDebuggerUrl);
    const { send, evaluate } = client;
    await send('Page.enable');
    await send('Runtime.enable');
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
    const cases = [
      ['desktop-dau', 1366, 900, 'click("[data-layout=table]")'],
      ['desktop-giua', 1366, 900, 'click("[data-layout=table]"); jump(2000)'],
      ['desktop-chi-tiet', 1366, 900, 'click("[data-layout=table]"); jump(2000); click(".word.focused [data-word-action=detail]")'],
      ['desktop-luoi', 1366, 900, 'click("[data-layout=grid]"); document.querySelector(".word .word-body").click()'],
      ['desktop-toi', 1366, 900, 'click("[data-layout=table]"); click("[data-action=theme]")'],
      ['mobile-bang', 390, 844, 'click("[data-layout=table]")'],
      ['mobile-luoi', 390, 844, 'click("[data-layout=grid]"); document.querySelector(".word .word-body").click()'],
      ['mobile-chi-tiet', 390, 844, 'click("[data-layout=table]"); click(".word.focused [data-word-action=detail]")'],
      ['mobile-cai-dat', 390, 844, 'click("#settings-toggle")'],
      ['mobile-tu-dong', 390, 844, 'click("[data-layout=table]"); preset("meaning"); click("#play")'],
      ['mobile-the', 390, 844, ''],
      ['mobile-the-360', 360, 780, ''],
      ['mobile-the-a150', 390, 844, 'for (let i = 0; i < 3; i++) click("#scale-up")'],
      ['mobile-the-toi', 390, 844, 'click("[data-action=theme]")'],
      ['desktop-the', 1440, 900, ''],
      ['mobile-the-giua', 390, 844, 'jump(2500)']
    ];
    for (const [name, width, height, action] of cases) {
      const url = new URL(page);
      url.searchParams.set('demo', name);
      await emulation(send, width, height);
      await navigate(client, url.href);
      await evaluate('(() => {' + helpers + action + '})()');
      await settle(evaluate);
      if (name === 'mobile-tu-dong') {
        await waitFor(() => evaluate('document.querySelector("#list").scrollTop > 8 && document.querySelector(".word.focused .meaning:not(.mask)")'), 'Auto-scroll must move and reveal for capture');
      }
      const layout = await evaluate('(() => {' + helpers + 'return checkLayout()})()');
      assert.equal(layout.width, width);
      assert.equal(layout.height, height);
      assert.equal(layout.overflow, false, name + ' must fit horizontally');
      if (layout.card) assert.ok(await run(evaluate, 'return noOverlap()'), name + ' cards must not overlap');
      assert.equal(layout.total, 5796);
      assert.ok(layout.nodes > 0 && layout.nodes <= 120);
      if (name.includes('chi-tiet')) assert.equal(layout.detail, true);
      if (name.includes('cai-dat')) assert.equal(layout.settings, true);
      if (name.includes('luoi')) assert.equal(layout.grid, true);
      if (name.includes('toi')) assert.equal(layout.theme, 'dark');
      if (name.includes('giua')) assert.equal(layout.first, layout.card ? 2500 : 2000);
      const { data } = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
      await fs.writeFile(path.join(shots, name + '.png'), Buffer.from(data, 'base64'));
      console.log('OK ' + name + '.png (' + width + '×' + height + ', ' + layout.nodes + ' DOM / ' + layout.total + ' logic, no horizontal overflow)');
    }
    assert.equal(await evaluate('localStorage.length'), 0, 'Demo must not write localStorage');
    await browserChecks(client);
    await client.send('Browser.close').catch(() => {});
  } catch (error) {
    throw new Error([error.stack, client?.pageError(), browser.errors()].filter(Boolean).join('\n'));
  } finally {
    client?.close();
    await shutdown(browser.process);
  }
}

const helpers = String.raw`
  const $ = s => document.querySelector(s);
  const list = $('#list');
  const click = s => $(s).click();
  const jump = n => {
    $('#jump-number').value = n;
    $('#jump').requestSubmit();
  };
  const search = text => {
    $('#search').value = text;
    $('#search').dispatchEvent(new Event('input'));
  };
  const state = id => JSON.parse(localStorage.getItem('n2tv:st') || '{}')[N2TVCORE.wordKey(N2TV.words[id])]?.[0];
  const row = (i = 0) => $('#list .word[data-index="' + i + '"]');
  const first = () => Number($('.word.focused')?.dataset.index) + 1;
  const preset = key => {
    $('#preset-select').value = key;
    $('#preset-select').dispatchEvent(new Event('change'));
  };
  const cards = () => Array.from(list.querySelectorAll('.word'));
  const noOverlap = () => {
    const boxes = cards().map(card => card.getBoundingClientRect());
    return boxes.every((box, i) => !i || box.top >= boxes[i - 1].bottom - 1);
  };
  const rowAtLine = () => {
    const groups = [...$('#spacer').children];
    const boxes = groups.map(group => group.getBoundingClientRect());
    const tops = Float64Array.from([...boxes.map(box => box.top), boxes.at(-1).bottom]);
    const group = groups[N2TVCORE.rowAt(tops, $('#reading-line').getBoundingClientRect().top)];
    return Number(group.firstElementChild.dataset.index) + 1;
  };
  const checkLayout = () => ({
    width: innerWidth, height: innerHeight,
    overflow: document.documentElement.scrollWidth > innerWidth || list.scrollWidth > list.clientWidth ||
      $('#layouts').getBoundingClientRect().right > innerWidth + 1 ||
      $('#tabs').getBoundingClientRect().right > innerWidth + 1 ||
      $('.bottom-actions > :last-child').getBoundingClientRect().right > innerWidth + 1,
    detail: !$('#detail-panel').hidden, settings: $('#settings').classList.contains('open'),
    grid: $('#study').classList.contains('grid-layout'), card: $('#study').classList.contains('card-layout'),
    theme: document.documentElement.dataset.theme,
    total: +list.dataset.total, nodes: list.querySelectorAll('.word').length, first: first()
  });
`;

async function emulation(send, width, height) {
  const mobile = width < 760;
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
  await send('Emulation.setTouchEmulationEnabled', { enabled: mobile, maxTouchPoints: 1 });
}

async function navigate({ send, evaluate }, url) {
  const normalizeDrive = value => value.replace(/^(file:\/\/\/)([a-z]):/i, (_, scheme, drive) => scheme + drive.toUpperCase() + ':');
  const navigation = await send('Page.navigate', { url });
  assert.ok(!navigation.errorText, navigation.errorText);
  let current;
  await waitFor(async () => {
    current = await evaluate('[document.readyState, location.href, !!document.querySelector("#list[data-total]")]').catch(() => null);
    return current?.[0] === 'complete' && normalizeDrive(current[1]) === normalizeDrive(url) && current[2];
  }, 'Page did not initialize: ' + url).catch(error => { throw new Error(error.message + ' ' + JSON.stringify(current)); });
}

const settle = evaluate => evaluate('new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))');
const run = (evaluate, code) => evaluate('(() => {' + helpers + code + '})()');

async function browserChecks({ send, evaluate }) {
  await emulation(send, 1366, 900);
  await navigate({ send, evaluate }, page.href);
  const initial = await run(evaluate, 'return checkLayout()');
  assert.equal(initial.total, 5796);
  assert.ok(initial.nodes <= 120);
  await delay(550);
  await run(evaluate, String.raw`
    const keys = [0, 1].map(i => N2TVCORE.wordKey(N2TV.words[i]));
    localStorage.setItem('n2tv:prefs', JSON.stringify({ books: ['M2', 'T25', 'DE'], size: 30 }));
    localStorage.removeItem('n2tv:prefsVersion');
    localStorage.setItem('n2tv:blk', '{}');
    localStorage.setItem('n2tv:undo', '{}');
    localStorage.setItem('n2tv:st', JSON.stringify({ [keys[0]]: [1, 0, 99], [keys[1]]: [2, 8, 99] }));
  `);
  await send('Page.reload');
  await delay(250);
  await waitFor(() => evaluate('!!document.querySelector("#list[data-total]")').catch(() => false), 'Legacy reload');
  assert.deepEqual(await run(evaluate, String.raw`
    const prefs = JSON.parse(localStorage.getItem('n2tv:prefs'));
    return [state(0), state(1), prefs.books.length, 'size' in prefs,
      localStorage.getItem('n2tv:blk'), localStorage.getItem('n2tv:undo'), +list.dataset.total];
  `), [1, 2, 5, false, null, null, 5796]);
  console.log('OK migration (legacy s=1/2, five default sources, old keys and size removed)');

  for (const width of [360, 390]) {
    await emulation(send, width, 844);
    await settle(evaluate);
    assert.equal(await run(evaluate, 'return checkLayout().overflow'), false, 'Card overflow at ' + width);
  }
  const original = await run(evaluate, String.raw`
    const ids = N2TVCORE.queue(N2TVCORE.indexWords(N2TV.words), {}, {
      books: N2TV.books.map(book => book.key), order: 'exam'
    });
    const id = ids.find(id => N2TV.words[id].slice(4, 8).every(Boolean));
    const i = ids.indexOf(id);
    jump(i + 1);
    return { id, i };
  `);
  await settle(evaluate);
  assert.ok(await run(evaluate, `
    const card = row(${original.i});
    return card.dataset.id === '${original.id}' && N2TV.words[${original.id}].slice(4, 8).every(value => card.innerText.includes(value)) &&
      [card, ...card.querySelectorAll('*')].every(node => node.scrollWidth <= node.clientWidth + 1) && noOverlap();
  `));
  for (const action of ['click("#scale-up")', 'click("#card-density")', 'click("#card-density")',
    'click("[data-layout=table]")', 'click("[data-layout=grid]")', 'click("[data-layout=card]")']) {
    await run(evaluate, action);
    await settle(evaluate);
    assert.equal(await run(evaluate, 'return +$(".word.focused").dataset.id'), original.id);
  }
  console.log('OK cards at 360/390 px (no overflow or overlap, full syn/ant/rel/use, scale/fields/layout preserve anchor)');

  await run(evaluate, 'click(".bottom-actions [data-action=top]")');
  const sweep = await evaluate(`(async () => {
    ${helpers}
    let checks = 0;
    for (let step = 0; step < 110 && first() <= 300; step++) {
      list.scrollTop += 1100;
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      if (first() !== rowAtLine() || !noOverlap()) return { checks, mismatch: [first(), rowAtLine()] };
      checks++;
    }
    return { checks, reached: first() };
  })()`);
  assert.ok(sweep.reached > 300, JSON.stringify(sweep));
  await waitFor(() => run(evaluate, String.raw`
    const ids = N2TVCORE.queue(N2TVCORE.indexWords(N2TV.words), {}, {
      books: N2TV.books.map(book => book.key), order: 'exam'
    });
    return ids.slice(0, 300).every(id => state(id) === (id === 0 ? 1 : id === 1 ? 2 : 3));
  `), 'First 300 cards must be tracked as s=3 while preserving known/red states');
  console.log('OK variable-height scrolling (first 300 cards tracked, reading line agrees with rowAt)');
  await run(evaluate, 'click("#scale-down")');
  await emulation(send, 1366, 900);
  await settle(evaluate);

  await run(evaluate, 'jump(5796)');
  await settle(evaluate);
  const last = await run(evaluate, String.raw`
    const books = N2TV.books.map(b => b.key);
    const ids = N2TVCORE.queue(N2TVCORE.indexWords(N2TV.words), {}, { books, order: 'exam' });
    const r = row(ids.length - 1);
    const box = list.getBoundingClientRect();
    return [r.querySelector('.term').textContent, N2TV.words[ids.at(-1)][0],
      r.getBoundingClientRect().top >= box.top && first() === ids.length && rowAtLine() === ids.length];
  `);
  assert.equal(last[0], last[1]);
  assert.ok(last[2]);
  console.log('OK end of list (last word visible: ' + last[0] + ')');

  await run(evaluate, 'jump(2000)');
  await settle(evaluate);
  const crossing = await run(evaluate, String.raw`
    const focus = $('.word.focused');
    const next = row(+focus.dataset.index + 1);
    list.scrollTop += Math.ceil(next.getBoundingClientRect().top - $('#reading-line').getBoundingClientRect().top) + 2;
    return { id: +next.dataset.id, key: new Date().toLocaleDateString('sv-SE') };
  `);
  await waitFor(() => run(evaluate, 'return state(' + crossing.id + ') === 3'), 'Crossed row was not persisted as s=3');
  assert.ok(await evaluate('JSON.parse(localStorage.getItem("n2tv:log"))[' + JSON.stringify(crossing.key) + '].q > 0'));
  console.log('OK reading line (crossing persisted as s=3 and counted in daily q)');

  await run(evaluate, 'jump(2000)');
  const expected = await run(evaluate, 'return [first(), row(first() - 1).dataset.id]');
  await run(evaluate, 'search("かたかな")');
  await waitFor(() => run(evaluate, 'return +list.dataset.total < 5796'), 'Search should filter the active list');
  await run(evaluate, 'search("")');
  await waitFor(() => run(evaluate, 'return first() === 2000 && +list.dataset.total === 5796'), 'Clearing search restores position');
  await send('Page.reload');
  await delay(250);
  await waitFor(() => run(evaluate, 'return !$("#resume").hidden && first() === 2000').catch(() => false), 'Position not restored');
  assert.deepEqual(await run(evaluate, 'return [first(), row(first()-1).dataset.id]'), expected);
  console.log('OK search and reload (restored the same first index and word at #2000)');

  const rail = await run(evaluate, 'const r = $("#fast").getBoundingClientRect(); return { x: r.left + r.width / 2, top: r.top, h: r.height }');
  const ratio = .37;
  const y = rail.top + 15 + (rail.h - 30) * ratio;
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', button: 'left', clickCount: 1, x: rail.x, y: rail.top + 16 });
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', button: 'left', buttons: 1, x: rail.x, y });
  await settle(evaluate);
  assert.ok(Math.abs(await run(evaluate, 'return list.scrollTop / (list.scrollHeight - list.clientHeight)') - ratio) < .01);
  const dragLabel = await run(evaluate, 'return [$("#fast-bubble").textContent, first(), rowAtLine()]');
  assert.match(dragLabel[0], /^#[\d.]+ · /);
  assert.equal(dragLabel[1], dragLabel[2]);
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', button: 'left', clickCount: 1, x: rail.x, y });
  console.log('OK fast scroll (mouse drag by pixel ratio and active reading row)');

  await emulation(send, 390, 844);
  await settle(evaluate);
  await run(evaluate, 'click(".bottom-actions [data-action=top]")');
  const dragResult = await run(evaluate, String.raw`
    const target = row(), before = target.dataset.state;
    for (const [type, clientX] of [['pointerdown', 180], ['pointermove', 60], ['pointerup', 60]]) {
      target.dispatchEvent(new PointerEvent(type, {bubbles: true, pointerType: 'touch', pointerId: 21, clientX, clientY: 60}));
    }
    target.querySelector('.meaning').click();
    const unchanged = before === target.dataset.state;
    target.querySelector('[data-word-action=toggle]').click();
    const red = target.dataset.state;
    target.querySelector('[data-word-action=known]').click();
    return [unchanged, red, target.dataset.state, getComputedStyle(target).touchAction];
  `);
  assert.deepEqual(dragResult, [true, '2', '1', 'auto']);
  console.log('OK card pointer drag and unmasked tap leave status unchanged; ✗ and ✓ work');
  const maskResult = await run(evaluate, String.raw`
    const target = () => row(), tap = () => target().querySelector('.meaning').click();
    click('[data-fields=minimal]');
    const minimal = !target().querySelector('.card-details, .hv') && $('#card-density').textContent === 'Gọn';
    click('#card-density');
    preset('syn');
    const masked = !!target().querySelector('.meaning.mask') &&
      [...target().querySelectorAll('.card-details dd')].every(field => field.matches('.mask'));
    $('#flip-miss').click();
    tap();
    const reveal = !target().querySelector('.mask') && target().dataset.state === '1';
    $('#flip-miss').click();
    tap();
    tap();
    const marked = target().dataset.state === '2';
    preset('all');
    target().querySelector('[data-word-action=known]').click();
    return [minimal, masked, reveal, marked];
  `);
  assert.deepEqual(maskResult, [true, true, true, true]);
  console.log('OK card fields and presets (minimal, syn masking, reveal and optional marking)');
  const mobileRail = await run(evaluate, 'const r = $("#fast").getBoundingClientRect(); return { width: r.width, x: r.left + r.width / 2, top: r.top, h: r.height }');
  assert.ok(mobileRail.width >= 28);
  const touchY = mobileRail.top + 15 + (mobileRail.h - 30) * ratio;
  await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: mobileRail.x, y: mobileRail.top + 16 }] });
  await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: mobileRail.x, y: touchY }] });
  await settle(evaluate);
  await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  assert.ok(Math.abs(await run(evaluate, 'return list.scrollTop / (list.scrollHeight - list.clientHeight)') - ratio) < .01);
  console.log('OK fast scroll (mobile touch scroll ratio and rail ≥ 28 px)');

  await delay(550);
  const red = await run(evaluate, String.raw`
    const expected = Object.values(JSON.parse(localStorage.getItem('n2tv:st'))).filter(([s]) => s === 2).length;
    click('[data-tab=review]');
    const count = +list.dataset.total;
    if (!count) return [expected, count];
    const target = row();
    target.querySelector('[data-word-action=known]').click();
    return [expected, count, +list.dataset.total, target.dataset.state];
  `);
  assert.ok(red[0] > 0);
  assert.deepEqual(red, [red[0], red[0], red[0], '1']);
  await run(evaluate, 'click("[data-tab=all]"); click("[data-tab=review]")');
  assert.equal(await run(evaluate, 'return +list.dataset.total'), red[0] - 1);
  console.log('OK red filter (correct count; known word remains until filter is rebuilt)');

  await run(evaluate, String.raw`
    click('[data-tab=all]');
    click('.bottom-actions [data-action=top]');
    preset('meaning');
    $('#speed').value = '1';
    $('#speed').dispatchEvent(new Event('change'));
    click('#play');
  `);
  await waitFor(() => run(evaluate, 'return list.scrollTop > 0 && $(".word.focused .meaning:not(.mask)") !== null'), 'Auto-scroll should move and reveal', 6000);
  assert.deepEqual(await run(evaluate, `
    const card = $('.word.focused');
    if (card.dataset.state === '2') card.querySelector('[data-word-action=known]').click();
    click('#quick-miss');
    return [card.dataset.state, $('#quick-miss').hidden];
  `), ['2', false]);
  await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: 150, y: 400, deltaX: 0, deltaY: 150 });
  await waitFor(() => run(evaluate, 'return $("#quick-miss").hidden'), 'Manual scroll must pause auto');
  console.log('OK auto-scroll (continuous movement, timed reveal, quick red, manual pause)');

  const timing = await evaluate(`(async () => {
    const native = window.requestAnimationFrame.bind(window);
    const samples = [];
    window.requestAnimationFrame = callback => native(time => {
      const start = performance.now();
      callback(time);
      samples.push(performance.now() - start);
    });
    const list = document.querySelector('#list');
    for (let i = 0; i < 100; i++) {
      list.scrollTop += 45;
      await new Promise(resolve => native(resolve));
    }
    window.requestAnimationFrame = native;
    samples.sort((a, b) => a - b);
    return [samples.length, samples[Math.floor(samples.length * .95)], samples.at(-1)];
  })()`);
  console.log('Virtual update benchmark (Edge, mobile viewport, ' + timing[0] + ' frames): p95 ' +
    timing[1].toFixed(2) + ' ms; max ' + timing[2].toFixed(2) + ' ms');

  for (const width of [320, 360, 390, 430, 768, 999, 1000, 1366]) {
    await emulation(send, width, 844);
    await settle(evaluate);
    const layout = await run(evaluate, 'return checkLayout()');
    assert.equal(layout.overflow, false, 'Horizontal overflow at width ' + width);
  }
  console.log('OK no horizontal overflow (320, 360, 390, 430, 768, 999, 1000, 1366 px)');

  await run(evaluate, 'jump(5791); click("#play")');
  await waitFor(() => run(evaluate, 'return +$(".word.focused").dataset.index === 5795 && $(".word.focused .meaning:not(.mask)") !== null'),
    'Final word should reach the line and reveal before auto-scroll stops');
  await waitFor(() => run(evaluate, 'return $("#quick-miss").hidden'), 'Auto-scroll should stop at the end');
  console.log('OK auto-scroll end (final word reaches the reading line, reveals, then stops)');

  const link = await run(evaluate, 'click("[data-action=export-link]"); return $("#transfer-link").value');
  assert.ok(link.includes('#nhap='));
  await run(evaluate, '$("#dialog").close()');
  await send('Page.navigate', { url: link });
  await waitFor(() => run(evaluate, 'return !!$("[data-import=merge]")'), 'Transfer link should open the import dialog');
  await run(evaluate, 'click("[data-import=merge]")');
  await waitFor(() => evaluate('location.hash === ""'), 'Import should clear the hash');
  assert.equal(await run(evaluate, 'return state(' + crossing.id + ')'), 3);
  console.log('OK transfer link and merge preserve s=3');

  await run(evaluate, 'click(".bottom-actions [data-action=top]"); list.focus()');
  assert.equal(await run(evaluate, `
    for (let i = 0; i < 5; i++) list.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', bubbles: true }));
    return +$('.word.focused').dataset.index;
  `), 0);
  await run(evaluate, 'click("#play"); $("#quick-miss").focus()');
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: ' ', code: 'Space' });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: ' ', code: 'Space' });
  assert.equal(await run(evaluate, 'return $("#quick-miss").hidden'), true);
  console.log('OK keyboard (K reaches first row; Space pauses with quick-red button focused)');
}

async function dumpCheck() {
  const { process, errors } = launch(['--dump-dom', page.href]);
  let html = '';
  const exit = once(process, 'close');
  process.stdout.setEncoding('utf8');
  process.stdout.on('data', chunk => { html += chunk; });
  const timer = setTimeout(() => process.kill(), 20000);
  try {
    const [status] = await exit;
    assert.equal(status, 0, errors() || 'Edge --dump-dom failed');
    const rows = (html.match(/<article class="word(?:\s|")/g) || []).length;
    assert.match(html, /data-total="5796"/);
    assert.ok(rows > 0 && rows <= 120, 'Expected a virtual window in --dump-dom');
    console.log('OK --dump-dom (' + rows + ' DOM / 5796 logic)');
  } finally {
    clearTimeout(timer);
  }
}

async function main() {
  await fs.access(edge);
  await fs.mkdir(shots, { recursive: true });
  await removeProfile();
  try {
    await captures();
    await removeProfile();
    await dumpCheck();
  } finally {
    await removeProfile();
  }
}

main().catch(error => {
  console.error(error.stack);
  process.exitCode = 1;
});
