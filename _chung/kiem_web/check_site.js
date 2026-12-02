const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawn, spawnSync } = require('node:child_process');
const { pathToFileURL } = require('node:url');
const vm = require('node:vm');
const site = path.resolve(__dirname, '../../JLPT N2 - 32 đề web');
const edge = process.env.N2_EDGE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const shots = path.join(__dirname, 'shots');
const base = pathToFileURL(path.join(site, 'index.html')).href;
const real = 'n2-2026-07';
const mixed = 'b~1907.1012.2112.2607.1507.2307.1812.1107.2212.1307.2007.1612.2407.2312~2607.1107.1912.1412.2112';
const { decodeSet } = require(path.join(site, 'assets/lam.js'));

const data = { window: {} };
vm.createContext(data);
for (const dir of ['data', 'data/nghe']) for (const f of fs.readdirSync(path.join(site, dir))) {
  if (f.endsWith('.js')) vm.runInContext(fs.readFileSync(path.join(site, dir, f), 'utf8'), data);
}
const D = data.window.N2DATA, N = data.window.N2NGHE;
const { exams, search } = D.__index;
const sections = D[real].sections;
const readCount = key => sections.filter(s => !key || s.key === key).flatMap(s => s.mondai).reduce((sum, m) => sum + m.qs.length, 0);
const countNghe = id => N[id].mondai.reduce((sum, m) => sum + m.items.length, 0);
const kindDoc = exams.reduce((sum, e) => sum + D[e.id].sections.flatMap(s => s.mondai).filter(m => m.n === 1).reduce((a, m) => a + m.qs.length, 0), 0);
const kindNghe = N.__index.exams.filter(e => !e.du_doan && e.status.audio && e.status.answers !== false)
  .reduce((sum, e) => sum + N[e.id].mondai.find(m => m.n === 4).items.length, 0);
const mixedSet = decodeSet(mixed);
assert.deepEqual(mixedSet.doc.filter(id => !D[id]), ["n2-2020-07"]);
const mixedDoc = mixedSet.doc.reduce((sum, id, i) => sum + (D[id]?.sections.flatMap(s => s.mondai).find(m => m.n === i + 1 && m.qs.length)?.qs.length || 0), 0);
const mixedNghe = mixedSet.nghe.reduce((sum, id, i) => sum + N[id].mondai.find(m => m.n === i + 1).items.length, 0);

const routes = [
  ['#/', '32 đề', { ecard: exams.length + D.__dudoan.exams.length, kind: 19, hero: 1 }],
  ['#/de/' + real + '/moji', 'Đề 7/2026', { q: readCount('moji'), sectab: 4 }],
  ['#/de/' + real + '/dokkai', 'Bài đọc', { q: readCount('dokkai'), sectab: 4 }],
  ['#/de/' + real + '/choukai', 'In nghe', { cell: countNghe(real) + 3, sectab: 4 }],
  ['#/ky/n2-2019-07/m5/3-1', 'Script đang khóa', { opt: N['n2-2019-07'].mondai[4].items.find(it => it.no === '3-1').options.length, 'sticky-player': 1 }],
  ['#/thi/' + real, 'Thi thật', { qbox: countNghe(real), 'sticky-player': 1 }],
  ['#/dang/kanji-yomi', 'Làm 1 問題 ngẫu nhiên', { q: kindDoc, kexam: exams.length }],
  ['#/dang/m4', 'Làm 1 問題 ngẫu nhiên', { qitem: kindNghe }],
  ['#/boc', 'Bốc đề mới', { 'draw-options': 1 }],
  ['#/lam/' + real, '105 phút', { composition: 1 }, ['<tr data-part=', 19]],
  ['#/lam/' + real + '/doc', 'Nộp bài', { q: readCount(), mondai: 14, 'test-toolbar': 1 }],
  ['#/lam/' + mixed + '/doc', 'Thiếu dữ liệu nguồn', { q: mixedDoc, mondai: 13 }],
  ['#/lam/' + mixed + '/nghe', 'Nộp bài', { qbox: mixedNghe, 'test-clock': 1 }],
  ['#/sai', 'Câu đã sai', { 'wrong-tabs': 1, 'wrong-panel': 1, doc: 1 }],
  ['#/sao', 'Chưa có câu nào', {}],
  ['#/tim?q=ため', 'kết quả cho', { hit: Math.min(150, search.filter(r => r[4].includes('ため') || r[5].includes('ため')).length) }],
  ['?print=1#/de/' + real, 'Vì sao', { q: readCount(), esec: 3 }],
  ['?print=1#/ky/' + real, 'Đáp án', { 'pr-item': countNghe(real), 'pr-m': 5 }]
];
const captures = [
  ['home', '#/'], ['doc-dokkai', '#/de/' + real + '/dokkai'], ['nghe-choukai', '#/de/' + real + '/choukai'],
  ['nghe-m1-1', '#/ky/' + real + '/m1/1'], ['boc', '#/boc'], ['lam-doc', '#/lam/' + real + '/doc'],
  ['lam-nghe-boc', '#/lam/' + mixed + '/nghe'], ['home-mobile', '#/', 390, 1800],
  ['lam-doc-mobile', '#/lam/' + real + '/doc', 390, 1800],
  ['lam-doc-da-nop', '?demo=nop#/lam/' + real + '/doc'],
  ['lam-nghe-da-nop', '?demo=nop#/lam/' + mixed + '/nghe']
];
const selected = process.argv.slice(2);
const profile = fs.mkdtempSync(path.join(process.env.N2_EDGE_TEMP || os.tmpdir(), 'n2-edge-'));
const flags = ['--headless', '--disable-gpu', '--no-first-run', '--disable-extensions', '--disable-background-networking',
  '--enable-logging=stderr', '--v=0', '--virtual-time-budget=8000', '--user-data-dir=' + profile];
if (process.env.N2_EDGE_NO_SANDBOX === '1') flags.push('--no-sandbox');

function run(args, url) {
  const result = spawnSync(edge, [...flags, ...args, url], { encoding: 'utf8', windowsHide: true, maxBuffer: 24 * 1024 * 1024, timeout: 45000 });
  if (result.error) throw result.error;
  const consoleErrors = result.stderr.split(/\r?\n/).filter(l => /INFO:CONSOLE|Uncaught|ERR_FILE_NOT_FOUND/.test(l) && /Error|ERR_|Uncaught/.test(l));
  assert.deepEqual(consoleErrors, [], url);
  return result;
}
const urlFor = (route, demo) => base + (route.startsWith('?') ? route.replace('#', '&demo=' + demo + '#') : '?demo=' + demo + route);
function classCount(dom, name) {
  return [...dom.matchAll(/\bclass="([^"]*)"/g)].filter(m => m[1].split(/\s+/).includes(name)).length;
}
let errors = 0;
function check(label, fn) {
  try { console.log('OK ' + label + ' · ' + fn()); }
  catch (error) { errors++; console.error('FAIL ' + label + ' · ' + error.message); }
}

async function mobileShots(captures) {
  if (!captures.length) return;
  const child = spawn(edge, [...flags.filter(f => !f.startsWith('--virtual-time-budget')), '--remote-debugging-port=0', 'about:blank'],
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
    for (const [name, route, width, height] of captures) {
      await checkAsync(name, async () => {
        await call('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: true });
        await call('Page.navigate', { url: urlFor(route, 'check') });
        const selector = name === 'home-mobile' ? '.hero' : '.test-doc .q';
        let metrics;
        for (let i = 0; i < 100; i++) {
          const { result } = await call('Runtime.evaluate', {
            expression: 'document.querySelector(' + JSON.stringify(selector) + ') && [innerWidth, document.documentElement.scrollWidth, document.body.dataset.jsError]',
            returnByValue: true
          });
          if (result.value) { metrics = result.value; break; }
          await delay(100);
        }
        assert.deepEqual(metrics, [width, width, null], 'Viewport mobile và chiều ngang trang');
        const screenshot = await call('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
        const png = Buffer.from(screenshot.data, 'base64');
        assert.equal(png.readUInt32BE(16), width, 'chiều rộng PNG');
        assert.equal(png.readUInt32BE(20), height, 'chiều cao PNG');
        fs.writeFileSync(path.join(shots, name + '.png'), png);
        return width + '×' + height + ', ' + png.length + ' byte';
      });
    }
  } finally {
    ws?.close();
    child.kill();
    await closed;
  }
}
async function checkAsync(label, fn) {
  try { console.log('OK ' + label + ' · ' + await fn()); }
  catch (error) { errors++; console.error('FAIL ' + label + ' · ' + error.message); }
}

async function main() {
  try {
    if (!selected.includes('--shots-only')) {
      for (const [route, marker, stats, exact] of routes) check(route, () => {
        const { stdout, stderr } = run(['--dump-dom'], urlFor(route, 'check'));
        const dom = stdout.match(/<main\b[^>]*id="app"[\s\S]*?<\/main>/)?.[0];
        assert.ok(dom, 'Thiếu DOM chính: ' + stderr.slice(-800));
        assert.ok(!/data-js-error=/.test(stdout), stdout.match(/data-js-error="[^"]+/)?.[0]);
        assert.ok(!/>Lỗi: |Không tải được data\/|Không tìm thấy trang\./.test(dom), dom.slice(0, 500));
        assert.ok(dom.includes(marker), 'Thiếu nội dung: ' + marker);
        for (const [name, n] of Object.entries(stats)) assert.equal(classCount(dom, name), n, name);
        if (exact) assert.equal(dom.split(exact[0]).length - 1, exact[1], exact[0]);
        if (route.includes('print=1')) assert.ok(stdout.includes('data-ready="1"'));
        return Object.entries(stats).map(([name, n]) => name + '=' + n).join(', ') || 'nội dung đúng';
      });
      if (!errors) console.log('DOM: ' + routes.length + '/' + routes.length);
    }
    if (!selected.includes('--dom-only')) {
      fs.mkdirSync(shots, { recursive: true });
      for (const [name, route, width = 1280, height = 2000] of captures.filter(c => !c[2])) check(name, () => {
        const output = path.join(shots, name + '.png');
        fs.rmSync(output, { force: true });
        const url = route.startsWith('?') ? base + route : urlFor(route, 'check');
        const { stderr } = run(['--screenshot=' + output, '--window-size=' + width + ',' + height, '--force-device-scale-factor=1'], url);
        assert.ok(fs.existsSync(output), stderr.slice(-800));
        const png = fs.readFileSync(output);
        assert.equal(png.readUInt32BE(16), width, 'chiều rộng PNG');
        assert.equal(png.readUInt32BE(20), height, 'chiều cao PNG');
        return width + '×' + height + ', ' + png.length + ' byte';
      });
      await mobileShots(captures.filter(c => c[2]));
      if (!errors) console.log('PNG: ' + captures.length + '/' + captures.length);
    }
  } finally {
    fs.rmSync(profile, { recursive: true, force: true, maxRetries: 3 });
  }
  process.exitCode = errors ? 1 : 0;
}
main().catch(error => { console.error(error); process.exitCode = 1; });
