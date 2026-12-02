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

async function main() {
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
    const mixed = 'b~2607.x.x.x.x.x.x.x.x.x.x.x.x.x~2607.x.x.x.x';
    for (const [code, part] of [[real, 'doc'], [mixed, 'nghe'], [mixed, 'doc'], [real, 'nghe']]) {
      await go('#/lam/' + code + '/' + part);
      const selector = part === 'doc' ? '.test-option' : '.qbox .bub';
      await waitFor('!!document.querySelector(' + JSON.stringify(selector) + ')');
      if (part === 'doc' && code === real) await evaluate(`localStorage.setItem('n2de:kq:n2-2019-07', JSON.stringify(
        Array.from({length: 30}, (_, i) => ({t: 10000 - i, part: 'doc', ok: 1, max: 71, sc: {lk: 1, dk: 0}}))))`);
      await evaluate('window.confirm = () => true');
      await evaluate(part === 'doc' ?
        'document.querySelectorAll(".test-option")[N2DATA["n2-2026-07"].sections[0].mondai[0].qs[0].a - 1].click()' :
        `N2NGHE["n2-2026-07"].mondai[0].items.slice(0, 2).forEach((it, i) => {
          document.querySelectorAll(".qbox")[i].querySelectorAll(".bub")[it.answer % it.options.length].click();
        })`);
      await clickText('Nộp bài');
      await waitFor('document.body.innerText.includes("Kết quả ·")');
      const key = 'n2de:kq:' + code;
      const saved = await evaluate('JSON.parse(localStorage.getItem(' + JSON.stringify(key) + '))[0]');
      assert.equal(saved.part, part);
      assert.equal(Object.keys(saved.picks).length, part === 'doc' ? 1 : 2);
      await go(code === real && part === 'doc' ? '#/' : '#/boc');
      const link = 'document.querySelector(' + JSON.stringify('a[href="#/lamlai/' + saved.id + '"]') + ')';
      await waitFor('!!' + link);
      assert.ok(await evaluate('document.body.innerText.includes("không có dữ liệu chi tiết")'));
      assert.equal(await evaluate('Object.keys(localStorage).filter(k => k.startsWith("n2de:kq:")).reduce((n,k) => n + JSON.parse(localStorage.getItem(k)).length, 0)'), 30);
      await evaluate(link + '.click()');
      await waitFor('document.body.innerText.includes("Bạn chọn")');
      await call('Page.reload');
      await waitFor('document.body.innerText.includes("Bạn chọn")');
      await clickText('Chỉ câu sai');
      const cards = part === 'doc' ? '.review-list .q' : '.listen-review';
      assert.equal(await evaluate('document.querySelectorAll(' + JSON.stringify(cards) + ').length'), saved.max - saved.ok);
      await mobile();
      console.log('OK nộp, lưu, mở lại và lọc · ' + (code === real ? 'đề thật' : 'đề bốc') + ' · ' + part);
    }

    await go('#/de/' + real + '/dokkai');
    await waitFor('!!document.querySelector(".rgroup .q a.no")');
    await evaluate('document.querySelector(".rgroup .q a.no").click()');
    await waitFor('!!document.querySelector(".practice .pbody")');
    const qid = await evaluate('document.querySelector(".practice .q").dataset.qid');
    await evaluate(`(() => {
      const q = N2DATA["n2-2026-07"].sections.flatMap(s => s.mondai).flatMap(m => m.qs).find(q => q.id === ${JSON.stringify(qid)});
      document.querySelectorAll(".practice .test-option")[q.a % q.o.length].click();
    })()`);
    await waitFor('!!document.querySelector(".practice .chosen.wrong")');
    assert.ok(await evaluate('document.querySelector(".practice details[open] .why").innerText.trim().length > 10'));
    await mobile();
    await clickText('Câu tiếp ›');
    await waitFor('document.querySelector(".practice .q")?.dataset.qid !== ' + JSON.stringify(qid) + ' && !!document.querySelector(".test-option")');
    console.log('OK luyện đọc, bài đọc, đáp án, lời giải và câu tiếp');
    await go('#/sai');
    await waitFor('!!document.querySelector(".listen-review .review-choice.bad") && !!document.querySelector(".doc .chosen.wrong")');
    assert.deepEqual(await evaluate('[...document.querySelectorAll("main section > h2")].map(el => el.textContent)'), ['Ngôn ngữ + Đọc hiểu', 'Nghe']);
    assert.ok(await evaluate('!!document.querySelector(".doc details[open] .why") && !!document.querySelector(".listen-review .review-choice.ok")'));
    assert.equal(await evaluate('document.querySelectorAll("audio").length'), 0);
    await mobile();
    await clickText('▶ Nghe');
    assert.equal(await evaluate('document.querySelectorAll(".listen-review audio[src]").length'), 1);
    await evaluate('document.querySelectorAll(".listen-review button")[1].click()');
    assert.equal(await evaluate('document.querySelectorAll(".listen-review audio[src]").length'), 1);
    assert.ok(await evaluate('!!document.querySelectorAll(".listen-review")[1].querySelector("audio")'));
    console.log('OK hai phần câu sai, audio theo yêu cầu, chiều rộng 390px');
    await clickText('Luyện lại các câu sai');
    await waitFor('location.hash.includes("?sai=1") && !!document.querySelector(".test-option")');
    await evaluate('document.querySelector(".test-option").click()');
    await clickText('Làm lại câu này');
    assert.ok(await evaluate('!!document.querySelector(".test-option") && !document.querySelector(".practice .tick")'));
  } finally {
    ws?.close();
    child.kill();
    await closed;
    fs.rmSync(profile, { recursive: true, force: true, maxRetries: 3 });
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
