// Kiểm 02/12/2026: câu nghe có ảnh (không tràn ngang, đủ 4 lựa chọn), tô sáng bài đọc, bôi đen chữ trong lựa chọn không tính là chọn.
const fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const { spawn } = require('node:child_process');
const { pathToFileURL } = require('node:url');
const site = path.resolve(__dirname, '../../JLPT N2 - 32 đề web');
const edge = process.env.N2_EDGE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const shots = path.join(__dirname, 'shots');
const base = pathToFileURL(path.join(site, 'index.html')).href;
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'n2-edge-'));
const delay = ms => new Promise(r => setTimeout(r, ms));
let fails = 0;
const ok = (c, msg) => { console.log((c ? 'OK   ' : 'FAIL ') + msg); if (!c) fails++; };

(async () => {
  const flags = ['--headless', '--disable-gpu', '--no-first-run', '--disable-extensions', '--user-data-dir=' + profile,
    '--allow-file-access-from-files', '--remote-debugging-port=0'];
  if (process.env.N2_EDGE_NO_SANDBOX === '1') flags.push('--no-sandbox');
  const child = spawn(edge, [...flags, 'about:blank'], { windowsHide: true, stdio: 'ignore' });
  const marker = path.join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 150 && !fs.existsSync(marker); i++) await delay(100);
  const port = fs.readFileSync(marker, 'utf8').split(/\r?\n/)[0];
  const tab = (await (await fetch('http://127.0.0.1:' + port + '/json/list')).json()).find(t => t.type === 'page');
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let seq = 0; const pend = new Map();
  ws.onmessage = ({ data }) => { const m = JSON.parse(data); const p = pend.get(m.id); if (!p) return; pend.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); };
  const call = (method, params = {}) => new Promise((res, rej) => { pend.set(++seq, { res, rej }); ws.send(JSON.stringify({ id: seq, method, params })); });
  const ev = async expr => (await call('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result.value;
  const waitFor = async (expr, n = 120) => { for (let i = 0; i < n; i++) { const v = await ev(expr); if (v) return v; await delay(100); } return null; };
  const go = async (route, w, hgt) => {
    await call('Emulation.setDeviceMetricsOverride', { width: w, height: hgt, deviceScaleFactor: 1, mobile: w < 600 });
    await call('Page.navigate', { url: base + '?demo=1' + route });
  };
  try {
    // 1) câu nghe có ảnh / ảnh đã chuyển chữ, trên điện thoại
    const cases = [['n2-2018-12', 1, '1', true], ['n2-2020-12', 1, '1', false], ['n2-2010-07', 1, '4', false],
      ['n2-2021-07', 1, '4', false], ['n2-2022-12', 1, '2', false], ['n2-2023-12', 1, '2', true], ['n2-2024-07', 5, '2-2', false]];
    for (const [id, n, no, pic] of cases) {
      await go('#/ky/' + id + '/m' + n + '/' + no, 390, 900);
      const r = await waitFor(`document.querySelectorAll('.practice .opts .opt').length===4 && (()=>{const o=[...document.querySelectorAll('.practice .opts .opt')];
        return {sw:document.documentElement.scrollWidth, img:!!document.querySelector('.practice .opts-img'), imgH:(document.querySelector('.practice .opts-img')||{}).offsetHeight||0,
          txt:o.map(x=>x.innerText.replace(/\\s+/g,' ').trim())}})()`);
      if (!r) console.log(await ev('location.href+" "+document.body.innerText.slice(0,300)'));
      ok(r && r.sw === 390 && r.img === pic && (!pic || r.imgH <= 540) && r.txt.every(t => t.length >= 1),
        `nghe ${id} 問題${n} ${no}: ${r ? 'rộng ' + r.sw + ', ảnh ' + r.img + ' (' + r.imgH + 'px), ' + r.txt.join(' | ') : 'không vẽ được'}`);
      fs.writeFileSync(path.join(shots, `anh-${id}-m${n}-${no}.png`), Buffer.from((await call('Page.captureScreenshot', { format: 'png' })).data, 'base64'));
    }
    // 2) phiếu thi thật có câu hình, điện thoại
    await go('#/thi/n2-2021-12', 390, 1400);
    const t = await waitFor(`document.querySelectorAll('.qbox').length>10 && [document.documentElement.scrollWidth, document.querySelectorAll('.qbox .opts-img').length]`);
    ok(t && t[0] === 390 && t[1] === 1, 'thi thật 2021-12 điện thoại: ' + JSON.stringify(t));
    fs.writeFileSync(path.join(shots, 'anh-thi-2021-12.png'), Buffer.from((await call('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true })).data, 'base64'));

    // 2b) luyện từng câu đọc trên điện thoại: không tràn ngang
    await go('#/luyen/n2-2019-07/n2-2019-07-60', 390, 900);
    const lw = await waitFor(`document.querySelector('.pbody') && [document.documentElement.scrollWidth, Math.max(...[...document.querySelectorAll('body *')].map(e=>e.getBoundingClientRect().right))]`);
    ok(lw && lw[0] === 390 && lw[1] <= 391, 'luyện từng câu 390px: ' + JSON.stringify(lw));
    fs.writeFileSync(path.join(shots, 'luyen-mobile.png'), Buffer.from((await call('Page.captureScreenshot', { format: 'png' })).data, 'base64'));
    // 2c) lối vào luyện từng câu: thanh trên, nút trang chủ, chọn phần và bốc câu
    await go('#/', 390, 900);
    ok(await waitFor(`!!document.querySelector('.topbar a[href="#/luyen"]') &&
      document.querySelectorAll('.home-luyen a[href^="#/luyen/ngau-nhien/"]').length === 4 &&
      !document.querySelector('.home-luyen select')`), 'có lối vào luyện ở thanh trên và 4 nút bốc câu ở trang chủ');
    await go('#/luyen', 390, 900);
    ok(await waitFor(`document.querySelectorAll('.luyen-options .chip').length === 5 &&
      document.documentElement.scrollWidth === 390`), 'trang chọn phần gọn ở 390px');
    await ev(`[...document.querySelectorAll('.luyen-options button')].find(el => el.textContent === '読解').click();
      document.querySelector('.luyen-options .primary').click()`);
    const lh = await waitFor(`location.hash.endsWith('?nn=dokkai') && document.querySelector('.test-option') &&
      document.querySelector('.pbody[data-hl]') && [location.hash, document.documentElement.scrollWidth]`);
    ok(lh && lh[1] === 390, 'bốc câu đọc hiểu có bài đọc ở 390px: ' + JSON.stringify(lh));
    // 3) tô sáng bài đọc + lưu lại sau khi tải lại
    await go('#/de/n2-2026-07/dokkai', 1280, 1000);
    await waitFor(`document.querySelector('.esec .pbody[data-hl] p')`);
    await ev(`localStorage.clear(); (()=>{const w=document.createTreeWalker(document.querySelector('.esec .pbody[data-hl]'),NodeFilter.SHOW_TEXT); let t; while((t=w.nextNode())&&t.data.length<10); const r=document.createRange(); r.setStart(t,2); r.setEnd(t,8);
      const s=getSelection(); s.removeAllRanges(); s.addRange(r);})()`);
    const shown = await waitFor(`!document.querySelector('.hlbar').hidden && document.querySelectorAll('.hlbar .hlbtn').length`);
    ok(shown === 4, 'thanh tô sáng hiện khi bôi đen: ' + shown);
    await ev(`document.querySelector('.hlbar .hlbtn.hl-y').click()`);
    const mk = await ev(`[...document.querySelectorAll('mark.hl')].map(m=>m.textContent).join('')`);
    ok(mk && mk.length === 6, 'đã tô 6 ký tự: ' + mk);
    await call('Page.reload');
    const kept = await waitFor(`document.querySelector('.pbody mark.hl') && document.querySelector('.pbody mark.hl').textContent`);
    ok(kept === mk, 'tải lại vẫn còn chỗ tô: ' + kept);
    await ev(`document.querySelector('.pbody mark.hl').click()`);
    await waitFor(`!document.querySelector('.hlbar').hidden`);
    await ev(`document.querySelector('.hlbar .hlbtn').click()`);
    ok(await ev(`!document.querySelector('mark.hl') && !Object.keys(localStorage).some(k=>k.startsWith('n2hl:'))`), 'xóa tô được');

    // 4) làm bài đọc: bôi đen chữ lựa chọn không chọn đáp án; bấm thường thì chọn
    await go('#/lam/n2-2026-07/doc', 1280, 1000);
    await waitFor(`document.querySelector('.test-option .ot')`);
    const sel = await ev(`(()=>{const o=document.querySelector('.test-option'); const t=o.querySelector('.ot'); const r=document.createRange(); r.selectNodeContents(t);
      const s=getSelection(); s.removeAllRanges(); s.addRange(r); const txt=s.toString(); o.click(); return [txt.length, o.getAttribute('aria-pressed')];})()`);
    ok(sel[0] > 0 && sel[1] === 'false', 'bôi đen chữ lựa chọn được, không bị tính là chọn: ' + JSON.stringify(sel));
    const pick = await ev(`(()=>{getSelection().removeAllRanges(); const o=document.querySelector('.test-option'); o.click(); return o.getAttribute('aria-pressed');})()`);
    ok(pick === 'true', 'bấm thường thì chọn: ' + pick);
  } catch (e) { fails++; console.error('FAIL', e); }
  ws.close(); child.kill();
  console.log(fails ? fails + ' lỗi' : 'Tất cả đạt');
  process.exit(fails ? 1 : 0);
})();
