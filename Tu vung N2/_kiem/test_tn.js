'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { setTimeout: delay } = require('node:timers/promises');

const edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const page = pathToFileURL(path.join(__dirname, '..', 'index.html'));

async function waitFor(check, label) {
  const deadline = Date.now() + 12000;
  while (Date.now() < deadline) {
    const result = await check();
    if (result) return result;
    await delay(80);
  }
  throw new Error('Timed out: ' + label);
}

async function connect(url) {
  const socket = new WebSocket(url);
  await once(socket, 'open');
  const pending = new Map();
  const exceptions = [];
  let id = 0;
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.method === 'Runtime.exceptionThrown') {
      const details = message.params.exceptionDetails;
      exceptions.push(details.exception?.description || details.text);
    }
    pending.get(message.id)?.(message);
  });
  async function send(method, params = {}) {
    const key = ++id;
    let timer;
    try {
      return await new Promise((resolve, reject) => {
        timer = setTimeout(() => reject(new Error(method + ' timed out')), 8000);
        pending.set(key, message => message.error ? reject(new Error(message.error.message)) : resolve(message.result));
        socket.send(JSON.stringify({ id: key, method, params }));
      });
    } finally {
      clearTimeout(timer);
      pending.delete(key);
    }
  }
  async function evaluate(expression) {
    const response = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    assert.ok(!response.exceptionDetails, response.exceptionDetails?.exception?.description);
    return response.result.value;
  }
  return { send, evaluate, exceptions, close: () => socket.close() };
}

const helpers = `
  const $ = s => document.querySelector(s);
  const click = s => $(s).click();
  const card = $('#tn-card');
  const options = () => [...document.querySelectorAll('.tn-option')];
  const word = () => N2TV.words[+card.dataset.id];
  const labels = () => options().map(el => el.querySelector('.tn-option-label').textContent);
  const quiz = () => JSON.parse(localStorage.getItem('n2tv:tn'));
  const state = w => JSON.parse(localStorage.getItem('n2tv:st') || '{}')[N2TVCORE.wordKey(w)]?.[0];
  const key = value => document.activeElement.dispatchEvent(new KeyboardEvent('keydown',
    { key: value, bubbles: true, cancelable: true }));
  const answer = () => {
    const kind = card.dataset.kind;
    const row = N2TN[kind].find(([id]) => id === +card.dataset.id);
    const a = row[1];
    return typeof a === 'number' ? N2TV.words[a][kind === 'nghia' && $('#tn-reverse').ariaPressed === 'false' ? 3 : 0] : a;
  };
`;

async function checks({ send, evaluate, exceptions }) {
  const run = code => evaluate('(() => {' + helpers + code + '})()');
  const settle = () => evaluate('new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))');
  const go = async url => {
    const navigation = await send('Page.navigate', { url: url.href });
    assert.ok(!navigation.errorText, navigation.errorText);
    await waitFor(() => evaluate('document.readyState === "complete" && !!document.querySelector("#list[data-total]")').catch(() => false),
      'vocabulary initialization');
  };
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  await go(page);
  const anchor = await run(`
    if ($('#tn-open').hidden || N2TV.v !== N2TN.src_v) throw Error('missing quiz bank');
    const url = new URL([...document.scripts].find(script => script.src.includes('tracnghiem.js')).src);
    if (url.searchParams.get('v') !== N2TN.v) throw Error('wrong cache version');
    $('#jump-number').value = '2200';
    $('#jump').dispatchEvent(new Event('submit', { cancelable: true }));
    return +$('.word.focused').dataset.id;
  `);
  await settle();
  const top = await run('return $("#list").scrollTop');
  await run(`
    let seed = 81;
    Math.random = () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    };
    click('#tn-open');
  `);
  assert.deepEqual(await run('return [location.hash, $("#tn").hidden, $("#workspace").inert]'), ['#tn', false, true]);
  assert.ok(await run(`
    const w = word();
    return w[10].some(ref => ref[3] === 'a') || state(w) === 2 || w[9].some(([book]) => ['M2', 'T25'].includes(book));
  `));
  await run('click("[data-tn-source=exam]"); click("[data-tn-kind=doc]")');

  const seen = new Set();
  const wrongIds = [];
  const answerSlots = new Set();
  for (const kind of ['doc', 'nghia', 'dong', 'trai']) {
    await run(`click('[data-tn-kind=${kind}]')`);
    for (let i = 0; i < 5; i++) {
      const before = await run(`
        const a = answer();
        const expectedId = +card.dataset.id;
        return { id: expectedId, kind: card.dataset.kind, count: new Set(labels()).size,
          slot: labels().indexOf(a), exam: word()[10].some(ref => ref[3] === 'a'),
          language: options().map(el => el.querySelector('.tn-option-label').lang) };
      `);
      const id = kind + '|' + before.id;
      assert.ok(!seen.has(id), 'Question drawn twice: ' + id);
      seen.add(id);
      assert.equal(before.kind, kind);
      assert.equal(before.count, 4);
      assert.ok(before.slot >= 0);
      assert.ok(before.exam);
      assert.deepEqual(before.language, Array(4).fill(kind === 'nghia' ? 'vi' : 'ja'));
      answerSlots.add(before.slot);
      const wrong = i === 0;
      if (wrong) wrongIds.push(before.id);
      assert.deepEqual(await run(`
        const chosen = ${wrong} ? (${before.slot} + 1) % 4 : ${before.slot};
        key(String(chosen + 1));
        options()[${before.slot}].click();
        return [$('.tn-correct').dataset.tnOption, !!$('.tn-wrong'),
          options().every(el => el.querySelector('.tn-option-meta').textContent.trim()),
          !!$('#tn-answer a[href*="#/de/"]'), $('#tn-answer').textContent.includes('Đã ra đề'),
          quiz().d.${kind}, ${wrong} ? state(word()) : null];
      `), [String(before.slot), wrong, true, true, true, [i + 1, i], wrong ? 2 : null]);
      if (i < 4) await run('key("Enter")');
    }
    assert.match(await run('return $("#tn-status").textContent'), /đã làm 5 · đúng 4 \(80%\)/);
    const last = await run('return +card.dataset.id');
    await run('click("#tn-prev")');
    assert.notEqual(await run('return +card.dataset.id'), last);
    await run('click("#tn-next")');
    assert.deepEqual(await run('return [+card.dataset.id, !!$(".tn-correct"), quiz().d[card.dataset.kind]]'), [last, true, [5, 4]]);
  }
  assert.ok(answerSlots.size > 1, 'Answers must be shuffled');
  console.log('OK 20 questions (5/type), shuffled options, no repeats, explanation, exam links, keyboard and history');

  await run('click("#tn-close")');
  await waitFor(() => run('return !location.hash && $("#tn").hidden'), 'quiz exits');
  await settle();
  assert.deepEqual(await run('return [+$(".word.focused").dataset.id, $("#list").scrollTop]'), [anchor, top]);
  const wrongKeys = await run(`return ${JSON.stringify(wrongIds)}.map(id => N2TVCORE.wordKey(N2TV.words[id]))`);
  await run('click("[data-tab=review]")');
  assert.ok(await run(`
    const expected = ${JSON.stringify(wrongKeys)};
    const queue = N2TVCORE.queue(N2TVCORE.indexWords(N2TV.words), JSON.parse(localStorage.getItem('n2tv:st')),
      { books: N2TV.books.map(book => book.key), tab: 'review' });
    return +$('#list').dataset.total === queue.length && expected.every(key => queue.some(id => N2TVCORE.wordKey(N2TV.words[id]) === key));
  `));
  await run('click("#tn-open"); click("[data-tn-kind=mix]"); click("[data-tn-source=red]")');
  assert.ok(await run('return !card.hidden && state(word()) === 2'));
  assert.equal(await run('key("1"); click("#tn-known"); return state(word())'), 1);
  console.log('OK exact scan position on exit, wrong answers in Từ đỏ, ✓ Đã hiểu removes red');

  await run('click("[data-tn-source=books]"); click("[data-tn-kind=nghia]")');
  const before = await run('return [word()[0], word()[3], labels().includes(word()[3]), answer()]');
  assert.equal(before[2], true);
  await run('click("#tn-reverse"); click("#tn-scale-up"); click("#tn-scale-up"); click("#tn-scale-up")');
  assert.deepEqual(await run(`
    return [$('#tn-prompt').textContent, answer(), labels().includes(word()[0]),
      JSON.parse(localStorage.getItem('n2tv:prefs')).scale];
  `), [before[1], before[0], true, 1.5]);
  assert.ok(await run(`
    const prefs = JSON.parse(localStorage.getItem('n2tv:prefs'));
    return word()[9].some(([book]) => prefs.books.includes(book));
  `));
  await settle();
  assert.deepEqual(await run(`
    const scroll = $('#tn-scroll');
    return [innerWidth, document.documentElement.scrollWidth, scroll.scrollWidth === scroll.clientWidth,
      [...$('#tn').querySelectorAll('*')].filter(el => el.getClientRects().length)
        .every(el => el.getBoundingClientRect().right <= innerWidth + 1),
      getComputedStyle(options()[0]).userSelect];
  `), [390, 390, true, true, 'text']);
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: false });
  await settle();
  const select = await run(`
    const label = options()[0].querySelector('.tn-option-label');
    label.scrollIntoView({ block: 'center' });
    const range = document.createRange();
    range.setStart(label.firstChild, 0);
    range.setEnd(label.firstChild, Math.min(3, label.textContent.length));
    const box = range.getBoundingClientRect();
    return [box.left + 1, box.right - 1, box.top + box.height / 2, label.textContent];
  `);
  const [x1, x2, y] = select;
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: x1, y });
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: x1, y, button: 'left', clickCount: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: (x1 + x2) / 2, y, button: 'left', buttons: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: x2, y, button: 'left', buttons: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: x2, y, button: 'left', clickCount: 1 });
  assert.deepEqual(await run('return [String(getSelection()).trim().length > 0, !!$(".tn-correct")]'), [true, false],
    'drag within choice ' + JSON.stringify(select));
  await run('getSelection().removeAllRanges(); key("1")');
  assert.ok(await run('return options().every(el => el.scrollWidth <= el.clientWidth + 1)'));
  console.log('OK reverse meanings, shared 150% scale, selectable text and zero horizontal overflow at 390px');
  if (process.env.N2_TN_SCREENSHOT) {
    await run('click("#tn-scale-down"); click("#tn-scale-down"); click("#tn-scale-down"); $("#tn-scroll").scrollTop = 0');
    await settle();
    const { data } = await send('Page.captureScreenshot', { format: 'png' });
    await fs.writeFile(process.env.N2_TN_SCREENSHOT, Buffer.from(data, 'base64'));
  }

  const prior = await run('return quiz()');
  await send('Page.reload');
  await waitFor(() => run('return !!card && !card.hidden && location.hash === "#tn"').catch(() => false), 'direct #tn on reload');
  assert.deepEqual(await run('return quiz()'), prior);
  const inject = await send('Page.addScriptToEvaluateOnNewDocument', { source: `
    Object.defineProperty(window, 'N2TN', { set(value) { this.staleBank = { ...value, src_v: 'stale' }; },
      get() { return this.staleBank; } });
  ` });
  const stale = new URL(page);
  stale.search = '?test=stale';
  stale.hash = '#tn';
  await go(stale);
  await waitFor(() => run('return N2TN.src_v === "stale"').catch(() => false), 'stale bank injection');
  assert.deepEqual(await run('return [$("#tn-open").hidden, $("#tn").hidden, $("#tn-unavailable").hidden, $("#workspace").hidden]'),
    [true, true, false, false]);
  await send('Page.removeScriptToEvaluateOnNewDocument', { identifier: inject.identifier });
  assert.deepEqual(exceptions, []);
  console.log('OK persisted n2tv:tn, direct #tn and graceful source-version mismatch');
}

async function main() {
  await fs.access(edge);
  const root = await fs.realpath(__dirname);
  const profile = await fs.mkdtemp(path.join(root, '.edge_tn-'));
  assert.equal(path.dirname(await fs.realpath(profile)), root);
  const flags = ['--headless=new', '--disable-gpu', '--in-process-gpu', '--no-first-run', '--no-default-browser-check',
    '--disable-background-networking', '--disable-component-update', '--remote-debugging-port=0',
    '--user-data-dir=' + profile];
  if (process.env.N2_EDGE_NO_SANDBOX === '1') flags.push('--no-sandbox');
  const browser = spawn(edge, [...flags, 'about:blank'], { windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'] });
  let stderr = '', browserError, client;
  browser.stderr.on('data', chunk => { stderr = (stderr + chunk).slice(-4000); });
  browser.on('error', error => { browserError = error; });
  try {
    const port = await waitFor(async () => {
      if (browserError) throw browserError;
      if (browser.exitCode !== null) throw Error('Edge exited: ' + stderr);
      return fs.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8').then(line => line.split(/\r?\n/)[0], () => null);
    }, 'Edge DevTools');
    const target = await waitFor(async () => {
      const targets = await fetch('http://127.0.0.1:' + port + '/json/list').then(response => response.json()).catch(() => []);
      return targets.find(item => item.type === 'page');
    }, 'page target');
    client = await connect(target.webSocketDebuggerUrl);
    await checks(client);
  } finally {
    client?.close();
    if (browser.pid && browser.exitCode === null) {
      const ended = once(browser, 'exit');
      browser.kill();
      await ended;
    }
    await fs.rm(profile, { recursive: true, force: true, maxRetries: 7, retryDelay: 250 });
  }
}

main().catch(error => {
  console.error(error.stack);
  process.exitCode = 1;
});
