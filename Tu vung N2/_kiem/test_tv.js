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
  const s = rand(3), miss = rand(100);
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
console.log('OK pack/unpack (' + words.length + ' words, malformed codes, runs over 255)');

const a = Object.fromEntries([mapped(words[0], 1, 2, 100), mapped(words[1], 2, 9, 100), mapped(words[3], 1, 1, 100)]);
const b = Object.fromEntries([mapped(words[0], 2, 1, 200), mapped(words[2], 1, 0, 200), mapped(words[3], 1, 3, 200)]);
const merged = Object.fromEntries([mapped(words[0], 2, 2, now), mapped(words[1], 2, 9, now),
  mapped(words[3], 1, 3, now), mapped(words[2], 1, 0, now)]);
assert.deepEqual(plain(core.merge(a, b, now)), merged);
assert.deepEqual(plain(core.merge(b, a, now)), merged);
assert.equal(a[core.wordKey(words[0])][0], 1);
console.log('OK merge (either side only, conflict, max misses, supplied timestamp)');

const selected = ['M2', 'T25'];
const inScope = word => word[9].some(([key]) => selected.includes(key));
const bookCount = word => new Set(word[9].map(([key]) => key).filter(key => key !== 'DE')).size;
const answerCount = word => word[10].filter(item => item[3] === 'a').length;
const eligible = Array.from(words, (word, id) => ({ word, id })).filter(({ word }) => inScope(word));
const base = { books: selected, tab: 'new', order: 'book' };
const matched = (state, options = {}) => Array.from(core.queue(index, state, { ...base, ...options }));
const ids = entries => entries.map(({ id }) => id);
assert.deepEqual(matched({}), ids(eligible));
assert.deepEqual(matched({}, { books: [] }), []);
const fresh = eligible.filter(({ word }) => !original[core.wordKey(word)]);
assert.deepEqual(matched(original), ids(fresh));
assert.deepEqual(matched(original, { filters: { multi: true, exam: true } }),
  ids(fresh.filter(({ word }) => bookCount(word) >= 2 && answerCount(word))));
assert.deepEqual(matched(original, { filters: { kata: true } }),
  ids(fresh.filter(({ word }) => /^[ァ-ヿー]+$/.test(word[0]))));
assert.deepEqual(matched(original, { order: 'exam' }),
  ids([...fresh].sort((a, b) => answerCount(b.word) - answerCount(a.word))));
assert.deepEqual(matched(original, { order: 'multi' }),
  ids([...fresh].sort((a, b) => bookCount(b.word) - bookCount(a.word))));
const ranks = core.randomOrder(81, words.length);
const shuffled = matched(original, { order: 'shuffle', ranks });
assert.deepEqual(shuffled, matched(original, { order: 'shuffle', ranks: core.randomOrder(81, words.length) }));
assert.notDeepEqual(shuffled, matched(original, { order: 'shuffle', ranks: core.randomOrder(82, words.length) }));
assert.deepEqual([...shuffled].sort((a, b) => a - b), ids(fresh));
const review = eligible.filter(({ word }) => original[core.wordKey(word)]?.[0] === 2)
  .map(value => ({ ...value, state: original[core.wordKey(value.word)] }));
const old = (a, b) => a.state[2] - b.state[2] || a.id - b.id;
assert.deepEqual(matched(original, { tab: 'review', order: 'old', filters: { kata: true } }),
  ids([...review].sort(old)));
assert.deepEqual(matched(original, { tab: 'review', order: 'miss' }),
  ids([...review].sort((a, b) => b.state[1] - a.state[1] || old(a, b))));
const sample = eligible.find(({ word }) => word[2].includes(' '));
assert.ok(sample);
assert.ok(matched({}, { tab: 'lookup', query: core.normalize(sample.word[2]) }).includes(sample.id));
assert.deepEqual(matched(original, { tab: 'lookup', status: '2' }), ids(review));
console.log('OK queues (scope, filters, search, status, all sort orders)');

for (const [month, date, days, passed, perDay] of [[10, 29, 7, false, 178], [11, 5, 1, false, 1240],
  [11, 6, 0, false, 1240], [11, 7, 0, true, 1240]]) {
  const local = new Date(2026, month, date, 23, 59);
  assert.deepEqual(plain(core.plan(1240, local)), { days, passed, perDay });
}
assert.equal(core.dayKey(new Date(2026, 11, 5, 23)), '2026-12-05');
console.log('OK plan (29/11, 05/12, 06/12, 07/12)');

const timings = [];
for (let i = 0; i < 20; i++) {
  const t = performance.now();
  matched(original, { books: books.map(book => book.key), tab: 'lookup', order: 'shuffle', ranks, query: 'a' });
  matched(original, { books: books.map(book => book.key), tab: 'review', order: 'miss' });
  timings.push(performance.now() - t);
}
timings.sort((a, b) => a - b);
console.log('Queue benchmark (lookup + review, all books): median ' + timings[10].toFixed(2) + ' ms; max ' + timings[19].toFixed(2) + ' ms');
console.log('All N2TV core checks passed.');
