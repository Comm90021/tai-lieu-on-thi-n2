'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const context = vm.createContext({ window: {} });
for (const file of ['data/tuvung.js', 'assets/tv.js']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, '..', file), 'utf8'), context, { filename: file });
}
const { N2TV: data, N2TVCORE: core } = context.window;
const { words, books } = data;
const index = core.indexWords(words);
const plain = value => JSON.parse(JSON.stringify(value));
const mapped = (word, ...details) => [core.wordKey(word), details];

assert.equal(core.normalize('ĐIỆN THOẠI'), 'dien thoai');
assert.equal(core.normalize('カタカナ・ｶﾞｯｺｳ'), core.normalize('かたかな・がっこう'));
assert.notEqual(core.normalize('が'), core.normalize('か'));
assert.equal(core.normalize('ấ Đ'), 'a d');
console.log('OK normalize (Vietnamese, kana, dakuten)');

assert.equal(new Set(index.map(item => item.key)).size, words.length, 'stable keys must be unique');
let seed = 396292391;
const rand = max => {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return Math.floor(seed / 4294967296 * max);
};
const original = {}, expected = {};
const now = 1795949300123;
for (const word of words) {
  const s = rand(4), miss = rand(100);
  if (s) {
    original[core.wordKey(word)] = [s, miss, rand(now)];
    expected[core.wordKey(word)] = [s, Math.min(miss, 63), now];
  }
}
const code = core.pack(words, original);
assert.match(code, /^[\w-]+$/);
assert.deepEqual(plain(core.unpack(words, code, now)), expected);
assert.deepEqual(plain(core.unpack(words, core.pack(words, {}), now)), {});
assert.throws(() => core.unpack(words, code.slice(0, -3), now));
assert.throws(() => core.unpack(words, '%!', now));
console.log('OK pack/unpack (' + words.length + ' words including s=3, malformed codes, runs over 255)');

const statusPriority = [0, 3, 1, 2];
for (let a = 0; a < 4; a++) {
  for (let b = 0; b < 4; b++) {
    const left = a ? Object.fromEntries([mapped(words[0], a, 5, 100)]) : {};
    const right = b ? Object.fromEntries([mapped(words[0], b, 9, 200)]) : {};
    const s = statusPriority[Math.max(statusPriority.indexOf(a), statusPriority.indexOf(b))];
    const expected = s ? Object.fromEntries([mapped(words[0], s, b ? 9 : 5, now)]) : {};
    assert.deepEqual(plain(core.merge(left, right, now)), expected);
    assert.deepEqual(plain(core.merge(right, left, now)), expected);
  }
}
assert.deepEqual(plain(core.cleanState(original)), original);
console.log('OK merge (all state pairs, priority 2 > 1 > 3, max misses)');

const selected = ['M2', 'T25'];
const inScope = word => word[9].some(([key]) => selected.includes(key));
const bookCount = word => new Set(word[9].map(([key]) => key).filter(key => key !== 'DE')).size;
const answerCount = word => word[10].filter(item => item[3] === 'a').length;
const eligible = Array.from(words, (word, id) => ({ word, id })).filter(({ word }) => inScope(word));
const base = { books: selected, tab: 'all', order: 'book' };
const matched = (state, options = {}) => Array.from(core.queue(index, state, { ...base, ...options }));
const ids = entries => entries.map(({ id }) => id);
assert.deepEqual(matched({}), ids(eligible));
assert.deepEqual(matched({}, { books: [] }), []);
const fresh = eligible.filter(({ word }) => !original[core.wordKey(word)]);
assert.equal(matched({}, { books: books.map(book => book.key), order: 'exam' }).length, 5796);
assert.deepEqual(matched(original), ids(eligible));
assert.deepEqual(matched(original, { tab: 'unread' }), ids(fresh));
assert.deepEqual(matched(original, { hideKnown: true }),
  ids(eligible.filter(({ word }) => original[core.wordKey(word)]?.[0] !== 1)));
assert.deepEqual(matched(original, { tab: 'unread', filters: { multi: true, exam: true } }),
  ids(fresh.filter(({ word }) => bookCount(word) >= 2 && answerCount(word))));
assert.deepEqual(matched(original, { tab: 'unread', filters: { kata: true } }),
  ids(fresh.filter(({ word }) => /^[ァ-ヿー]+$/.test(word[0]))));
assert.deepEqual(matched(original, { tab: 'unread', order: 'exam' }),
  ids([...fresh].sort((a, b) => answerCount(b.word) - answerCount(a.word))));
assert.deepEqual(matched(original, { tab: 'unread', order: 'multi' }),
  ids([...fresh].sort((a, b) => bookCount(b.word) - bookCount(a.word))));
const ranks = core.randomOrder(81, words.length);
const shuffled = matched(original, { tab: 'unread', order: 'shuffle', ranks });
assert.deepEqual(shuffled, matched(original, { tab: 'unread', order: 'shuffle', ranks: core.randomOrder(81, words.length) }));
assert.notDeepEqual(shuffled, matched(original, { tab: 'unread', order: 'shuffle', ranks: core.randomOrder(82, words.length) }));
assert.deepEqual([...shuffled].sort((a, b) => a - b), ids(fresh));
const review = eligible.filter(({ word }) => original[core.wordKey(word)]?.[0] === 2)
  .map(value => ({ ...value, state: original[core.wordKey(value.word)] }));
const old = (a, b) => a.state[2] - b.state[2] || a.id - b.id;
assert.deepEqual(matched(original, { tab: 'review', order: 'old', filters: { kata: true } }),
  ids([...review].filter(({ word }) => /^[ァ-ヿー]+$/.test(word[0])).sort(old)));
assert.deepEqual(matched(original, { tab: 'review', order: 'miss' }),
  ids([...review].sort((a, b) => b.state[1] - a.state[1] || old(a, b))));
const sample = eligible.find(({ word }) => word[2].includes(' '));
assert.ok(sample);
assert.ok(matched({}, { tab: 'all', query: core.normalize(sample.word[2]) }).includes(sample.id));
assert.deepEqual(matched(original, { tab: 'review', query: sample.word[0] }),
  ids([...review].filter(({ word }) => core.normalize(word.slice(0, 5).join('\n')).includes(core.normalize(sample.word[0]))).sort(old)));
console.log('OK queues (scope, filters, search in All and Red, Unread, hide known, all sort orders)');

for (const [month, date, days, passed, perDay] of [[10, 29, 7, false, 178], [11, 5, 1, false, 1240],
  [11, 6, 0, false, 1240], [11, 7, 0, true, 1240]]) {
  const local = new Date(2026, month, date, 23, 59);
  assert.deepEqual(plain(core.plan(1240, local)), { days, passed, perDay });
}
assert.equal(core.dayKey(new Date(2026, 11, 5, 23)), '2026-12-05');
console.log('OK plan (29/11, 05/12, 06/12, 07/12)');

for (const [top, h, viewport, n, expected] of [
  [0, 40, 700, 5796, [0, 48]],
  [79, 40, 80, 5796, [0, 34]],
  [80000, 40, 720, 5796, [1970, 2048]],
  [5790 * 40, 40, 720, 5796, [5760, 5796]],
  [6000 * 40, 40, 720, 5796, [5766, 5796]],
  [0, 64, 760, 5, [0, 5]],
  [0, 64, 760, 0, [0, 0]]
]) assert.deepEqual(Array.from(core.virtualWindow(top, h, viewport, n)), expected);
assert.deepEqual(Array.from(core.virtualWindow(760, 76, 760, 100, 3)), [7, 23]);
console.log('OK virtual window (start, partial row, middle, end, trailing space, short/empty, grid)');

const uneven = core.makeTops([12.5, 100, 7.5]);
assert.equal(Object.prototype.toString.call(uneven), '[object Float64Array]');
assert.deepEqual(Array.from(uneven), [0, 12.5, 112.5, 120]);
for (const [heights, y, expected] of [
  [[], -1, -1], [[], 100, -1], [[12], -5, 0], [[12], 50, 0],
  [[12.5, 100, 7.5], 12.49, 0], [[12.5, 100, 7.5], 12.5, 1],
  [[12.5, 100, 7.5], 112.5, 2], [[12.5, 100, 7.5], 180, 2]
]) assert.equal(core.rowAt(core.makeTops(heights), y), expected);
for (const [heights, top, viewport, buffer, expected] of [
  [[], 0, 400, 0, [0, 0]], [[30], -10, 20, 0, [0, 1]], [[30], 40, 20, 0, [1, 1]],
  [[12.5, 100, 7.5], 12.5, 100, 0, [1, 2]], [[12.5, 100, 7.5], 30, 20, 30, [0, 2]],
  [[12.5, 100, 7.5], 115, 20, 0, [2, 3]]
]) assert.deepEqual(Array.from(core.virtualWindowVar(core.makeTops(heights), top, viewport, buffer)), expected);
console.log('OK variable heights (prefix sums, binary search and viewport boundaries)');

const before = { layout: 'grid', preset: 'reading', mask: 14, books: ['M2'], order: 'shuffle', speed: 3 };
const migrated = core.migratePrefs(before, 2, ['M2', 'DE']);
assert.deepEqual(plain([migrated.layout, migrated.preset, migrated.mask, migrated.books, migrated.order, migrated.speed,
  migrated.fields, migrated.scale]), ['card', 'all', 0, ['M2'], 'shuffle', 3, 2036, 1]);
const customized = core.migratePrefs({ ...migrated, layout: 'table', preset: 'meaning', mask: 12, fields: 0, scale: 1.5 }, 3, []);
assert.deepEqual(plain([customized.layout, customized.preset, customized.mask, customized.fields, customized.scale]),
  ['table', 'meaning', 12, 0, 1.5]);
assert.equal(before.layout, 'grid');
console.log('OK preferences v2 → v3 (preserves books and order, applies defaults once)');

const timings = [];
for (let i = 0; i < 20; i++) {
  const t = performance.now();
  matched(original, { books: books.map(book => book.key), tab: 'all', order: 'shuffle', ranks, query: 'a' });
  matched(original, { books: books.map(book => book.key), tab: 'review', order: 'miss' });
  timings.push(performance.now() - t);
}
timings.sort((a, b) => a - b);
console.log('Queue benchmark (lookup + review, all books): median ' + timings[10].toFixed(2) + ' ms; max ' + timings[19].toFixed(2) + ' ms');
console.log('All N2TV core checks passed.');
