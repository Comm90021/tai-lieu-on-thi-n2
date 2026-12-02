const assert = require('node:assert/strict');
const mobileCDP = require('./mobile_cdp');

mobileCDP(async ({ call, evaluate, waitFor, go, clickText, mobile, real }) => {
  async function click(selector) {
    const node = 'document.querySelector(' + JSON.stringify(selector) + ')';
    await waitFor('!!' + node);
    await evaluate(node + '.click()');
  }
  async function at(hash, selector) {
    await waitFor('location.hash === ' + JSON.stringify(hash) + ' && !!document.querySelector(' + JSON.stringify(selector) + ')');
    await mobile();
  }
  async function answer(part, correct) {
    await waitFor('!!document.querySelector(".practice .opt")');
    return evaluate('(' + ((part, correct) => {
      const [, , exam, section, no] = location.hash.split('?')[0].split('/');
      const reading = part === 'doc';
      const q = reading ? N2DATA[exam].sections.flatMap(s => s.mondai).flatMap(m => m.qs).find(q => q.id === section)
        : N2NGHE[exam].mondai.find(m => 'm' + m.n === section).items.find(q => q.no === no);
      const options = document.querySelectorAll('.practice .opt'), right = reading ? q.a : q.answer;
      options[correct ? right - 1 : right % options.length].click();
      return JSON.parse(localStorage.getItem((reading ? 'n2de:' : 'n2nghe:') + 'ans:' + q.id));
    }).toString() + ')(' + JSON.stringify(part) + ',' + correct + ')');
  }
  for (const part of ['doc', 'nghe']) {
    for (const n of [1, 2]) {
      const hash = part === 'doc' ? '#/luyen/' + real + '/' + real + '-' + n : '#/ky/' + real + '/m1/' + n;
      await go(hash);
      await at(hash, part === 'doc' ? '.practice .test-option' : '.practice .qno');
      assert.equal((await answer(part, false)).w, true);
    }
  }
  await go('#/sai');
  await at('#/sai', '.wrong-item');
  const tabs = '[...document.querySelectorAll(".wrong-tabs button")]';
  assert.deepEqual(await evaluate(tabs + '.map(b => b.textContent.match(/[0-9]+/)[0])'), ['2', '2']);
  for (const part of ['nghe', 'doc']) {
    await evaluate(tabs + '[' + (part === 'nghe' ? 1 : 0) + '].click()');
    await waitFor('!!document.querySelector(".wrong-panel.' + part + ' .wrong-item")');
    if (part === 'nghe') {
      await click('.wrong-details summary');
      await click('.listen-review h3 a');
      await clickText('‹ Câu đã sai');
      await at('#/sai', '.wrong-panel.nghe .wrong-item');
    }
    await clickText('Luyện lại các câu sai');
    for (const count of [1, 0]) {
      await waitFor('!!document.querySelector(".practice .opt:not(.done)") && !document.querySelector(".practice .chosen")');
      const rec = await answer(part, true);
      assert.equal(rec.w, false);
      assert.ok(rec.lastWrong > 0);
      await waitFor('document.body.innerText.includes("✔ Đúng — đã bỏ khỏi danh sách câu sai")');
      if (!count) { await at('#/luyen/het-sai', '.context-back'); break; }
      assert.ok(await evaluate('document.body.innerText.includes("Còn ' + count + ' câu sai")'));
      await mobile();
      const before = await evaluate('location.hash');
      await clickText('Câu tiếp ›');
      await waitFor('location.hash !== ' + JSON.stringify(before));
    }
    await clickText('‹ Về Câu đã sai');
    await at('#/sai', '.wrong-panel.' + part + ' .wrong-list');
    assert.ok(await evaluate(tabs + '.find(b => b.classList.contains("on")).textContent.endsWith("(0)")'));
  }
  await go('#/');
  await at('#/', '.wrongcard');
  assert.equal(await evaluate('document.querySelector(".wrongcard .chip").textContent'), '0 câu');
  for (const [origin, selector, back] of [
    ...[1, 2, 3, 4].map(i => ['#/', '.home-luyen a:nth-child(' + i + ')', 'Trang chủ']), ['#/luyen', '.luyen-options a', 'Chọn phần luyện'],
    ['#/ky/' + real, 'a.cell', 'Kỳ 7/2026'], ['#/dang/m3', '.qrow', '問題3 (theo dạng)'],
    ['#/dang/kanji-yomi', '.q a.no', '漢字読み (theo dạng)']
  ]) {
    await go(origin);
    await click(selector);
    await waitFor('!!document.querySelector(".practice .opt")');
    await mobile();
    const initial = await evaluate('location.hash');
    const expectedPrefix = origin.includes('/dang/m') ? '/m3/' : '';
    const next = 'document.querySelector(".practice nav .btn.primary, .practice button.btn.primary:last-child")';
    await evaluate(next + '.click()');
    await waitFor('location.hash !== ' + JSON.stringify(initial) + ' && !!document.querySelector(".practice .opt")');
    if (expectedPrefix) assert.ok((await evaluate('location.hash')).includes(expectedPrefix));
    if (origin.endsWith('kanji-yomi')) {
      assert.ok(await evaluate('N2APP.IDX.search.some(r => r[0] + "-" + r[1] === document.querySelector(".practice .q").dataset.qid && r[2] === 1)'));
    }
    await evaluate('history.back()');
    await at(initial, '.practice .opt');
    const label = await evaluate('document.querySelector(".context-back").textContent');
    if (origin.endsWith('kanji-yomi')) assert.ok(label.endsWith('(theo dạng)'));
    else assert.equal(label, '‹ ' + back);
    await click('.context-back');
    await at(origin, selector);
  }
  for (const [route, selector] of [['#/tim?q=' + encodeURIComponent('ため'), '.hit'], ['#/sao', '.hit']]) {
    if (route === '#/sao') {
      await go('#/de/' + real + '/moji');
      await click('.starbtn');
    }
    await go(route);
    await click(selector);
    await waitFor('!!document.querySelector(".examview .context-back")');
    const focused = await evaluate('location.hash');
    await click('.examview .btn.primary');
    await waitFor('!!document.querySelector(".practice .opt")');
    await click('.context-back');
    await at(route, selector);
    await evaluate('history.forward()');
    await at(focused, '.examview');
  }
  for (const part of ['doc', 'nghe']) {
    const overview = '#/lam/' + real, test = overview + '/' + part;
    await go('#/');
    await click('.real-exams a[href="' + overview + '"]');
    await at(overview, '.set-overview');
    const back = await evaluate('document.querySelector(".context-back").textContent');
    assert.equal(back, '‹ Trang chủ');
    for (const correct of [false, true]) {
      await click('.set-overview a[href="' + test + '"]');
      await at(test, part === 'doc' ? '.test-option' : '.qbox');
      const key = await evaluate('(' + ((part, real, correct) => {
        window.confirm = () => true;
        const doc = part === 'doc';
        const q = doc ? N2DATA[real].sections[0].mondai[0].qs[0] : N2NGHE[real].mondai[0].items[0];
        const opts = document.querySelector(doc ? '.test-doc .q' : '.qbox').querySelectorAll(doc ? '.test-option' : '.bub');
        const right = doc ? q.a : q.answer;
        opts[correct ? right - 1 : right % (doc ? q.o : q.options).length].click();
        return (doc ? 'n2de:' : 'n2nghe:') + 'ans:' + q.id;
      }).toString() + ')(' + [JSON.stringify(part), JSON.stringify(real), correct].join(',') + ')');
      await clickText('Nộp bài');
      await waitFor('location.hash.startsWith("#/lamlai/") && document.body.innerText.includes("Kết quả ·")');
      const rec = await evaluate('JSON.parse(localStorage.getItem(' + JSON.stringify(key) + '))');
      assert.equal(rec.w, !correct);
      assert.ok(rec.lastWrong > 0);
      await clickText('‹ Bộ đề');
      await at(overview, '.set-overview');
    }
  }
  console.log('OK 390px · đọc/nghe 2→1→0, tab nghe, 2 nguồn ngẫu nhiên, kỳ và dạng đọc/nghe');
}).catch(error => { console.error(error); process.exitCode = 1; });
