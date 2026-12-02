const assert = require('node:assert/strict');
const mobileCDP = require('./mobile_cdp');

mobileCDP(async ({ call, evaluate, waitFor, go, clickText, mobile, real }) => {
    await go('#/luyen');
    await waitFor('!!document.querySelector(".luyen-options")');
    await mobile();
    await evaluate('window.originalRandom = Math.random; window.testRandom = [0, 0.45, 0.8]; Math.random = () => testRandom.shift() ?? 0.5');
    await clickText('▶ Bắt đầu');
    const randomQ = 'document.querySelector(".practice .q")?.dataset.qid';
    const questions = [];
    for (let i = 0; i < 3; i++) {
      if (i) await clickText('Câu tiếp ›');
      await waitFor(`location.hash.endsWith("?nn=doc") && !!document.querySelector(".practice .test-option") &&
        !${JSON.stringify(questions)}.includes(${randomQ})`);
      questions.push(await evaluate(randomQ));
      assert.equal(await evaluate('Object.keys(N2DATA).filter(k => k.startsWith("n2-")).length'), i + 1);
      await evaluate(`(() => {
        const id = ${randomQ}, exam = N2DATA[id.replace(/-\\d+$/, '')];
        const q = exam.sections.flatMap(s => s.mondai).flatMap(m => m.qs).find(q => q.id === id);
        document.querySelectorAll(".practice .test-option")[q.a - 1].click();
      })()`);
      assert.equal(await evaluate('document.querySelector(".random-status").textContent'), 'Ngẫu nhiên · Tất cả đọc · đã làm ' + (i + 1) + ' · đúng ' + (i + 1));
      await mobile();
    }
    assert.equal(new Set(questions).size, 3);
    await clickText('‹ Câu trước');
    await waitFor(randomQ + ' === ' + JSON.stringify(questions[1]) + ' && !!document.querySelector(".practice .chosen.right")');
    await clickText('Câu tiếp ›');
    await waitFor(randomQ + ' === ' + JSON.stringify(questions[2]) + ' && !!document.querySelector(".practice .chosen.right")');
    await go('#/luyen');
    await clickText('Nghe');
    await clickText('問題5');
    await evaluate(`(() => {
      const play = N2Player.prototype.play;
      N2Player.prototype.play = function () { window.testAudio = this.audio.getAttribute('src'); return play.call(this); };
    })()`);
    await clickText('▶ Bắt đầu');
    await waitFor('location.hash.endsWith("?nn=m5") && !!window.testAudio && !!document.querySelector(".practice .opt")');
    assert.equal(await evaluate('Object.keys(N2NGHE).filter(k => k.startsWith("n2-")).length'), 1);
    assert.ok(await evaluate('location.hash.includes("/m5/") && !location.hash.includes("du-doan-")'));
    await evaluate(`(() => {
      const [, , id, , no] = location.hash.split("?")[0].split("/");
      const it = N2NGHE[id].mondai.find(m => m.n === 5).items.find(it => it.no === no);
      document.querySelectorAll(".practice .opt")[it.answer % it.options.length].click();
      window.randomListenKey = "n2nghe:ans:" + it.id;
    })()`);
    await clickText('✓ Đã hiểu');
    assert.equal(await evaluate('JSON.parse(localStorage.getItem(randomListenKey)).w'), false);
    await clickText('↶ Bỏ đánh dấu');
    assert.equal(await evaluate('JSON.parse(localStorage.getItem(randomListenKey)).w'), true);
    assert.ok(await evaluate('document.querySelector(".random-status").textContent.endsWith("đã làm 1 · đúng 0")'));
    await evaluate('Math.random = originalRandom');
    await mobile();
    console.log('OK bốc ngẫu nhiên đọc/nghe, tải lười, câu trước/sau và đánh dấu khi luyện nghe');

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
    await clickText('✓ Đã hiểu');
    assert.equal(await evaluate(`JSON.parse(localStorage.getItem("n2de:ans:" + ${JSON.stringify(qid)})).w`), false);
    await clickText('↶ Bỏ đánh dấu');
    await clickText('Câu tiếp ›');
    await waitFor('document.querySelector(".practice .q")?.dataset.qid !== ' + JSON.stringify(qid) + ' && !!document.querySelector(".test-option")');
    await evaluate(`(() => {
      const id = ${randomQ};
      const q = N2DATA["n2-2026-07"].sections.flatMap(s => s.mondai).flatMap(m => m.qs).find(q => q.id === id);
      document.querySelectorAll(".practice .test-option")[q.a % q.o.length].click();
    })()`);
    console.log('OK luyện đọc, bài đọc, đáp án, lời giải và câu tiếp');
    await go('#/');
    await waitFor('!!document.querySelector(".wrongcard .chip")');
    const homeCount = () => evaluate('parseInt(document.querySelector(".wrongcard .chip").textContent, 10)');
    const count = await homeCount();
    await go('#/sai');
    await waitFor('!!document.querySelector(".wrong-panel.doc .wrong-item")');
    const wrongTabs = '[...document.querySelectorAll(".wrong-tabs button")]';
    const titles = await evaluate(wrongTabs + '.map(el => el.textContent)');
    assert.match(titles[0], /^Ngôn ngữ \+ Đọc hiểu \(\d+\)$/);
    assert.match(titles[1], /^Nghe \(\d+\)$/);
    assert.equal(await evaluate('document.querySelectorAll(".wrong-panel").length'), 1);
    const item = 'document.querySelector(' + JSON.stringify('.wrong-item[data-id="' + qid + '"]') + ')';
    assert.ok(await evaluate('!' + item + '.querySelector("details").open'));
    await clickText('読解');
    await evaluate(item + '.querySelector("summary").click()');
    await waitFor('!!' + item + '.querySelector(".chosen.wrong")');
    assert.ok(await evaluate('!!' + item + '.querySelector("details[open] .why")'));
    await mobile();
    const savedWrong = 'JSON.parse(localStorage.getItem("n2de:ans:" + ' + JSON.stringify(qid) + '))';
    const before = await evaluate(savedWrong);
    await evaluate(item + '.querySelector("button.understood-button").click()');
    assert.ok(await evaluate(item + '.classList.contains("understood") && ' + savedWrong + '.w'));
    await evaluate(item + '.querySelector("button.understood-button").click()');
    assert.ok(await evaluate('!' + item + '.classList.contains("understood")'));
    await evaluate(item + '.querySelector("button.understood-button").click()');
    await evaluate(wrongTabs + '[1].click()');
    await waitFor('!!document.querySelector(".wrong-panel.nghe .wrong-item")');
    assert.equal(await evaluate('document.querySelectorAll(".wrong-panel").length'), 1);
    assert.equal(await evaluate('localStorage.getItem("n2de:sai:tab")'), 'nghe');
    await clickText('Mở hết');
    await waitFor('!!document.querySelector(".listen-review .review-choice.bad")');
    assert.ok(await evaluate('!!document.querySelector(".listen-review .review-choice.ok")'));
    assert.equal(await evaluate('document.querySelectorAll("audio").length'), 0);
    await mobile();
    await clickText('▶ Nghe');
    assert.equal(await evaluate('document.querySelectorAll(".listen-review audio[src]").length'), 1);
    await evaluate('document.querySelectorAll(".listen-review")[1].querySelector("button").click()');
    assert.equal(await evaluate('document.querySelectorAll(".listen-review audio[src]").length'), 1);
    assert.ok(await evaluate('!!document.querySelectorAll(".listen-review")[1].querySelector("audio")'));
    await clickText('Gấp hết');
    assert.equal(await evaluate('document.querySelectorAll(".wrong-details[open], .listen-review audio").length'), 0);
    await go('#/');
    await waitFor('!!document.querySelector(".wrongcard .chip")');
    assert.equal(await homeCount(), count - 1);
    assert.deepEqual(await evaluate(savedWrong), { ...before, w: false, s: 0 });
    await go('#/sai');
    await waitFor('!!document.querySelector(".wrong-panel.nghe .wrong-item")');
    await evaluate(wrongTabs + '[0].click()');
    await waitFor('!!document.querySelector(".wrong-panel.doc .wrong-list")');
    assert.equal(await evaluate('!!' + item), false);
    console.log('OK tab câu sai, bộ lọc, chỉ phát theo yêu cầu, bỏ cờ sai và giảm số đếm ở 390px');
    await clickText('Luyện lại các câu sai');
    await waitFor('location.hash.includes("?sai=1") && !!document.querySelector(".test-option")');
    await evaluate('document.querySelector(".test-option").click()');
    await clickText('Làm lại câu này');
    assert.ok(await evaluate('!!document.querySelector(".test-option") && !document.querySelector(".practice .tick")'));
}).catch(error => { console.error(error); process.exitCode = 1; });
