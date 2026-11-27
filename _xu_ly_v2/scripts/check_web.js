// Kiem tra cu phap + so cau cua data trang 32 de. Chay: node check_web.js
const fs = require('fs'), vm = require('vm'), path = require('path');
const dir = 'd:/N2/JLPT N2 - 32 đề web/data';
const FINAL = 'd:/N2/_xu_ly_v2/build/final';
const win = { N2DATA: {} };
const ctx = { window: win };
let bad = 0, total = 0;
function load(f) {
  try { vm.runInNewContext(fs.readFileSync(path.join(dir, f), 'utf8'), ctx, { filename: f }); }
  catch (e) { console.log('LOI cu phap', f, e.message); bad++; }
}
load('index.js');
const idx = win.N2DATA.__index;
console.log('index: %d de, %d dang, %d muc tim kiem, total=%d', idx.exams.length, idx.kinds.length, idx.search.length, idx.total);
for (const f of fs.readdirSync(dir).filter(x => /^n2-\d{4}-\d{2}\.js$/.test(x)).sort()) {
  load(f);
  const id = f.replace('.js', '');
  const d = win.N2DATA[id];
  if (!d) { console.log('THIEU', id); bad++; continue; }
  let n = 0, noAns = 0;
  for (const s of d.sections) for (const mo of s.mondai) for (const q of mo.qs) {
    n++;
    if (q.o.length !== 4 || !(q.a >= 1 && q.a <= 4)) noAns++;
    if (q.p && !d.passages[q.p]) { console.log('thieu passage', id, q.no); bad++; }
  }
  const src = JSON.parse(fs.readFileSync(path.join(FINAL, id + '.json'), 'utf8').replace(/^\uFEFF/, ''));
  let m = 0; for (const s of src.sections) for (const mo of s.mondai) m += mo.qs.length;
  const ok = n === m && n === idx.exams.find(e => e.id === id).total && !noAns;
  if (!ok) { console.log('LECH', id, n, m, noAns); bad++; }
  total += n;
}
console.log('Tong cau: %d (ky vong 2347), loi: %d', total, bad);
process.exit(total === 2347 && bad === 0 ? 0 : 1);
