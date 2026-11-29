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
  let sequence = 0;
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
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
  return { send, evaluate, close: () => socket.close() };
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
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
    const cases = [
      ['desktop-quet-moi', 'table', 1366, 900], ['desktop-chi-tiet', 'chitiet', 1366, 900],
      ['desktop-luoi', 'grid', 1366, 900], ['desktop-on-tu-sai', 'sai', 1366, 900],
      ['mobile-bang', 'table', 390, 844], ['mobile-luoi', 'luoi', 390, 844],
      ['mobile-cai-dat', 'caidat', 390, 844], ['desktop-toi', 'dark', 1366, 900]
    ];
    for (const [name, demo, width, height] of cases) {
      const url = new URL(page);
      url.searchParams.set('demo', demo);
      const mobile = width < 760;
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
      await send('Emulation.setTouchEmulationEnabled', { enabled: mobile, maxTouchPoints: 1 });
      await send('Page.navigate', { url: url.href });
      await waitFor(async () => {
        const result = await evaluate('document.readyState === "complete" && location.href === ' +
          JSON.stringify(url.href) + ' && document.querySelectorAll("#list .word").length').catch(() => 0);
        return result === 50;
      }, 'Expected 50 vocabulary rows for ' + name);
      const layout = await evaluate('({width:innerWidth,height:innerHeight,scroll:document.documentElement.scrollWidth,' +
        'grid:getComputedStyle(document.querySelector("#list")).display,detail:!!document.querySelector(".word-detail:not([hidden])"),' +
        'settings:document.querySelector("#settings").classList.contains("open"),theme:document.documentElement.dataset.theme,' +
        'review:!!document.querySelector("[data-tab=review][aria-current]")})');
      assert.equal(layout.width, width);
      assert.equal(layout.height, height);
      assert.equal(layout.scroll, width, 'Page must not scroll horizontally: ' + name);
      assert.equal(layout.grid === 'grid', ['grid', 'luoi'].includes(demo));
      if (demo === 'dark') assert.equal(layout.theme, 'dark');
      if (demo === 'chitiet') assert.ok(layout.detail);
      if (demo === 'caidat') assert.ok(layout.settings);
      if (demo === 'sai') assert.ok(layout.review);
      if (mobile) {
        assert.equal(await evaluate('document.querySelector("#layouts").getBoundingClientRect().right <= innerWidth'), true);
        assert.equal(await evaluate('document.querySelector("#finish").getBoundingClientRect().right <= innerWidth'), true);
      }
      const { data } = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
      await fs.writeFile(path.join(shots, name + '.png'), Buffer.from(data, 'base64'));
      console.log('OK ' + name + '.png (' + width + '×' + height + ', 50 rows, no horizontal overflow)');
    }
    assert.equal(await evaluate('localStorage.length'), 0, 'Demo must not write localStorage');
    await browserChecks(client);
    await client.send('Browser.close').catch(() => {});
  } catch (error) {
    throw new Error(error.message + (browser.errors() ? '\n' + browser.errors() : ''));
  } finally {
    client?.close();
    await shutdown(browser.process);
  }
}

async function browserChecks({ send, evaluate }) {
  await send('Page.navigate', { url: page.href });
  await waitFor(() => evaluate('location.search === "" && document.querySelectorAll("#list .word").length === 50').catch(() => false),
    'Expected 50 rows for regular file:// session');
  const result = await evaluate(`(() => {
    const find = s => document.querySelector(s);
    const ids = () => Array.from(document.querySelectorAll('#list .word'), row => row.dataset.id).join(',');
    const word = () => find('#list .word');
    const click = s => find(s).click();
    const initial = ids();
    const key = N2TVCORE.wordKey(N2TV.words[+word().dataset.id]);
    const progress = () => JSON.parse(localStorage.getItem('n2tv:st'));
    const step = (test, label) => { if (!test) throw Error(label); };
    click('#list [data-word-action="toggle"]');
    step(word().dataset.state === '2' && progress()[key][1] === 1 && ids() === initial, 'mark keeps block fixed');
    click('#list [data-word-action="toggle"]');
    click('#list [data-word-action="toggle"]');
    step(progress()[key][1] === 1, 'one miss per block');
    click('#finish');
    step(ids() !== initial, 'next block');
    click('#undo');
    step(ids() === initial && word().dataset.state === '2', 'undo restores marked block');
    click('[data-tab="review"]');
    step(find('#list .word').dataset.state === '0', 'review starts awaiting evaluation');
    click('#list [data-word-action="toggle"]');
    click('#finish');
    step(progress()[key][0] === 2 && progress()[key][1] === 2, 'still wrong after review');
    click('#finish');
    step(progress()[key][0] === 1, 'untouched review word is now known');
    return key;
  })()`);
  await send('Page.reload');
  await waitFor(() => evaluate('document.querySelector("[data-tab=review][aria-current]") !== null').catch(() => false), 'Review reload');
  assert.equal(await evaluate('JSON.parse(localStorage.getItem("n2tv:st"))[' + JSON.stringify(result) + '][0]'), 1);
  console.log('OK file:// interactions (fixed block, miss count, finish, undo, review, reload, demo storage isolation)');

  await evaluate(`(() => {
    document.querySelector('[data-tab=new]').click();
    document.querySelector('#speed').value = '1';
    document.querySelector('#speed').dispatchEvent(new Event('change'));
    document.querySelector('#play').click();
  })()`);
  await waitFor(() => evaluate('document.querySelector(".word.focused .meaning:not(.mask)") !== null'), 'Auto-scroll reveal');
  assert.equal(await evaluate('document.querySelector("#quick-miss").hidden'), false);
  await evaluate('document.querySelector("#play").click()');
  assert.equal(await evaluate('document.querySelector("#quick-miss").hidden'), true);
  await evaluate(`(() => {
    const field = document.querySelector('#search');
    field.value = N2TV.words[0][0];
    field.dispatchEvent(new Event('input'));
  })()`);
  await waitFor(() => evaluate('document.querySelector("[data-tab=lookup][aria-current]") && [...document.querySelectorAll("#list .word")].some(row => row.dataset.id === "0")'), 'Debounced lookup');
  assert.equal(await evaluate('document.querySelector("#finish").hidden'), true);
  await evaluate('document.querySelector("[data-action=export-link]").click()');
  const link = await evaluate('document.querySelector("#transfer-link").value');
  assert.ok(link.includes('#nhap='));
  await evaluate('document.querySelector("#dialog").close()');
  await send('Page.navigate', { url: link });
  await waitFor(() => evaluate('document.querySelector("[data-import=merge]") !== null'), 'Link import dialog');
  await evaluate('document.querySelector("[data-import=merge]").click()');
  await waitFor(() => evaluate('location.hash === "" && !document.querySelector("#dialog").open'), 'Import should clear the hash');
  assert.equal(await evaluate('JSON.parse(localStorage.getItem("n2tv:st"))[' + JSON.stringify(result) + '][0]'), 1);
  console.log('OK auto-scroll reveal/pause, debounced lookup and transfer-link import');

  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 1 });
  await evaluate('document.querySelector("[data-tab=new]").click(); window.scrollTo(0, 0)');
  const getState = () => evaluate('document.querySelector("#list .word").dataset.state');
  const y = await evaluate('Math.round(document.querySelector("#list .word").getBoundingClientRect().top + 15)');
  async function swipe(from, to) {
    await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: from, y }] });
    for (let i = 1; i <= 5; i++) {
      await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: from + (to - from) * i / 5, y }] });
    }
    await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  }
  await swipe(230, 100);
  assert.equal(await getState(), '2', 'Left swipe should mark wrong');
  const blockIds = () => evaluate('[...document.querySelectorAll("#list .word")].map(row => row.dataset.id).join(",")');
  const beforeReload = await blockIds();
  await send('Page.reload');
  await waitFor(() => evaluate('document.readyState === "complete" && document.querySelector("#list .word") !== null').catch(() => false), 'Mobile block reload');
  assert.equal(await blockIds(), beforeReload, 'Reload must preserve the ongoing block order');
  assert.equal(await getState(), '2', 'Reload must preserve the red mark');
  await swipe(100, 230);
  assert.equal(await getState(), '1', 'Right swipe should mark known');
  console.log('OK mobile touch swipes (left = wrong, right = known) and reload of the in-progress block');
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
    assert.equal(rows, 50, 'Expected --dump-dom to show 50 rows');
    console.log('OK --dump-dom (50 rendered vocabulary rows)');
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
