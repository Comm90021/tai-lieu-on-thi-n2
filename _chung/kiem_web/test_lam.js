const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const site = path.resolve(__dirname, '../../JLPT N2 - 32 đề web');
const { encodeSet, decodeSet, drawSet, rerollOne, scoreDoc, scoreNghe, scaled } = require(path.join(site, 'assets/lam.js'));

function read(part, id) {
  const context = { window: {} };
  const prefix = part === 'doc' ? 'data' : 'data/nghe';
  vm.runInNewContext(fs.readFileSync(path.join(site, prefix, id + '.js'), 'utf8'), context);
  return context.window[part === 'doc' ? 'N2DATA' : 'N2NGHE'][id === 'index' ? '__index' : id];
}

const exams = { doc: [...read('doc', 'index').exams, { id: 'du-doan-chot' }], nghe: read('nghe', 'index').exams };
const pool = [];
let empty = 0;
for (const [part, entries] of Object.entries(exams)) for (const { id } of entries) {
  const e = read(part, id);
  const groups = part === 'doc' ? e.sections.flatMap(s => s.mondai) : e.mondai;
  for (const m of groups) {
    const count = (m.qs || m.items).length;
    if (!count) empty++;
    pool.push({ part, n: m.n, ex: id, y: Number(id.slice(3, 7)), count, done: (m.n + Number(id.slice(3, 7))) % 3 === 0 });
  }
}
assert.ok(empty > 0);
const one = 'b~1907.x.x.x.x.x.x.x.x.x.x.x.x.x~x.x.x.x.x';
assert.equal(encodeSet(decodeSet(one, exams)), one);
assert.equal(decodeSet(one.replace('1907','1912'), { doc: ['n2-2019-07'] }), null);
assert.equal(decodeSet(one.replace('1907','1920'), exams), null);
assert.equal(decodeSet('b~1907~x', exams), null);
assert.equal(decodeSet('du-doan-chot', exams).nghe.filter(Boolean).length, 5);
assert.equal(decodeSet('n2-2026-07', exams).doc.filter(Boolean).length, 14);

let state = 91267;
const rng = () => ((state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 2 ** 32);
let checks = 0;
for (let i = 0; i < 1000; i++) {
  const from = 2010 + i % 11, to = 2023 + i % 4;
  const opts = { from, to, preferNew: i % 5 !== 0, uniqueExam: i % 7 !== 0, includeNghe: i % 3 !== 0 };
  const set = drawSet(pool, opts, rng);
  assert.deepEqual(decodeSet(encodeSet(set), exams), set);
  for (const [part, slots] of Object.entries(set)) {
    const seen = [];
    for (const [j, id] of slots.entries()) {
      if (part === 'nghe' && !opts.includeNghe) { assert.equal(id, null); continue; }
      let available = pool.filter(r => r.part === part && r.n === j + 1 && r.count > 0 &&
        /^n2-/.test(r.ex) && r.y >= from && r.y <= to);
      if (opts.preferNew && available.some(r => !r.done)) available = available.filter(r => !r.done);
      if (opts.uniqueExam && available.some(r => !seen.includes(r.ex))) available = available.filter(r => !seen.includes(r.ex));
      assert.ok(available.some(r => r.ex === id));
      seen.push(id);
      checks++;
    }
  }
}
const opts = { from: 2010, to: 2026, preferNew: false, uniqueExam: true, includeNghe: true };
const first = drawSet(pool, opts, rng);
const changed = rerollOne(first, 'doc', 14, pool, opts, rng);
assert.notEqual(changed.doc[13], first.doc[13]);
assert.deepEqual(changed.doc.slice(0, 13), first.doc.slice(0, 13));
assert.deepEqual(changed.nghe, first.nghe);
assert.equal(new Set(changed.doc).size, 14);
const onlyDone = [{ part: 'doc', n: 1, ex: 'n2-2026-07', y: 2026, done: true }];
assert.equal(drawSet(onlyDone).doc[0], 'n2-2026-07');
assert.equal(drawSet([...onlyDone, { ...onlyDone[0], n: 2 }]).doc[1], 'n2-2026-07');

const doc = scoreDoc([{ n: 1, qs: [{ id: 'a', a: 2 }, { id: 'b', a: 3 }] },
  { n: 7, qs: [{ id: 'c', a: 3 }] }, { n: 10, qs: [{ id: 'd', a: 4 }, { id: 'e', a: 3 }] }],
{ a: 2, b: 1, c: 3, d: 4 });
assert.deepEqual(doc, { ok: 3, max: 5, blank: 1, per: { 1: [1, 2], 7: [1, 1], 10: [1, 2] },
  bands: [[1, 2], [1, 1], [1, 2]], sc: { lk: 40, dk: 30 } });
assert.deepEqual(scoreNghe([{ n: 5, items: [{ id: 'a', answer: 4 }, { id: 'b', answer: 3 }, { id: 'c', answer: 2 }] }],
  { a: 4, b: 2 }), { ok: 1, max: 3, blank: 1, per: { 5: [1, 3] }, sc: { ck: 20 } });
assert.equal(scaled(1, 7), 9);
assert.equal(scaled(7, 7), 60);
assert.equal(scaled(0, 0), 0);
console.log('1.000 bộ bốc, ' + checks + ' 問題, ' + empty + ' 問題 rỗng trong dữ liệu. Mã, bốc lại và chấm điểm đều đạt.');
