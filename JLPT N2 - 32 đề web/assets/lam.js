/* Bốc đề, chấm và làm bài. Các hàm đầu file dùng được với Node. */
(function () {
  'use strict';
  const SIZES = { doc: 14, nghe: 5 };
  const PARTS = Object.keys(SIZES);
  const DEFAULTS = { from: 2010, to: 2026, preferNew: true, uniqueExam: true, includeNghe: true };
  const emptySet = () => ({ doc: Array(14).fill(null), nghe: Array(5).fill(null) });

  function encodeSet(set) {
    return 'b~' + PARTS.map(part => Array.from({ length: SIZES[part] }, (_, i) => {
      const id = set[part]?.[i];
      if (!id) return 'x';
      const match = /^n2-20(\d\d)-(07|12)$/.exec(id);
      if (!match) throw new Error('Mã kỳ không hợp lệ');
      return match[1] + match[2];
    }).join('.')).join('~');
  }

  function decodeSet(code, exams) {
    const isKnown = (id, part) => {
      if (exams == null) return true;
      const entries = Array.isArray(exams) ? exams : exams[part] || [];
      return entries.some(e => (typeof e === 'string' ? e : e.id) === id);
    };
    const set = emptySet();
    if (/^(n2-20\d\d-(07|12)|du-doan-[a-z0-9-]+)$/.test(code)) {
      PARTS.forEach(part => { if (isKnown(code, part)) set[part].fill(code); });
    } else {
      const pieces = code.split('~');
      if (pieces.length !== 3 || pieces[0] !== 'b') return null;
      for (const [i, part] of PARTS.entries()) {
        const slots = pieces[i + 1].split('.');
        if (slots.length !== SIZES[part]) return null;
        for (const [j, slot] of slots.entries()) {
          if (slot === 'x') continue;
          if (!/^\d\d(07|12)$/.test(slot)) return null;
          const id = 'n2-20' + slot.slice(0, 2) + '-' + slot.slice(2);
          if (!isKnown(id, part)) return null;
          set[part][j] = id;
        }
      }
    }
    return PARTS.some(part => set[part].some(Boolean)) ? set : null;
  }

  function candidates(pool, part, n, opts) {
    return pool.filter(row => row.part === part && row.n === n && /^n2-20\d\d-(07|12)$/.test(row.ex) &&
      !row.empty && row.count !== 0 && row.y >= opts.from && row.y <= opts.to);
  }

  function choose(rows, used, opts, rng, previous) {
    const fresh = rows.filter(row => !row.done);
    if (opts.preferNew && fresh.length) rows = fresh;
    const distinct = rows.filter(row => !used.includes(row.ex));
    if (opts.uniqueExam && distinct.length) rows = distinct;
    const alternatives = rows.filter(row => row.ex !== previous);
    if (alternatives.length) rows = alternatives;
    return rows.length ? rows[Math.floor(rng() * rows.length)].ex : null;
  }

  function drawSet(pool, opts, rng = Math.random) {
    opts = { ...DEFAULTS, ...opts };
    const set = emptySet();
    for (const part of PARTS) {
      if (part === 'nghe' && !opts.includeNghe) continue;
      for (let n = 1; n <= SIZES[part]; n++) {
        set[part][n - 1] = choose(candidates(pool, part, n, opts), set[part], opts, rng);
      }
    }
    return set;
  }

  function rerollOne(set, part, n, pool, opts, rng = Math.random) {
    opts = { ...DEFAULTS, ...opts };
    const next = { doc: set.doc.slice(), nghe: set.nghe.slice() };
    if (!next[part] || n < 1 || n > SIZES[part] || (part === 'nghe' && !opts.includeNghe)) return next;
    const rows = candidates(pool, part, n, opts);
    next[part][n - 1] = choose(rows, next[part].filter((_, i) => i !== n - 1), opts, rng, set[part][n - 1]) || set[part][n - 1];
    return next;
  }

  const scaled = (ok, max) => max ? Math.round(60 * ok / max) : 0;
  function score(groups, picks, items, answer) {
    const result = { ok: 0, max: 0, blank: 0, per: {} };
    for (const m of groups) {
      const counts = result.per[m.n] || (result.per[m.n] = [0, 0]);
      for (const q of m[items]) {
        const selected = picks[q.id];
        counts[1]++;
        result.max++;
        if (selected == null) result.blank++;
        else if (selected === q[answer]) { counts[0]++; result.ok++; }
      }
    }
    return result;
  }

  function scoreDoc(groups, picks) {
    const result = score(groups, picks, 'qs', 'a');
    const bands = [[0, 0], [0, 0], [0, 0]];
    for (const [n, [ok, max]] of Object.entries(result.per)) {
      const band = bands[n <= 6 ? 0 : n <= 9 ? 1 : 2];
      band[0] += ok;
      band[1] += max;
    }
    const [vocab, grammar, reading] = bands;
    result.bands = bands;
    result.sc = {
      lk: scaled(vocab[0] + grammar[0], vocab[1] + grammar[1]),
      dk: scaled(...reading)
    };
    return result;
  }

  function scoreNghe(groups, picks) {
    const result = score(groups, picks, 'items', 'answer');
    result.sc = { ck: scaled(result.ok, result.max) };
    return result;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { encodeSet, decodeSet, drawSet, rerollOne, scoreDoc, scoreNghe, scaled };
    return;
  }

  const A = window.N2APP;
  const { h, app, store, ngheStore, IDX, N, EXAM, CIRC, DEMO } = A;
  const { doc, nghe } = A;
  const exams = { doc: Object.values(EXAM), nghe: N.__index.exams };
  const estimate = 'Điểm ước tính theo tỉ lệ, không phải điểm IRT thật.';
  const names = { doc: '言語知識・読解', nghe: '聴解' };
  const configs = {
    from: 'Năm từ', to: 'Năm đến', preferNew: 'Ưu tiên 問題 chưa làm',
    uniqueExam: 'Hạn chế trùng kỳ', includeNghe: 'Gồm phần nghe'
  };
  const options = () => ({ ...DEFAULTS, ...store.json('boc:opt', {}) });
  const label = id => EXAM[id]?.label || nghe.examInfo(id)?.label || id;
  const title = code => code === 'sai' ? 'Làm lại các câu sai' : code.startsWith('b~') ? 'Đề bốc ngẫu nhiên' :
    code.startsWith('du-doan-') ? label(code) : 'Đề ' + label(code);
  const url = (code, part) => '#/lam/' + code + (part ? '/' + part : '');
  const timerKey = (code, part) => 'lam:' + code + ':' + part;
  const history = code => store.json('kq:' + code, []);
  let stopTimer = null;

  function available(part, ex) {
    if (part === 'nghe') return ex.mondai.filter(m => m.items.length);
    return ex.sections.flatMap(sec => sec.mondai).filter(m => m.qs.length);
  }

  async function loadSources(refs, tok, progress) {
    const seen = new Map();
    for (const { part, id } of refs) seen.set(part + ':' + id, { part, id });
    const out = new Map();
    const bar = progress || nghe.progressBar();
    if (!progress) app.replaceChildren(h("div", { class: "nghe" }, bar));
    for (const [key, { part, id }] of seen) {
      if (tok !== A.token) return null;
      bar.update(out.size, seen.size, id);
      out.set(key, await A.load(part, id));
    }
    return tok === A.token ? out : null;
  }

  async function loadPool(parts, tok, progress) {
    const refs = parts.flatMap(part => exams[part].filter(e => /^n2-/.test(e.id)).map(e => ({ part, id: e.id })));
    const sources = await loadSources(refs, tok, progress);
    if (!sources) return null;
    return refs.flatMap(({ part, id }) => available(part, sources.get(part + ':' + id)).map(m => ({
      part, n: m.n, ex: id, y: Number(id.slice(3, 7)), m,
      count: (m.qs || m.items).length,
      done: (m.qs || m.items).some(q => (part === 'doc' ? store : ngheStore).get('ans:' + q.id) !== null)
    })));
  }

  const randomButton = (part, n) => h('button', { class: 'btn', type: 'button', onclick: async event => {
    const button = event.currentTarget;
    const tok = A.token;
    button.disabled = true;
    button.textContent = 'Đang chọn 問題…';
    try {
      const opts = { ...options(), includeNghe: true };
      const all = await Promise.all(exams[part].filter(e => /^n2-/.test(e.id) &&
        Number(e.id.slice(3, 7)) >= opts.from && Number(e.id.slice(3, 7)) <= opts.to)
        .map(e => A.load(part, e.id)));
      if (tok !== A.token) return;
      const ans = part === 'doc' ? store : ngheStore;
      const pool = all.flatMap(ex => available(part, ex).filter(m => m.n === n).map(m => ({
        part, n, ex: ex.id, y: Number(ex.id.slice(3, 7)),
        done: (m.qs || m.items).some(q => ans.get('ans:' + q.id) !== null)
      })));
      const set = drawSet(pool, opts);
      if (set[part][n - 1]) location.hash = url(encodeSet(set));
      else button.textContent = 'Khoảng năm này không có 問題 phù hợp';
    } catch (err) {
      button.textContent = err.message;
    } finally { button.disabled = false; }
  } }, '🎲 Làm 1 問題 ngẫu nhiên dạng này');

  const refsFor = set => PARTS.flatMap(part => set[part].flatMap((id, i) => id ? [{ part, id, n: i + 1 }] : []));
  function materialize(refs, sources) {
    return refs.flatMap(ref => {
      const ex = sources.get(ref.part + ':' + ref.id);
      const m = available(ref.part, ex).find(x => x.n === ref.n);
      return m ? [{ ...m, part: ref.part, ex, sourceId: ex.id }] : [];
    });
  }
  function table(groups, reroll) {
    if (!groups.length) return null;
    return h('div', { class: 'table-scroll' }, h('table', { class: 'composition' },
      h('thead', null, h('tr', null, ['Phần', '問題', 'Dạng bài', 'Lấy từ kỳ', 'Số câu'].map(t => h('th', { scope: 'col' }, t)),
        reroll ? h('th', { scope: 'col' }, 'Bốc lại') : null)),
      h('tbody', null, groups.map(m => h('tr', { 'data-part': m.part, 'data-n': m.n, 'data-source': m.sourceId },
        h('td', null, names[m.part]), h('td', null, m.n),
        h('td', null, h('span', { class: 'ja' }, m.part === 'doc' ? m.ja : m.kind), ' · ', m.part === 'doc' ? m.kind : m.kind_vi),
        h('td', null, label(m.sourceId)), h('td', null, (m.qs || m.items).length),
        reroll ? h('td', null, h('button', { class: 'btn', type: 'button', 'aria-label': 'Bốc lại ' + names[m.part] + ' 問題 ' + m.n,
          onclick: () => reroll(m.part, m.n) }, '↻')) : null)))));
  }

  function aggregate(results) {
    const reading = results.find(r => r.part === 'doc'), listening = results.find(r => r.part === 'nghe');
    if (!reading || !listening) return null;
    const scores = [reading.sc.lk, reading.sc.dk, listening.sc.ck];
    const sum = scores.reduce((a, b) => a + b, 0);
    return { sum, pass: sum >= 90 && scores.every(s => s >= 19) };
  }
  function totalText(results) {
    const total = aggregate(results);
    return total ? 'Tổng ước tính ' + total.sum + '/180 · ' + (total.pass ? 'Đạt' : 'Chưa đạt') : '';
  }
  function scoreText(r) {
    return (r.part === 'doc' ? '言語知識 ' + r.sc.lk + '/60 · 読解 ' + r.sc.dk + '/60' : '聴解 ' + r.sc.ck + '/60') + ' · ước tính';
  }
  const timeText = t => new Date(t).toLocaleString('vi-VN');
  const duration = seconds => [Math.floor(seconds / 60), seconds % 60].map(n => String(n).padStart(2, '0')).join(':');

  function allResults() {
    return store.keys('kq:').flatMap(code => history(code).map(r => ({ ...r, code })))
      .sort((a, b) => b.t - a.t);
  }
  function reviewLink(r) {
    return r.id && r.picks ? h('a', { class: 'btn', href: '#/lamlai/' + r.id }, 'Xem lại') :
      h('span', { class: 'muted small' }, 'không có dữ liệu chi tiết');
  }
  function recent(limit = 3) {
    return allResults().slice(0, limit).map(r =>
      h('li', null, h('a', { href: url(r.code) }, title(r.code)), ' · ', scoreText(r), ' · ', timeText(r.t), ' ', reviewLink(r),
        totalText(history(r.code)) ? h('div', null, totalText(history(r.code))) : null));
  }

  function record(code, part, result, sec, picks, qids) {
    if (DEMO) return;
    const { ok, max, per, sc } = result;
    const t = Date.now();
    const id = t.toString(36) + '-' + Math.random().toString(36).slice(2);
    const rows = [{ t, id, part, ok, max, per, sc, sec, picks, qids }, ...history(code)];
    store.set('kq:' + code, JSON.stringify(rows));
    const counts = new Map();
    for (const r of allResults().slice(30)) counts.set(r.code, (counts.get(r.code) || 0) + 1);
    for (const [key, n] of counts) {
      const kept = history(key).slice(0, -n);
      if (kept.length) store.set('kq:' + key, JSON.stringify(kept));
      else store.del('kq:' + key);
    }
  }

  function recordListening(code, groups, picks, sec) {
    const result = scoreNghe(groups, picks);
    record(code, 'nghe', result, sec, picks);
    return scoreText({ ...result, part: 'nghe' }) + ' · ' + estimate;
  }

  function viewReplay(id, tok) {
    const r = allResults().find(r => r.id === id && r.picks);
    if (!r) return A.notFound();
    return viewSet(r.code, r.part, tok, r);
  }

  function viewDraw(tok) {
    document.title = "Bốc đề · JLPT N2";
    const opts = options();
    const form = h('form', { class: 'card draw-options' });
    const fields = {};
    for (const [key, text] of Object.entries(configs)) {
      const number = key === 'from' || key === 'to';
      fields[key] = h('input', { type: number ? 'number' : 'checkbox', min: number ? 2010 : null, max: number ? 2026 : null, required: number });
      fields[key][number ? 'value' : 'checked'] = opts[key];
      form.append(h('label', null, number ? [text, fields[key]] : [fields[key], text]));
    }
    function saveOpts() {
      for (const key of Object.keys(fields)) {
        const field = fields[key];
        opts[key] = field.type === 'number' ? field.valueAsNumber : field.checked;
      }
      if (!form.checkValidity() || opts.from > opts.to) return false;
      store.set('boc:opt', JSON.stringify(opts));
      return true;
    }
    const button = h('button', { class: 'btn primary', type: 'submit' }, '🎲 Bốc đề mới');
    const chosen = h('div', { class: 'stack' });
    const historyHost = h('div', { class: 'stack' });
    const status = h('p', { class: 'muted', role: 'status' });
    const progress = h('div', { class: 'nghe' });
    form.append(button);
    form.onchange = () => { saveOpts(); };
    let set, pool, drawOptions;
    function showHistory() {
      const list = store.json('boc:list', []);
      historyHost.replaceChildren(h('h2', null, 'Lịch sử bốc đề'),
        list.length ? h('ol', { class: 'draw-history' }, list.map(e => {
          const results = history(e.code);
          return h('li', null, h('a', { href: url(e.code) }, timeText(e.t)), ' · ',
            totalText(results) || (results[0] ? scoreText(results[0]) : 'Chưa làm'));
        })) : h('p', { class: 'muted' }, 'Chưa có bộ đề đã bốc.'));
    }
    function showSet() {
      const code = encodeSet(set);
      const list = store.json('boc:list', []).filter(r => r.code !== code);
      store.set('boc:list', JSON.stringify([{ code, t: Date.now() }, ...list].slice(0, 30)));
      const groups = refsFor(set).map(ref => {
        const row = pool.find(x => x.part === ref.part && x.n === ref.n && x.ex === ref.id);
        return { ...row.m, part: ref.part, sourceId: ref.id };
      });
      chosen.replaceChildren(table(groups, (part, n) => {
        const next = rerollOne(set, part, n, pool, drawOptions);
        if (encodeSet(next) === code) {
          status.textContent = 'Không có kỳ khác phù hợp cho 問題 ' + n + ' trong các tùy chọn hiện tại.';
          return;
        }
        status.textContent = '';
        set = next;
        showSet();
      }), h('a', { class: 'btn primary', href: url(code) }, 'Bắt đầu làm'));
      showHistory();
    }
    form.onsubmit = async event => {
      event.preventDefault();
      chosen.replaceChildren();
      if (!saveOpts()) { status.textContent = 'Chọn năm bắt đầu nhỏ hơn hoặc bằng năm kết thúc.'; return; }
      status.textContent = '';
      drawOptions = { ...opts };
      button.disabled = true;
      const loading = nghe.progressBar('Đang nạp danh sách kỳ…');
      progress.replaceChildren(loading);
      try {
        pool = await loadPool(drawOptions.includeNghe ? PARTS : ['doc'], tok, loading);
        if (!pool) return;
        set = drawSet(pool, drawOptions);
        if (!set.doc.every(Boolean) || (drawOptions.includeNghe && !set.nghe.every(Boolean))) {
          status.textContent = 'Khoảng năm này không có đủ 問題. Hãy mở rộng khoảng năm.';
          return;
        }
        showSet();
      } catch (error) { status.textContent = error.message; }
      finally { button.disabled = false; progress.replaceChildren(); }
    };
    app.replaceChildren(h('div', { class: 'stack' }, h('a', { href: '#/' }, '← Trang chủ'), h('h1', null, '🎲 Bốc đề'),
      form, progress, status, chosen, h('h2', null, 'Kết quả gần đây'), h('ol', null, recent(30)), historyHost));
    showHistory();
  }

  function wrongIds() {
    return store.keys('ans:').map(id => ({ id, rec: store.json('ans:' + id) })).filter(x => x.rec?.w)
      .sort((a, b) => (b.rec.t || 0) - (a.rec.t || 0)).map(x => x.id);
  }

  async function wrongGroups(ids, tok, loading) {
    const refs = [...new Set(ids.map(id => id.replace(/-\d+$/, '')))].filter(id => EXAM[id]).map(id => ({ part: 'doc', id }));
    const sources = await loadSources(refs, tok, loading);
    if (!sources) return null;
    const selected = new Set(ids);
    return refs.flatMap(ref => {
      const ex = sources.get('doc:' + ref.id);
      return available('doc', ex).flatMap(m => {
        const qs = m.qs.filter(q => selected.has(q.id));
        return qs.length ? [{ ...m, qs, ex, sourceId: ref.id, part: 'doc' }] : [];
      });
    }).sort((a, b) => a.n - b.n);
  }

  async function wrongRows(ids, tok, loading) {
    const groups = await wrongGroups(ids, tok, loading);
    if (!groups) return;
    const rows = groups.flatMap(m => m.qs.map(q => {
      const rec = store.json('ans:' + q.id);
      return {
        id: q.id, section: A.SEC_OF_MONDAI(m.n),
        preview: label(m.sourceId) + ' · Câu ' + q.no + (q.s ? ' · ' + q.s.replace(/<\/?u>/g, '').replace(/\s+/g, ' ') : ''),
        answer: 'Đúng ' + CIRC[q.a],
        render: () => doc.mondaiBody({ ...m, qs: [q] }, m.ex, { card: (question, mo, group) =>
          doc.qCard(question, mo, group, { expanded: true, pick: rec?.lastWrong ?? (rec?.ok ? null : rec?.sel),
            source: q.src || { de: m.sourceId, label: label(m.sourceId), no: q.no } }) })
      };
    }));
    return { rows, start: selected => doc.startWrong(selected.map(r => r.id)) };
  }

  async function viewSet(code, part, tok, replay) {
    document.title = title(code) + " · Làm bài · JLPT N2";
    let groups, skipped;
    if (code === 'sai') {
      groups = await wrongGroups(replay?.qids || wrongIds().slice(0, 30), tok);
      if (!groups) return;
    } else {
      const set = decodeSet(code, code.startsWith("b~") ? null : exams);
      if (!set) return A.notFound();
      const wanted = refsFor(set).filter(ref => !part || ref.part === part);
      const refs = wanted.filter(ref => exams[ref.part].some(e => e.id === ref.id));
      const sources = await loadSources(refs, tok);
      if (!sources) return;
      groups = materialize(refs, sources);
      const missing = wanted.filter(ref => !groups.some(m => m.part === ref.part && m.sourceId === ref.id && m.n === ref.n));
      if (missing.length) skipped = h("p", { class: "card small", role: "status" }, "Thiếu dữ liệu nguồn nên đã bỏ qua " +
        missing.map(ref => names[ref.part] + " 問題 " + ref.n + " (" + ref.id + ")").join(", ") + ".");
    }
    if (!groups.length) {
      app.replaceChildren(...(skipped ? [skipped] : []), h('p', null, code === 'sai' ? 'Chưa có câu đọc làm sai.' : 'Bộ đề này không có câu ở phần đã chọn.'),
        h('a', { href: code === 'sai' ? '#/sai' : url(code) }, '← Quay lại'));
      return;
    }
    if (replay) {
      if (part === 'doc') return showDocResult(code, groups, replay.picks, scoreDoc(groups, replay.picks), true);
      return nghe.showReview({ mondai: groups, id: code, label: title(code) }, replay.picks, scoreText(replay) + ' · ' + estimate, url(code));
    }
    if (code === 'sai' || part === 'doc') return viewTestDoc(code, groups, skipped);
    if (part === 'nghe') {
      app.classList.add('nghe');
      const key = timerKey(code, 'nghe');
      return nghe.renderMock({ mondai: groups, id: code, label: title(code) }, {
        href: url(code),
        notice: skipped,
        picks: store.json(key, { picks: {} }).picks,
        save: picks => store.set(key, JSON.stringify({ picks })),
        onSubmit: () => { if (!DEMO) store.del(key); }
      });
    }

    const root = h('div', { class: 'stack set-overview' }, h('a', { href: '#/boc' }, '← Bốc đề'), h('h1', null, title(code)),
      skipped, table(groups), h('div', { class: 'row' }, PARTS.map(p => {
        const count = groups.filter(m => m.part === p).length;
        if (!count) return null;
        const saved = store.json(timerKey(code, p));
        const fullDoc = p === 'doc' && count === 14;
        const time = saved ? duration(Math.max(0, fullDoc ? 6300 - saved.elapsed : saved.elapsed || 0)) : '';
        const text = p === 'doc' ? 'Phần 1 · 言語知識(文字・語彙・文法)・読解 · 105 phút' : 'Phần 2 · 聴解 · 50 phút';
        return h('a', { class: 'btn primary', href: url(code, p) },
          saved ? (fullDoc ? 'Làm tiếp (còn ' + time + ')' : p === 'doc' ? 'Làm tiếp (' + time + ')' : 'Làm tiếp · 聴解') : text);
      })));
    const results = history(code);
    root.append(h('h2', null, 'Các lần làm trước'));
    const overall = totalText(results);
    if (overall) root.append(h('p', { class: 'total-score' }, overall));
    root.append(results.length ? h('ol', null, results.map(r => h('li', null, timeText(r.t), ' · ', r.ok + '/' + r.max, ' · ', scoreText(r), ' ', reviewLink(r)))) :
        h('p', { class: 'muted' }, 'Chưa có kết quả.'), h('p', { class: 'muted small' }, estimate));
    app.replaceChildren(root);
  }

  function questionSections(groups, viewBody) {
    const sections = new Map();
    for (const m of groups) {
      if (!sections.has(m.n)) sections.set(m.n, []);
      sections.get(m.n).push(m);
    }
    return [...sections.values()].map(sources => h("section", { class: "mondai" },
      doc.mondaiHead({ ...sources[0], qs: sources.flatMap(m => m.qs) }), sources.map(viewBody)));
  }

  function viewTestDoc(code, groups, skipped) {
    const key = timerKey(code, 'doc');
    const saved = store.json(key, { picks: {}, start: Date.now(), elapsed: 0 });
    const picks = saved.picks;
    const started = Date.now();
    const questions = groups.flatMap(m => m.qs);
    const full = code !== 'sai' && new Set(groups.map(m => m.n)).size === 14;
    const elapsed = () => (saved.elapsed || 0) + Math.floor((Date.now() - started) / 1000);
    const persist = () => store.set(key, JSON.stringify({ picks, start: saved.start, elapsed: elapsed() }));
    const back = h('a', { href: code === 'sai' ? '#/sai' : url(code) }, '← ' + (code === 'sai' ? 'Câu đã sai' : 'Bộ đề'));
    const root = h('div', { class: 'doc stack test-doc' }, back, h('h1', null, title(code) + ' · ' + names.doc));
    const clock = h('strong', { class: 'test-clock', 'aria-label': 'Đồng hồ' });
    const expired = h('span', { class: 'bad', role: 'status' });
    const pickedCount = h('span', { class: 'small' });
    const sheet = h('div', { id: 'test-sheet', class: 'test-sheet' });
    sheet.hidden = true;
    const sheetBtn = h('button', { class: 'btn', type: 'button', 'aria-controls': sheet.id, 'aria-expanded': 'false',
      onclick: () => { sheet.hidden = !sheet.hidden; sheetBtn.setAttribute('aria-expanded', String(!sheet.hidden)); } }, 'Phiếu');
    const submitBtn = h('button', { class: 'btn primary', type: 'button', onclick: () => submit(false) }, 'Nộp bài');
    const toolbar = h('div', { class: 'test-toolbar' }, h('div', { class: 'row' }, clock, expired, pickedCount, sheetBtn, submitBtn), sheet);
    const sheetItems = new Map();
    for (const [i, q] of questions.entries()) {
      const btn = h('button', { class: 'chip', type: 'button', onclick: () => {
        sheet.hidden = true;
        sheetBtn.setAttribute('aria-expanded', 'false');
        document.getElementById('test-' + q.id).scrollIntoView({ block: 'start' });
      } }, i + 1);
      sheetItems.set(q.id, btn);
      sheet.append(btn);
    }
    let number = 0;
    function chooseCard(q) {
      return doc.choiceCard(q, ++number, picks[q.id], (so, target) => {
        picks[q.id] = so;
        for (const [i, option] of [...target.parentNode.children].entries()) option.setAttribute('aria-pressed', String(i + 1 === so));
        refresh();
        persist();
      });
    }
    function refresh() {
      pickedCount.textContent = 'Đã chọn ' + questions.filter(q => picks[q.id] != null).length + '/' + questions.length;
      for (const [id, btn] of sheetItems) btn.classList.toggle('on', picks[id] != null);
    }
    function updateClock() {
      const left = full ? 6300 - elapsed() : elapsed();
      clock.textContent = duration(Math.max(0, left));
      if (full && left <= 0 && !expired.textContent) {
        expired.textContent = 'Hết giờ';
        clock.classList.add('bad');
      }
    }
    if (skipped) root.append(skipped);
    root.append(toolbar, ...questionSections(groups, m => doc.mondaiBody(m, m.ex, { testing: true, card: chooseCard })));
    app.replaceChildren(root);
    refresh();
    updateClock();
    persist();
    const timer = setInterval(() => { updateClock(); persist(); }, 1000);
    window.addEventListener('pagehide', persist);
    stopTimer = () => { clearInterval(timer); window.removeEventListener('pagehide', persist); persist(); stopTimer = null; };

    function submit(demo) {
      const result = scoreDoc(groups, picks);
      if (result.blank && !demo && !confirm('Còn ' + result.blank + ' câu chưa chọn. Vẫn nộp?')) return;
      stopTimer?.();
      if (!DEMO) {
        record(code, 'doc', result, elapsed(), picks, code === 'sai' ? questions.map(q => q.id) : undefined);
        for (const q of questions) {
          const p = picks[q.id];
          if (p == null) continue;
          const k = 'ans:' + q.id;
          store.set(k, JSON.stringify(nghe.applyAnswer(store.json(k), p, p === q.a, Date.now())));
        }
      }
      store.del(key);
      showDocResult(code, groups, picks, result);
    }
    const lastPick = Object.keys(picks).pop();
    if (lastPick) requestAnimationFrame(() => document.getElementById('test-' + lastPick)?.scrollIntoView({ block: 'start' }));
    if (DEMO === 'nop') {
      questions.forEach((q, i) => { if (i % 9) picks[q.id] = i % 4 ? q.a : q.a % q.o.length + 1; });
      submit(true);
    }
  }

  function showDocResult(code, groups, picks, result, reopened = false) {
    const reviews = h('div', { class: 'review-list' });
    function review(wrongOnly) {
      const selected = groups.map(m => ({ ...m, qs: m.qs.filter(q => !wrongOnly || picks[q.id] !== q.a) })).filter(m => m.qs.length);
      const nodes = questionSections(selected, m => doc.mondaiBody(m, m.ex, { card: (q, mo, group) => doc.qCard(q, mo, group, {
        pick: picks[q.id], source: q.src || { de: m.sourceId, label: label(m.sourceId), no: q.no }
      }) }));
      reviews.replaceChildren(...(nodes.length ? nodes : [h('p', null, 'Không có câu sai hoặc bỏ trống.')]));
    }
    const summary = h('div', { class: 'card stack' }, h('h2', null, 'Kết quả · ' + result.ok + '/' + result.max + ' câu đúng'),
      h('p', null, scoreText({ part: 'doc', sc: result.sc })), h('p', { class: 'muted small' }, estimate),
      h('div', { class: 'row' }, result.bands.map(([ok, max], i) => h('span', { class: 'chip' }, ['文字・語彙', '文法', '読解'][i] + ' ' + ok + '/' + max))),
      h('div', { class: 'score-grid' }, Object.entries(result.per).map(([n, [ok, max]]) => h('div', null,
        '問題 ' + n + ' · ' + ok + '/' + max, h('div', { class: 'bar' }, h('i', { style: 'width:' + (100 * ok / max) + '%' }))))),
      h('div', { class: 'row' },
        h('button', { class: 'btn primary', type: 'button', onclick: () => review(false) }, 'Xem lại tất cả'),
        h('button', { class: 'btn', type: 'button', onclick: () => review(true) }, 'Chỉ câu sai')));
    app.replaceChildren(h('div', { class: 'doc stack test-doc wide' }, h('a', { href: code === 'sai' ? '#/sai' : url(code) }, '← Quay lại'),
      h('h1', null, title(code)), summary, reviews));
    window.scrollTo(0, 0);
    if (reopened || DEMO === 'nop') review(!reopened);
  }

  A.lam = { viewDraw, viewSet, viewReplay, wrongRows, recordListening, randomButton, recent, wrongIds, cleanup: () => stopTimer?.() };
})();
