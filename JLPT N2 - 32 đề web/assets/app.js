/* Vỏ chung, trang chủ và định tuyến bằng hash. */
(function (A) {
  'use strict';
  const { app, h, PRINT, DEMO, IDX, N, DD, EXAM, SEC_KEYS, store, doc, nghe, lam } = A;

  const pct = (n, max) => max ? Math.round(100 * n / max) : 0;
  const bar = (n, max) => h('div', { class: 'bar', 'aria-hidden': 'true' }, h('i', { style: 'width:' + pct(n, max) + '%' }));
  const link = (href, label, cls = 'btn') => h('a', { href, class: cls }, label);
  function examCard(e, read, answers) {
    const ear = nghe.examInfo(e.id);
    const heard = ear ? nghe.examStats(ear, answers) : null;
    const n = read.m[e.id] || 0;
    const chips = SEC_KEYS.map(key => link('#/de/' + e.id + '/' + key, IDX.sec[key].ja + ' ' + e.counts[key], 'chip'));
    if (heard) chips.push(link('#/de/' + e.id + '/choukai', '聴解 ' + heard.total, 'chip'));
    return h('article', { class: 'ecard card' + (e.id === 'du-doan-chot' ? ' chot' : '') },
      h('div', { class: 'row etop' }, link('#/de/' + e.id + '/moji', e.label, 'elab'),
        h('span', { class: 'muted small' }, e.total + ' câu đọc')),
      e.ghi_chu ? h('p', { class: 'muted small ghi' }, e.ghi_chu) : null,
      h('div', { class: 'esecs' }, chips),
      bar(n, e.total), h('div', { class: 'muted small' }, 'Đã đọc ' + pct(n, e.total) + '%'),
      heard ? [bar(heard.done, heard.total), h('div', { class: 'muted small' }, 'Đã nghe ' + heard.done + '/' + heard.total +
        (heard.done ? ' · đúng ' + pct(heard.ok, heard.done) + '%' : ''))] : null,
      link('#/lam/' + e.id, '✍ Làm đề', 'small exam-test'));
  }

  function viewHome() {
    document.title = 'JLPT N2 · 32 đề';
    const read = doc.countReadByExam();
    const answers = nghe.allAns();
    const listening = nghe.realExams();
    const heard = listening.reduce((acc, e) => {
      const stats = nghe.examStats(e, answers);
      return { done: acc.done + stats.done, total: acc.total + stats.total };
    }, { done: 0, total: 0 });
    const days = A.daysTo(new Date());
    const last = store.get('last');
    const recent = lam.recent();
    const recentList = recent.length ? h('ol', { class: 'recent-results' }, recent) : h('p', { class: 'small muted' }, 'Chưa có lần làm bài nào.');
    const select = h('select', { 'aria-label': 'Chọn kỳ thi' }, IDX.exams.map(e => h('option', { value: e.id }, e.label)));
    const luyenSelect = h('select', { 'aria-label': 'Chọn đề để luyện' }, IDX.exams.map(e => h('option', { value: e.id }, 'Đề ' + e.label)));
    const root = h('div', { class: 'home stack' },
      h('section', { class: 'hero' },
        h('div', null, h('h1', null, 'JLPT N2 · 32 đề'), h('p', { class: 'muted' }, 'Đọc và nghe đề thật từ 7/2010 đến 7/2026, kèm giải thích.'),
          last && EXAM[last.split('/')[0]] ? link('#/de/' + last, 'Tiếp tục: ' + EXAM[last.split('/')[0]].label, 'btn primary') : null),
        h('div', { class: 'count' }, h('div', { class: 'cdn' }, days > 0 ? 'Còn ' + days + ' ngày' : days === 0 ? 'Hôm nay thi!' : 'Đã qua kỳ thi'),
          h('div', { class: 'muted small' }, 'Kỳ thi 06/12/2026'), bar(read.all, IDX.total),
          h('div', { class: 'muted small' }, 'Đã đọc ' + read.all.toLocaleString('vi-VN') + '/' + IDX.total.toLocaleString('vi-VN') + ' câu đọc'),
          bar(heard.done, heard.total), h('div', { class: 'muted small' }, 'Đã nghe ' + heard.done + '/' + heard.total.toLocaleString('vi-VN') + ' câu nghe'))),
      h('section', { class: 'card stack home-test' }, h('h2', null, '✍️ Làm bài'),
        h('div', { class: 'row' }, link('#/boc', '🎲 Bốc đề ngẫu nhiên', 'btn primary'),
          h('form', { class: 'row', onsubmit: event => { event.preventDefault(); location.hash = '#/lam/' + select.value; } },
            select, h('button', { class: 'btn', type: 'submit' }, 'Làm nguyên đề này'))),
        h('h3', null, 'Lần làm gần nhất'), recentList),
      h('section', { class: 'card stack home-luyen' }, h('h2', null, '🎯 Luyện từng câu'),
        h('p', { class: 'muted small' }, 'Làm từng câu một: chọn xong hiện ngay đáp án + giải thích, rồi bấm “Câu tiếp ›”.'),
        h('div', { class: 'row' }, luyenSelect,
          h('a', { class: 'btn primary', href: 'javascript:void(0)', onclick: e => { e.preventDefault(); location.hash = '#/luyen/' + luyenSelect.value + '/moji'; } }, 'Ngôn ngữ'),
          h('a', { class: 'btn primary', href: 'javascript:void(0)', onclick: e => { e.preventDefault(); location.hash = '#/luyen/' + luyenSelect.value + '/dokkai'; } }, 'Đọc hiểu'),
          h('a', { class: 'btn primary', href: 'javascript:void(0)', onclick: e => { e.preventDefault(); location.hash = '#/ky/' + luyenSelect.value + '/m1/1'; } }, 'Nghe')),
        link('#/luyen', 'Xem bảng chọn theo từng đề ›', 'small')));

    if (DD.length) root.append(h('h2', { class: 'sh' }, '🎯 Đề dự đoán 12/2026'),
      h('div', { class: 'examgrid' }, DD.slice().sort((a, b) => (a.id !== 'du-doan-chot') - (b.id !== 'du-doan-chot')).map(e => examCard(e, read, answers))),
      h('div', { class: 'row dd-link' }, link('../Du%20doan%20N2/index.html', '📊 Báo cáo quy luật ra đề'),
        link('../Meo%20khoanh%20N2/index.html', '🃏 Mẹo khoanh khi bí')));

    root.append(h('h2', { class: 'sh' }, 'Theo đề (mới nhất trước)'),
      h('div', { class: 'examgrid real-exams' }, IDX.exams.map(e => examCard(e, read, answers))),
      h('h2', { class: 'sh' }, 'Học theo dạng'));
    for (const key of SEC_KEYS) {
      root.append(h('div', { class: 'secl muted small' }, IDX.sec[key].ja + ' · ' + IDX.sec[key].vi),
        h('div', { class: 'kinds' }, IDX.kinds.filter(k => k.sec === key).map(k =>
          h('a', { class: 'kind card', href: '#/dang/' + k.key },
            h('div', { class: 'ja kj' }, k.ja), h('div', { class: 'kv' }, k.vi), h('div', { class: 'muted small' }, k.count + ' câu')))));
    }
    const kindStats = new Map();
    for (const [id, answer] of Object.entries(answers)) {
      const parsed = nghe.parseItemId(id);
      if (!answer || !parsed || !listening.some(e => e.id === parsed.ex)) continue;
      const stat = kindStats.get(parsed.n) || { done: 0, ok: 0 };
      stat.done++;
      if (answer.ok) stat.ok++;
      kindStats.set(parsed.n, stat);
    }
    root.append(h('div', { class: 'secl muted small' }, '聴解 · Nghe'),
      h('div', { class: 'nghe' }, h('div', { class: 'grid kinds' }, N.__index.kinds.map(k => {
        const stat = kindStats.get(k.n) || { done: 0, ok: 0 };
        const count = listening.reduce((sum, e) => sum + (e.counts['m' + k.n] || 0), 0);
        return h('a', { class: 'card kind', href: '#/dang/m' + k.n }, h('div', { class: 'ja kj' }, k.kind),
          h('div', null, '問題' + k.n + ' · ' + k.kind_vi),
          h('div', { class: 'muted small' }, 'Đã làm ' + stat.done + '/' + count + (stat.done ? ' · đúng ' + pct(stat.ok, stat.done) + '%' : '')));
      }))),
      h('div', { class: 'nghe' }, h('a', { class: 'card wrongcard', href: '#/sai' }, h('b', null, '❌ Câu đã sai'), ' ',
        h('span', { class: 'chip' }, nghe.wrongIds(answers).length + lam.wrongIds().length + ' câu'),
        h('span', { class: 'muted small' }, ' · Làm lại đúng 2 lần liên tiếp để bỏ khỏi danh sách'))),
      h('footer', { class: 'small' }, link('../index.html', '← Tất cả tài liệu N2', 'muted')));
    app.replaceChildren(root);
  }

  async function viewWrong(tok) {
    document.title = 'Câu đã sai · JLPT N2';
    const listening = h('section', { class: 'nghe stack' }, h('h2', null, 'Nghe'));
    const reading = h('section', { class: 'doc stack' }, h('h2', null, 'Ngôn ngữ + Đọc hiểu'));
    app.replaceChildren(h('div', { class: 'stack' }, link('#/', '← Trang chủ', 'small'),
      h('h1', null, '❌ Câu đã sai'), reading, listening));
    await Promise.all([nghe.viewWrong(tok, listening), lam.viewWrong(tok, reading)]);
  }

  function viewLuyenChon() {
    document.title = 'Luyện từng câu · JLPT N2';
    const rows = [...DD, ...IDX.exams].map(e => h('div', { class: 'card luyen-row' },
      h('b', null, (e.du_doan ? '' : 'Đề ') + e.label),
      h('div', { class: 'row' },
        link('#/luyen/' + e.id + '/moji', '文字・語彙', 'btn'), link('#/luyen/' + e.id + '/bunpou', '文法', 'btn'),
        link('#/luyen/' + e.id + '/dokkai', '読解', 'btn'),
        N[e.id] || (N.__index && N.__index.exams.some(x => x.id === e.id)) ? link('#/ky/' + e.id + '/m1/1', '聴解 (nghe)', 'btn') : null)));
    app.replaceChildren(h('div', { class: 'stack' }, link('#/', '← Trang chủ', 'small'), h('h1', null, '🎯 Luyện từng câu'),
      h('p', { class: 'muted' }, 'Chọn đề và phần. Mỗi câu: chọn đáp án → hiện ngay đúng/sai, đáp án, giải thích → “Câu tiếp ›”. Bấm số câu bất kỳ trong trang đề cũng vào luyện câu đó.'),
      ...rows));
  }

  A.notFound = () => app.replaceChildren(h('p', null, 'Không tìm thấy trang. ', link('#/', 'Về trang chủ', '')));
  function route() {
    const tok = A.token = (A.token || 0) + 1;
    doc.resetObserver();
    nghe.cleanup();
    lam.cleanup();
    app.className = 'wrap';
    delete document.body.dataset.ready;
    window.scrollTo(0, 0);
    document.title = 'JLPT N2 · 32 đề';
    const hash = location.hash.slice(1) || '/';
    const queryAt = hash.indexOf('?');
    const path = queryAt < 0 ? hash : hash.slice(0, queryAt);
    const params = new URLSearchParams(queryAt < 0 ? '' : hash.slice(queryAt + 1));
    let parts;
    try { parts = path.split('/').filter(Boolean).map(decodeURIComponent); }
    catch (_) { return A.notFound(); }
    const [screen, id, section, no] = parts;
    function run(fn, cls) {
      if (cls) app.classList.add(cls);
      return Promise.resolve().then(() => { if (tok === A.token) return fn(); }).catch(error => {
        if (tok !== A.token) return;
        app.replaceChildren(h('p', { class: 'bad' }, 'Lỗi: ' + error.message), link('#/', 'Về trang chủ'));
      });
    }
    if (!screen) return run(viewHome, 'doc');
    if (screen === 'de' && id) {
      if (section === 'choukai') return run(() => PRINT ? nghe.viewPrint(id, tok) : nghe.viewExam(id, tok), 'nghe');
      return run(() => doc.viewExam(id, section, no, tok), 'doc');
    }
    if (screen === 'ky' && id) {
      if (PRINT) return run(() => nghe.viewPrint(id, tok), 'nghe');
      if (section && /^m[1-5]$/.test(section)) return run(() => nghe.viewPractice(id, Number(section.slice(1)), no || '1', tok), 'nghe');
      if (!section) return location.replace('#/de/' + id + '/choukai');
    }
    if (screen === 'thi' && id) return run(() => nghe.viewMock(id, tok), 'nghe');
    if (screen === 'dang' && id) {
      if (/^m[1-5]$/.test(id)) return run(() => nghe.viewKind(Number(id.slice(1)), tok), 'nghe');
      return run(() => doc.viewKind(id, tok), 'doc');
    }
    if (screen === 'lamlai' && id) return run(() => lam.viewReplay(id, tok), 'lam');
    if (screen === 'luyen' && !id) return run(viewLuyenChon, 'doc');
    if (screen === 'luyen' && id && section) return run(() => doc.viewPractice(id, section, params.get('sai') === '1', tok), 'doc');
    if (screen === 'sai') return run(() => viewWrong(tok));
    if (screen === 'sao') return run(doc.viewStars, 'doc');
    if (screen === 'tim') return run(() => doc.viewSearch(params.get('q') || ''), 'doc');
    if (screen === 'boc') return run(() => lam.viewDraw(tok), 'lam');
    if (screen === 'lam' && id && (!section || ['doc', 'nghe'].includes(section))) return run(() => lam.viewSet(id, section, tok), 'lam');
    A.notFound();
  }
  A.route = route;
  document.documentElement.classList.toggle('is-print', PRINT);
  doc.applyViPref();
  if (DEMO) {
    const report = message => {
      const old = document.body.dataset.jsError;
      document.body.dataset.jsError = old ? old + '\n' + message : message;
    };
    window.addEventListener('error', e => { if (e.message) report(e.message); });
    window.addEventListener('unhandledrejection', e => report(String(e.reason)));
  }
  document.getElementById('searchForm').addEventListener('submit', event => {
    event.preventDefault();
    location.hash = '#/tim?q=' + encodeURIComponent(document.getElementById('searchInput').value.trim());
  });
  document.getElementById('themeBtn').addEventListener('click', () => {
    const current = document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    const theme = current === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = theme;
    store.set('theme', theme);
  });
  window.addEventListener('hashchange', route);
  route();
})(window.N2APP);
