const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawn } = require('node:child_process');
const { pathToFileURL } = require('node:url');
const site = path.resolve(__dirname, '../../JLPT N2 - 32 đề web');
const edge = process.env.N2_EDGE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const base = pathToFileURL(path.join(site, 'index.html')).href;
const real = 'n2-2026-07';
const profile = fs.mkdtempSync(path.join(process.env.N2_EDGE_TEMP || os.tmpdir(), 'n2-edge-'));
const flags = ['--headless', '--disable-gpu', '--no-first-run', '--disable-extensions', '--disable-background-networking',
  '--user-data-dir=' + profile];
if (process.env.N2_EDGE_NO_SANDBOX === '1') flags.push('--no-sandbox');

module.exports = async function mobileCDP(test) {
  const child = spawn(edge, [...flags, '--remote-debugging-port=0', 'about:blank'],
    { windowsHide: true, stdio: 'ignore' });
  const closed = new Promise(resolve => { child.once('close', resolve); child.once('error', resolve); });
  let ws;
  const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
  try {
    const marker = path.join(profile, 'DevToolsActivePort');
    for (let i = 0; i < 120 && !fs.existsSync(marker); i++) await delay(100);
    const port = fs.readFileSync(marker, 'utf8').split(/\r?\n/)[0];
    const tabs = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json();
    const tab = tabs.find(t => t.type === 'page');
    ws = new WebSocket(tab.webSocketDebuggerUrl);
    await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
    let seq = 0;
    const pending = new Map();
    ws.onmessage = ({ data }) => {
      const message = JSON.parse(data);
      const request = pending.get(message.id);
      if (!request) return;
      pending.delete(message.id);
      if (message.error) request.reject(new Error(message.error.message));
      else request.resolve(message.result);
    };
    const call = (method, params = {}) => new Promise((resolve, reject) => {
      pending.set(++seq, { resolve, reject });
      ws.send(JSON.stringify({ id: seq, method, params }));
    });
    async function evaluate(expression) {
      const reply = await call('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
      assert.ok(!reply.exceptionDetails, reply.exceptionDetails?.exception?.description || expression);
      return reply.result.value;
    }
    async function waitFor(expression) {
      for (let i = 0; i < 100; i++) {
        if (await evaluate(expression)) return;
        await delay(100);
      }
      assert.fail('Không thấy ' + expression + ' tại ' + await evaluate('location.href'));
    }
    const go = route => call('Page.navigate', { url: base + route });
    async function clickText(label) {
      const expr = '[...document.querySelectorAll("main a, main button")].find(el => el.textContent.trim() === ' + JSON.stringify(label) + ')';
      await waitFor('Boolean(' + expr + ')');
      await evaluate(expr + '.click()');
    }
    async function mobile() {
      assert.deepEqual(await evaluate('[innerWidth, document.documentElement.scrollWidth]'), [390, 390]);
    }
    await call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
    await test({ call, evaluate, waitFor, go, clickText, mobile, real });
  } finally {
    ws?.close();
    child.kill();
    await closed;
    fs.rmSync(profile, { recursive: true, force: true, maxRetries: 3 });
  }
}
