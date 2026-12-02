/* Vỏ chung, trang chủ và định tuyến bằng hash. */
(function (A) {
  'use strict';
  const { app, h, PRINT, DEMO, IDX, N, DD, EXAM, SEC_KEYS, store, ngheStore, doc, nghe, lam } = A;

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
        h('div', { class: 'row' }, [['ngon-ngu', 'Ngôn ngữ'], ['dokkai', 'Đọc hiểu'], ['nghe', 'Nghe'], ['tron', 'Trộn tất cả']]
          .map(([key, label]) => link(randomStart(key), '🎲 ' + label, 'btn primary')))),
      h('a', { class: 'card wrongcard', href: '#/sai' }, h('b', null, '❌ Câu đã sai'), ' ',
        h('span', { class: 'chip' }, nghe.wrongIds(answers).length + lam.wrongIds().length + ' câu'), h('span', { class: 'small' }, 'Làm đúng 1 lần là tự bỏ khỏi danh sách')));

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
      h('footer', { class: 'small' }, link('../index.html', '← Tất cả tài liệu N2', 'muted')));
    app.replaceChildren(root);
  }

  const listenKeys = N.__index.kinds.map(k => 'm' + k.n);
  const labels = {
    doc: 'Tất cả đọc', 'ngon-ngu': 'Ngôn ngữ', nghe: 'Nghe', tron: 'Trộn tất cả',
    ...Object.fromEntries(SEC_KEYS.map(k => [k, IDX.sec[k].ja])),
    ...Object.fromEntries(listenKeys.map(k => [k, '問題' + k.slice(1)]))
  };
  const randomPart = key => Object.prototype.hasOwnProperty.call(labels, key);
  const chip = (label, active, onclick) => h('button', {
    class: 'chip' + (active ? ' on' : ''), type: 'button', 'aria-pressed': String(active), onclick
  }, label);

  const pendingUnderstood = new Map();
  function clearWrong(storage, key) {
    const rec = storage.json(key);
    if (rec?.w) storage.set(key, JSON.stringify({ ...rec, w: false, s: 0 }));
  }
  function flushUnderstood() {
    for (const apply of pendingUnderstood.values()) apply();
    pendingUnderstood.clear();
  }
  A.understoodButton = (part, id, target, defer = false) => {
    const storage = part === 'nghe' ? ngheStore : store;
    const key = 'ans:' + id, pendingKey = part + ':' + id;
    let marked = defer && pendingUnderstood.has(pendingKey);
    let before, cleared;
    const button = h('button', { class: 'btn understood-button', type: 'button', onclick() {
      marked = !marked;
      if (defer) {
        if (marked) pendingUnderstood.set(pendingKey, () => clearWrong(storage, key));
        else pendingUnderstood.delete(pendingKey);
      } else if (marked) {
        before = storage.get(key);
        clearWrong(storage, key);
        cleared = storage.get(key);
      } else if (before !== cleared && storage.get(key) === cleared) storage.set(key, before);
      sync();
    } });
    function sync() {
      target.classList.toggle('understood', marked);
      button.textContent = marked ? '↶ Bỏ đánh dấu' : '✓ Đã hiểu';
    }
    sync();
    return button;
  };
  let refreshWrong = false;
  window.addEventListener('pagehide', event => {
    refreshWrong = event.persisted && pendingUnderstood.size > 0;
    flushUnderstood();
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted && refreshWrong) A.route();
    refreshWrong = false;
  });

  async function viewWrong(tok) {
    document.title = 'Câu đã sai · JLPT N2';
    const part = store.get('sai:tab') === 'nghe' ? 'nghe' : 'doc';
    entry.tab = part; saveEntry();
    const ids = { doc: lam.wrongIds(), nghe: nghe.wrongIds(nghe.allAns()) };
    const tabs = h('div', { class: 'row wrong-tabs', 'aria-label': 'Nhóm câu sai' },
      [['doc', 'Ngôn ngữ + Đọc hiểu'], ['nghe', 'Nghe']].map(([key, title]) =>
        chip(title + ' (' + ids[key].length + ')', key === part, () => {
          if (key === part) return;
          entry.tab = key; entry.filter = null; saveEntry(); store.set('sai:tab', key);
          A.route();
        })));
    const host = h('section', { class: part + ' stack wrong-panel', 'aria-label': part === 'doc' ? 'Ngôn ngữ + Đọc hiểu' : 'Nghe' });
    app.replaceChildren(h('div', { class: 'stack' }, A.back(),
      h('h1', null, '❌ Câu đã sai'), tabs, host));
    const progress = nghe.progressBar();
    host.append(h('div', { class: 'nghe' }, progress));
    const data = await (part === 'doc' ? lam : nghe).wrongRows(ids[part], tok, progress);
    if (tok !== A.token || !data) return;
    const { rows, stop } = data;
    const filters = h('div', { class: 'row wrong-filters', 'aria-label': 'Lọc theo phần' });
    const list = h('div', { class: 'stack wrong-list' });
    const actions = h('div', { class: 'row' });
    let filter = entry.filter || 'all', visible = rows;
    const retry = h('button', { class: 'btn primary', type: 'button', onclick: () =>
      begin(visible.find(r => !pendingUnderstood.has(part + ':' + r.id))?.id) }, 'Luyện lại các câu sai');
    actions.append(retry,
      h('button', { class: 'btn', type: 'button', onclick: () => list.querySelectorAll('.wrong-details').forEach(d => { d.open = true; }) }, 'Mở hết'),
      h('button', { class: 'btn', type: 'button', onclick: () => {
        stop?.();
        list.querySelectorAll('.wrong-details').forEach(d => { d.open = false; });
      } }, 'Gấp hết'));
    function begin(id) {
      if (!id) return;
      entry.retry = visible.filter(r => !pendingUnderstood.has(part + ':' + r.id)).map(r => r.id);
      saveEntry();
      location.hash = retryUrl(part, id);
    }
    function draw() {
      stop?.();
      filters.replaceChildren(...['all', ...(part === 'doc' ? SEC_KEYS : listenKeys)].map(key =>
        chip(key === 'all' ? 'Tất cả' : labels[key], key === filter, () => { entry.filter = filter = key; saveEntry(); draw(); })));
      visible = rows.filter(r => filter === 'all' || r.section === filter);
      list.replaceChildren(...visible.map(row => {
        const article = h('article', { class: 'card wrong-item', 'data-id': row.id });
        const details = h('details', { class: 'wrong-details', ontoggle() {
          if (details.open && !content.hasChildNodes()) content.append(row.render(), h('button', { class: 'btn', onclick: () => begin(row.id) }, 'Luyện câu này'));
          else if (!details.open) stop?.(content);
        } }, h('summary', null, h('span', { class: 'wrong-preview' }, row.preview),
          h('span', { class: 'wrong-answer' }, row.answer)));
        const content = h('div', { class: 'wrong-content' });
        details.append(content);
        const button = A.understoodButton(part, row.id, article, true);
        button.addEventListener('click', syncRetry);
        article.append(details, button);
        details.addEventListener('click', e => {
          if (e.target.closest('a.no, .listen-review h3 a') && !e.ctrlKey && !e.metaKey && !e.shiftKey) {
            e.preventDefault(); begin(row.id);
          }
        });
        return article;
      }));
      if (!visible.length) list.append(h('p', { class: 'muted' }, 'Chưa có câu sai ở phần này.'));
      syncRetry();
    }
    function syncRetry() {
      retry.disabled = !visible.some(r => !pendingUnderstood.has(part + ':' + r.id));
    }
    host.replaceChildren(filters, actions, list);
    draw();
  }

  function viewLuyenChon() {
    document.title = 'Luyện từng câu · JLPT N2';
    let part = entry.part || 'doc', listening = entry.listening || 'nghe';
    const options = h('div', { class: 'card stack luyen-options' });
    function draw() {
      options.replaceChildren(h('div', { class: 'row', 'aria-label': 'Phần luyện' },
        ['doc', ...SEC_KEYS, 'nghe'].map(key => chip(labels[key], part === key, () => { entry.part = part = key; saveEntry(); draw(); }))),
        part !== 'nghe' ? '' : h('div', { class: 'row', 'aria-label': 'Dạng nghe' },
          ['nghe', ...listenKeys].map(key => chip(key === 'nghe' ? 'Tất cả' : labels[key], listening === key,
            () => { entry.listening = listening = key; saveEntry(); draw(); }))),
        link(randomStart(part === 'nghe' ? listening : part), '▶ Bắt đầu', 'btn primary'));
    }
    draw();
    app.replaceChildren(h('div', { class: 'stack' }, A.back(), h('h1', null, '🎯 Luyện từng câu'), options));
  }

  const randomStart = part => '#/luyen/ngau-nhien/' + part;
  let random;
  const randomSessions = new Map();
  function newRandom(part) {
    const pool = [];
    const add = (type, exams, sections) => {
      for (const exam of exams) {
        if (!exam.id.startsWith('n2-')) continue;
        for (const section of sections) {
          for (let i = 0; i < (exam.counts[section] || 0); i++) pool.push({ type, id: exam.id, section, i });
        }
      }
    };
    const read = part === 'doc' || part === 'tron' ? SEC_KEYS : part === 'ngon-ngu' ? SEC_KEYS.slice(0, 2) : SEC_KEYS.filter(k => k === part);
    const listen = part === 'nghe' || part === 'tron' ? listenKeys : listenKeys.filter(k => k === part);
    add('doc', IDX.exams, read);
    add('nghe', nghe.realExams(), listen);
    return { part, pool, history: [], picks: new Map() };
  }

  async function drawRandom(session, tok, replace = false) {
    while (session.pool.length && tok === A.token) {
      const i = Math.floor(Math.random() * session.pool.length);
      const ref = session.pool[i];
      const ex = await A.load(ref.type, ref.id);
      if (tok !== A.token) return;
      session.pool[i] = session.pool[session.pool.length - 1];
      session.pool.pop();
      const question = ref.type === 'doc' ? ex.sections.find(s => s.key === ref.section)?.mondai.flatMap(m => m.qs)[ref.i]
        : ex.mondai.find(m => 'm' + m.n === ref.section)?.items[ref.i];
      if (!question) continue;
      const url = (ref.type === 'doc' ? '#/luyen/' + ref.id + '/' + question.id : nghe.href(ref.id, ref.section.slice(1), question.no))
        + '?nn=' + session.part;
      if (session.history.includes(url)) continue;
      session.history.push(url);
      if (replace) A.redirect(url);
      else location.hash = url;
      return;
    }
  }

  function randomContext(part, tok) {
    if (!randomPart(part)) return null;
    const key = entry.randomKey || entry.key;
    A.remember('randomKey', key);
    random = randomSessions.get(key) || newRandom(part);
    randomSessions.set(key, random);
    const session = random, url = location.hash;
    if (!session.history.includes(url)) session.history.push(url);
    const pos = session.history.indexOf(url);
    let busy = false;
    const status = h('div', { class: 'small random-status', role: 'status' });
    const nav = h('nav', { class: 'row' });
    const next = h('button', { class: 'btn primary', type: 'button', onclick: goNext }, 'Câu tiếp ›');
    function sync() {
      const picks = [...session.picks.values()];
      status.textContent = 'Ngẫu nhiên · ' + labels[part] + ' · đã làm ' + picks.length + ' · đúng ' + picks.filter(p => p.ok).length;
    }
    function syncNav() {
      const more = pos + 1 < session.history.length || session.pool.length;
      next.disabled = busy || !more;
      if (!more) next.textContent = 'Đã hết câu trong phiên';
    }
    async function goNext() {
      if (busy || tok !== A.token) return;
      if (pos + 1 < session.history.length) { location.hash = session.history[pos + 1]; return; }
      busy = true;
      syncNav();
      try { await drawRandom(session, tok); }
      catch (error) { status.textContent = error.message; }
      finally { busy = false; syncNav(); }
    }
    function previous() { if (pos > 0) location.hash = session.history[pos - 1]; }
    nav.append(pos > 0 && link(session.history[pos - 1], '‹ Câu trước'), next);
    sync();
    syncNav();
    return {
      status, nav, previous, next: goNext, pick: session.picks.get(url)?.so,
      answer(so, ok) {
        session.picks.set(url, { so, ok: session.picks.get(url)?.ok ?? ok });
        sync();
      }
    };
  }

  let entry, replacing = false;
  function saveEntry() {
    try { sessionStorage.setItem('n2de:nav:' + entry.key, JSON.stringify(entry)); } catch (_) {}
  }
  function listLabel(screen, id, section, no) {
    if (!screen) return 'Trang chủ';
    if (screen === 'de' && !no || screen === 'ky' && !section) return 'Kỳ ' + (EXAM[id]?.label || id);
    if (screen === 'dang') return (/^m[1-5]$/.test(id) ? '問題' + id.slice(1) : IDX.kinds.find(k => k.key === id)?.ja || id) + ' (theo dạng)';
    if (screen === 'luyen' && !id) return 'Chọn phần luyện';
    if (screen === 'lam' && !section && id !== 'sai') return 'Bộ đề';
    return { sai: 'Câu đã sai', sao: 'Đã đánh dấu', tim: 'Tìm kiếm', boc: 'Bốc đề', lamlai: 'Xem lại' }[screen];
  }
  function enter(parts) {
    const hash = location.hash || '#/';
    const state = history.state?.n2nav;
    if (state?.hash === hash) {
      entry = state;
      try { entry = JSON.parse(sessionStorage.getItem('n2de:nav:' + state.key)) || state; } catch (_) {}
    } else {
      let source = entry?.label ? { hash: entry.hash, label: entry.label, index: entry.index, key: entry.key } : entry?.source;
      if (source?.hash === hash) source = A.sourceData()?.source;
      entry = { hash, label: listLabel(...parts), source, index: entry ? entry.index + (replacing ? 0 : 1) : 0,
        key: crypto.randomUUID(), randomKey: hash.includes('?nn=') ? entry?.randomKey : null, y: 0 };
      history.replaceState({ n2nav: entry }, '');
    }
    replacing = false;
    if (parts[0] === 'sai' && entry.tab) store.set('sai:tab', entry.tab);
    saveEntry();
    return entry.y;
  }
  window.addEventListener('scroll', () => {
    if (entry?.label && entry.hash === (location.hash || '#/')) { entry.y = scrollY; saveEntry(); }
  }, { passive: true });
  A.sourceData = () => {
    if (!entry?.source) return null;
    try { return JSON.parse(sessionStorage.getItem('n2de:nav:' + entry.source.key)); } catch (_) { return null; }
  };
  A.rememberQueueScore = queue => {
    const source = A.sourceData();
    if (!source) return;
    source.queue = queue;
    try { sessionStorage.setItem('n2de:nav:' + source.key, JSON.stringify(source)); } catch (_) {}
  };
  A.remember = (key, value) => { entry[key] = value; saveEntry(); };
  A.redirect = hash => { replacing = true; location.replace(hash); };
  A.sourceHash = () => entry?.source?.hash || '';
  A.back = (fallback = '#/', label = 'Trang chủ', override) => {
    const source = entry?.source;
    const node = link(source?.hash || fallback, override || '‹ ' + (source?.label || label), 'context-back');
    node.addEventListener('click', e => {
      if (source && source.index < entry.index && !e.ctrlKey && !e.metaKey && !e.shiftKey) {
        e.preventDefault();
        history.go(source.index - entry.index);
      }
    });
    return node;
  };
  function retryUrl(part, id) {
    if (part === 'doc') return '#/luyen/' + id.replace(/-\d+$/, '') + '/' + id + '?sai=1';
    const ref = nghe.parseItemId(id);
    return nghe.href(ref.ex, ref.n, ref.no) + '?sai=1';
  }
  function wrongContext(part, id) {
    const storage = part === 'doc' ? store : ngheStore;
    let ids = A.sourceData()?.retry || (part === 'doc' ? lam.wrongIds() : nghe.wrongIds(nghe.allAns()));
    if (!ids.includes(id)) ids = [id, ...ids];
    const pos = ids.indexOf(id);
    const remaining = () => ids.filter(key => storage.json('ans:' + key)?.w);
    function move(step) {
      const left = remaining();
      if (!left.length) { location.hash = '#/luyen/het-sai'; return; }
      for (let i = 1; i <= ids.length; i++) {
        const key = ids[(pos + step * i + ids.length) % ids.length];
        if (left.includes(key)) {
          const url = retryUrl(part, key);
          if (url === location.hash) route(); else location.hash = url;
          return;
        }
      }
    }
    const nav = h('nav', { class: 'row' },
      h('button', { class: 'btn', onclick: () => move(-1), disabled: ids.length < 2 }, '‹ Câu trước'),
      h('button', { class: 'btn primary', onclick: () => move(1) }, 'Câu tiếp ›'));
    const status = h('div', { class: 'small', role: 'status' });
    function sync() { status.textContent = 'Còn ' + remaining().length + ' câu sai trong danh sách luyện'; }
    sync();
    function answer(so, ok) {
      sync();
      if (ok && !remaining().length) location.hash = '#/luyen/het-sai';
    }
    return { wrong: true, status, nav, answer, previous: () => move(-1), next: () => move(1) };
  }
  A.notFound = () => app.replaceChildren(h('p', null, 'Không tìm thấy trang. ', link('#/', 'Về trang chủ', '')));
  function route() {
    const tok = A.token = (A.token || 0) + 1;
    doc.resetObserver();
    nghe.cleanup();
    lam.cleanup();
    app.className = 'wrap';
    delete document.body.dataset.ready;

    document.title = 'JLPT N2 · 32 đề';
    const hash = location.hash.slice(1) || '/';
    const queryAt = hash.indexOf('?');
    const path = queryAt < 0 ? hash : hash.slice(0, queryAt);
    const params = new URLSearchParams(queryAt < 0 ? '' : hash.slice(queryAt + 1));
    let parts;
    try { parts = path.split('/').filter(Boolean).map(decodeURIComponent); }
    catch (_) { flushUnderstood(); return A.notFound(); }
    const [screen, id, section, no] = parts;
    if (screen !== 'sai') flushUnderstood();
    const restoreY = enter(parts);
    window.scrollTo(0, 0);
    const nn = params.get('nn');
    if (!nn && !(screen === 'luyen' && id === 'ngau-nhien')) random = null;
    function run(fn, cls) {
      if (cls) app.classList.add(cls);
      return Promise.resolve().then(() => { if (tok === A.token) return fn(); }).then(() => { if (tok === A.token && restoreY) window.scrollTo(0, restoreY); }).catch(error => {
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
      if (section && /^m[1-5]$/.test(section)) return run(() => nghe.viewPractice(id, Number(section.slice(1)), no || '1', tok, params.has('sai') ? wrongContext('nghe', id + '-' + section + '-' + no) : randomContext(nn, tok)), 'nghe');
      if (!section) return run(() => nghe.viewExam(id, tok), 'nghe');
    }
    if (screen === 'thi' && id) return run(() => nghe.viewMock(id, tok), 'nghe');
    if (screen === 'dang' && id) {
      if (/^m[1-5]$/.test(id)) return run(() => nghe.viewKind(Number(id.slice(1)), tok), 'nghe');
      return run(() => doc.viewKind(id, tok), 'doc');
    }
    if (screen === 'lamlai' && id) return run(() => lam.viewReplay(id, tok), 'lam');
    if (screen === 'luyen' && id === 'het-sai') return run(() => app.replaceChildren(h('section', { class: 'card stack' },
      A.back('#/sai', 'Câu đã sai', '‹ Về Câu đã sai'), h('h1', null, '🎉 Hết câu sai'), h('p', { class: 'ok', role: 'status' }, '✔ Đúng — đã bỏ khỏi danh sách câu sai'), link('#/', '🏠 Trang chủ'))));
    if (screen === 'luyen' && !id) return run(viewLuyenChon, 'doc');
    if (screen === 'luyen' && id === 'ngau-nhien' && randomPart(section)) return run(async () => {
      random = newRandom(section);
      A.remember('randomKey', entry.key);
      randomSessions.set(entry.key, random);
      app.replaceChildren(h('p', { class: 'muted' }, 'Đang bốc câu…'));
      await drawRandom(random, tok, true);
      if (tok === A.token && !random.history.length) app.replaceChildren(h('p', null, 'Chưa có câu ở phần này.'), link('#/luyen', '‹ Chọn phần'));
    });
    if (screen === 'luyen' && id && section) return run(() => doc.viewPractice(id, section, params.get('sai') === '1', tok, params.has('sai') ? wrongContext('doc', section) : randomContext(nn, tok)), 'doc');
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
  history.scrollRestoration = 'manual';
  window.addEventListener('hashchange', route);
  route();
})(window.N2APP);
