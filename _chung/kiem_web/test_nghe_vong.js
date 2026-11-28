const assert = require('node:assert/strict');
const path = require('node:path');
const P = require('../../JLPT N2 - 32 đề web/assets/nghe.js');

assert.equal(P.scaled60(0, 0), 0);
assert.equal(P.scaled60(19, 30), 38);

const exam = {
  id: 'test-ky',
  label: 'Test',
  mondai: [
    { n: 1, kind: '課題理解', items: [
      { id: 'test-ky-m1-1', no: '1', answer: 1 },
      { id: 'test-ky-m1-2', no: '2', answer: 2 },
      { id: 'test-ky-m1-3', no: '3', answer: 3 },
    ] },
    { n: 2, kind: '要点理解', items: [
      { id: 'test-ky-m2-1', no: '1', answer: 1 },
      { id: 'test-ky-m2-2', no: '2', answer: 2 },
    ] },
  ],
};
const picks = {
  'test-ky-m1-1': 1,  // đúng
  'test-ky-m1-2': 3,  // sai
  // test-ky-m1-3 bỏ trống
  'test-ky-m2-1': 1,  // đúng
  // test-ky-m2-2 bỏ trống
};
const rs = P.roundScore(exam, picks);
assert.equal(rs.ok, 2);
assert.equal(rs.done, 3);
assert.equal(rs.max, 5);
assert.equal(rs.sc, 24);
assert.deepEqual(rs.per.map(r => [r.n, r.ok, r.done, r.max]), [[1, 1, 2, 3], [2, 1, 1, 2]]);

console.log('OK');
