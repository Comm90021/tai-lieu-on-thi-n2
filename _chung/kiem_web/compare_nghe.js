const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const older = path.resolve(__dirname, '../../Luyen nghe N2/data');
const merged = path.resolve(__dirname, '../../JLPT N2 - 32 đề web/data/nghe');
const files = dir => fs.readdirSync(dir).filter(file => file.endsWith('.js')).sort();
function payload(dir, file, namespace) {
  const { window } = vm.runInNewContext(fs.readFileSync(path.join(dir, file), 'utf8') + '\n;({window});', { window: {} });
  return JSON.parse(JSON.stringify(window[namespace][file === 'index.js' ? '__index' : file.slice(0, -3)]));
}
assert.deepEqual(files(merged), files(older));
for (const file of files(older)) assert.deepEqual(payload(merged, file, 'N2NGHE'), payload(older, file, 'N2DATA'), file);
console.log(files(merged).length + '/' + files(older).length + ' JSON trùng khớp (gồm index).');
