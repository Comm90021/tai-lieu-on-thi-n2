'use strict';
(function (A) {
  const { app, IDX, EXAM, PRINT, SEC_KEYS, SEC_OF_MONDAI, CIRC, store, esc, h, examTabs } = A;
  const GON = PRINT && new URLSearchParams(location.search).get("gon") === "1";
  const SEC_BY_SK = { 1: "moji", 2: "bunpou", 3: "dokkai" };
  const KIND = Object.fromEntries(IDX.kinds.map(k => [k.key, k]));
  const loadExam = id => A.load('doc', id);
  const withU = s => s.replace(/&lt;(\/?)u&gt;/g, "<$1u>");
  const raf = requestAnimationFrame;
  const tick = () => new Promise(resolve => setTimeout(resolve, 0));

  function fmtStem(s) {
    const parts = String(s).split('\n').map(l => {
      if (/^\s*[_＿]{3,}\s*$/.test(l)) return null;
      return withU(esc(l)).replace(//g, '<span class="blank"></span>').replace(//g, '<span class="blank star">★</span>');
    });
    let out = '';
    parts.forEach((p, i) => {
      if (p === null) out += '<hr class="sep">';
      else out += (i > 0 && parts[i - 1] !== null ? '<br>' : '') + p;
    });
    return out;
  }

  /* ---------- trạng thái chung: dịch, sao, đã đọc ---------- */
  function applyViPref() { document.body.classList.toggle('hide-vi', store.get('vi') === '0'); }
  const isStar = qid => store.get('star:' + qid) === '1';
  let observer = null;
  function resetObserver() {
    if (observer) observer.disconnect();
    observer = null;
    if (PRINT || !('IntersectionObserver' in window)) return;
    observer = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        const card = en.target, qid = card.dataset.qid;
        observer.unobserve(card);
        if (store.get('read:' + qid) !== '1') { store.set('read:' + qid, '1'); }
        card.classList.add('read');
        updateReadCount();
      });
    }, { threshold: 0.35 });
  }
  function updateReadCount() {
    const out = document.getElementById('readCount');
    if (!out) return;
    const cards = app.querySelectorAll('.q');
    let n = 0; cards.forEach(c => { if (c.classList.contains('read')) n++; });
    out.textContent = 'Đã đọc ' + n + '/' + cards.length;
  }

  /* ---------- thẻ câu hỏi ---------- */
  function foldBlock(title, content, cls) {
    const d = h('details', { class: 'fold ' + (cls || '') }, h('summary', null, title));
    if (typeof content === 'string') d.insertAdjacentHTML('beforeend', content); else d.append(content);
    if (PRINT) d.open = true;
    return d;
  }
  function optText(o) { return o.t ? withU(esc(o.t)) : '<span class="muted">（hình / không có chữ）</span>'; }

  function qCard(q, mo, group, review) {
    const qid = q.id;
    const stemHtml = q.s ? fmtStem(q.s) : '<span class="muted">（' + esc(q.no) + '）</span>';
    const longStem = (q.s || '').length > 110 || (q.s || '').indexOf('\n') >= 0 && (q.s || '').length > 60;
    const card = h('article', { class: 'q' + (store.get('read:' + qid) === '1' ? ' read' : ''), id: 'q-' + (review ? qid : q.no), 'data-qid': qid, 'data-no': q.no });
    const starBtn = h('button', { class: 'starbtn no-print' + (isStar(qid) ? ' on' : ''), type: 'button', title: 'Đánh dấu câu này', 'aria-label': 'Đánh dấu',
      onclick: e => { const b = e.currentTarget; const on = !isStar(qid); if (on) store.set('star:' + qid, '1'); else store.del('star:' + qid); b.classList.toggle('on', on); b.textContent = on ? '★' : '☆'; } }, isStar(qid) ? '★' : '☆');
    card.append(h('header', { class: 'qh' },
      PRINT || review ? h('span', { class: 'no' }, q.no) :
        h('a', { class: 'no', href: practiceUrl(q.id), title: 'Luyện câu ' + q.no }, q.no),
      h('div', { class: 'stem ja' + (longStem ? ' long' : ''), html: stemHtml, 'data-hl': 's:' + qid }),
      starBtn));
    const src = review?.source || q.src;
    if (src) card.append(h('div', { class: 'srcline' }, h('a', { class: 'chip src', href: '#/de/' + src.de + '/' + SEC_OF_MONDAI(mo.n) + '/' + src.no, title: 'Xem câu gốc trong đề thật' },
      'Nguồn: đề ' + src.label + ' · câu ' + src.no)));
    if (q.vi) card.append(h('div', { class: 'vi qvi tvi' }, q.vi));

    // câu ★: thứ tự đúng
    if (q.tt) {
      const slot = q.tt.indexOf(q.a);
      const seq = h('div', { class: 'seq' }, h('span', { class: 'seqlab' }, 'Thứ tự đúng'));
      q.tt.forEach((so, i) => {
        const o = q.o[so - 1];
        seq.append(h('span', { class: 'seqitem' + (i === slot ? ' star' : '') },
          h('i', null, CIRC[so]), ' ', o.t, i === slot ? h('b', null, ' ★') : null));
        if (i < q.tt.length - 1) seq.append(h('span', { class: 'arrow' }, '›'));
      });
      card.append(seq);
    }
    if (q.note) card.append(h('div', { class: 'notice' }, '⚠ ', q.note));

    const longOpt = q.o.some(o => (o.t || '').length > 22);
    const ol = h('ol', { class: 'opts' + (longOpt ? ' one' : '') });
    q.o.forEach((o, i) => {
      const so = i + 1, ok = so === q.a;
      const chosen = review && review.pick === so;
      ol.append(h('li', { class: 'opt' + (ok ? ' ok' : '') + (chosen ? ' chosen' + (ok ? ' right' : ' wrong') : '') },
        h('span', { class: 'so' }, CIRC[so]),
        h('div', { class: 'ob' },
          h('div', { class: 'ja ot', html: optText(o) }),
          o.m ? h('div', { class: 'mean' }, o.m) : null,
          chosen ? h('span', { class: 'small pick-label' }, 'Bạn chọn') : null),
        ok ? h('span', { class: 'tick', 'aria-label': 'Đáp án đúng' }, '✓') : null));
    });
    card.append(ol);

    // phần gấp
    const why = h('div', { class: 'why' });
    if (q.ly_do) why.append(h('p', { class: 'ly muted small' }, h('b', null, 'Lý do chọn: '), q.ly_do));
    if (q.cd && !GON) why.append(h('p', { class: 'cd' }, h('b', null, 'Câu hoàn chỉnh: '), h('span', { class: 'ja', html: withU(esc(q.cd)) })));
    const good = q.o[q.a - 1];
    if (good) why.append(h('p', { class: 'w wok' }, h('b', null, CIRC[q.a] + ' Đúng. '), good.r));
    q.o.forEach((o, i) => { if (!GON && i + 1 !== q.a && o.r) why.append(h('p', { class: 'w wbad' }, h('b', null, CIRC[i + 1] + ' Sai. '), o.r)); });
    card.append(foldBlock('Vì sao', why));
    if (q.gn) card.append(foldBlock('Ghi nhớ', h('p', null, q.gn)));
    if (q.ex && !GON) card.append(foldBlock('Lời giải của web', h('p', null, q.ex)));
    if (q.nv) card.append(h('div', { class: 'notice' }, '⚠ Nghi vấn: ', q.nv));
    if (q.can && group && group.passageEl) {
      card.append(h('button', { class: 'btn ghost cuebtn no-print', type: 'button', onclick: () => group.passageEl.markCue(q.can) }, '🔎 Xem câu then chốt trong bài'));
    }
    if (review?.expanded) card.querySelectorAll('details').forEach(d => { d.open = true; });
    if (observer) observer.observe(card);
    return card;
  }

  /* ---------- bài đọc ---------- */
  function cueFragments(can) {
    const out = [];
    String(can).split('/').forEach(seg => {
      seg = seg.replace(/^\s*[AB]\s*[:：]\s*/, '');
      seg.split(/」\s*[、,]?\s*「/).forEach(f => {
        f = f.replace(/[「」]/g, '').trim();
        if (f.length >= 5) { out.push(f); f.split('。').forEach(g => { g = g.trim(); if (g.length >= 8 && g !== f) out.push(g); }); }
      });
    });
    return out;
  }
  // chuẩn hóa để so khớp: bỏ khoảng trắng, NFKC; ix = chỉ số ký tự gốc
  function normMap(str) {
    let s = ''; const ix = [];
    for (let i = 0; i < str.length; i++) {
      const c = str[i];
      if (/\s/.test(c)) continue;
      const n = c.normalize('NFKC');
      for (let k = 0; k < n.length; k++) { s += n[k]; ix.push(i); }
    }
    return { s, ix };
  }
  function passageEl(pas, id, testing = false) {
    const paras = pas.p;
    const body = h('div', { class: 'pbody ja', 'data-hl': 'p:' + id });
    const root = h('details', { class: 'passage card', open: true }, h('summary', null, 'Bài đọc'), body);
    function paint(frags) {
      body.innerHTML = '';
      let found = 0, firstMark = null;
      paras.forEach(t => {
        let html = null;
        if (frags && !found) {
          const raw = t.replace(/<\/?u>/g, '');
          const nm = normMap(raw);
          for (const f of frags) {
            const nf = normMap(f).s;
            if (!nf) continue;
            const i = nm.s.indexOf(nf);
            if (i >= 0) {
              const a = nm.ix[i], b = nm.ix[i + nf.length - 1] + 1;
              html = esc(raw.slice(0, a)) + '<mark class="cue">' + esc(raw.slice(a, b)) + '</mark>' + esc(raw.slice(b));
              found++; break;
            }
          }
        }
        body.append(h('p', { html: html != null ? html : withU(esc(t)) }));
      });
      firstMark = body.querySelector('mark.cue');
      if (window.N2HL) N2HL.apply(body);
      return firstMark;
    }
    paint(null);
    root.markCue = can => {
      root.open = true;
      const m = paint(cueFragments(can));
      if (m) m.scrollIntoView({ block: 'center', behavior: 'smooth' });
      else { body.insertAdjacentElement('afterbegin', h('p', { class: 'muted small cuemiss no-hl' }, 'Không khớp được câu then chốt trong bài: ' + can)); }
    };
    if (!testing && pas.vi && pas.vi.length) {
      const vi = h('div', { class: 'tvi pvi' }, pas.vi.map(x => h('p', { class: 'vi' }, x)));
      root.append(foldBlock('Bản dịch bài đọc', vi, 'tvi'));
    }
    if (!testing && pas.v && pas.v.length) {
      const ul = h('ul', { class: 'vocab' }, pas.v.map(w => h('li', null, h('span', { class: 'ja' }, w[0]), w[1] ? ' (' + w[1] + ')' : '', ' — ', w[2])));
      root.append(foldBlock('Từ vựng', ul));
    }
    return root;
  }

  /* ---------- thân một mondai ---------- */
  function mondaiBody(mo, ex, { testing = false, card = qCard } = {}) {
    const wrap = h('div', { class: 'mbody' });
    const groups = [];
    mo.qs.forEach(q => {
      const last = groups[groups.length - 1];
      if (q.p && last && last.p === q.p) last.qs.push(q); else groups.push({ p: q.p || null, qs: [q] });
    });
    groups.forEach(g => {
      if (g.p && ex.passages[g.p]) {
        const grp = { passageEl: passageEl(ex.passages[g.p], (ex.id || '') + ':' + g.p, testing) };
        const right = h('div', { class: 'rqs' }, g.qs.map(q => card(q, mo, grp)));
        wrap.append(h('div', { class: 'rgroup' }, h('div', { class: 'pcol' }, grp.passageEl), right));
      } else {
        g.qs.forEach(q => wrap.append(card(q, mo, null)));
      }
    });
    return wrap;
  }
  function mondaiHead(mo) {
    const t = h('div', { class: 'mt' },
      h('span', { class: 'mn' }, '問題 ' + mo.n),
      h('span', { class: 'mja ja' }, mo.ja),
      h('span', { class: 'mvi' }, mo.kind),
      h('span', { class: 'mc muted small' }, mo.qs.length + ' câu'));
    const head = h('div', { class: 'mh' }, t);
    if (mo.instr) head.append(h('div', { class: 'instr ja', html: withU(esc(mo.instr)) }));
    return head;
  }

  /* ---------- thanh công cụ ---------- */
  function toolbar(extra) {
    const t = h('div', { class: 'toolbar no-print' });
    if (extra) t.append(extra);
    t.append(
      h('span', { class: 'sp' }),
      h('span', { id: 'readCount', class: 'muted small' }),
      h('button', { class: 'btn', type: 'button', onclick: () => app.querySelectorAll('details.fold').forEach(d => (d.open = true)) }, 'Mở hết'),
      h('button', { class: 'btn', type: 'button', onclick: () => app.querySelectorAll('details.fold').forEach(d => (d.open = false)) }, 'Gấp hết'),
      h('button', { class: 'btn', type: 'button', id: 'viBtn', onclick: () => { store.set('vi', store.get('vi') === '0' ? '1' : '0'); applyViPref(); } }, 'Ẩn/hiện dịch'));
    return t;
  }

  /* ---------- trang chủ ---------- */
  function countReadByExam() {
    const m = {}; let all = 0;
    const real = {}; IDX.exams.forEach(e => (real[e.id] = 1));
    store.keys('read:').forEach(k => { const id = k.replace(/-\d+$/, ''); m[id] = (m[id] || 0) + 1; if (real[id]) all++; });
    return { m, all };
  }
  /* ---------- trang một đề ---------- */
  async function viewExam(id, sec, no, tok) {
    const meta = EXAM[id];
    if (!meta) return notFound();
    app.replaceChildren(h('p', { class: 'muted loading' }, 'Đang tải đề ' + meta.label + '…'));
    let ex;
    try { ex = await loadExam(id); } catch (e) { if (tok === A.token) fail(e); return; }
    if (tok !== A.token) return;
    if (!sec || SEC_KEYS.indexOf(sec) < 0) sec = 'moji';
    if (no) { const q = findQ(ex, no); if (q) sec = q.sec; }
    document.title = (meta.du_doan ? '' : 'Đề ') + meta.label + ' · JLPT N2';
    if (!PRINT) store.set('last', id + '/' + sec);
    resetObserver();
    const secs = ex.sections;
    const show = PRINT ? secs : secs.filter(s => s.key === sec);
    const root = h('div', { class: 'examview' + (sec === 'dokkai' || PRINT ? ' wide' : '') });

    // tab phần
    const tabs = examTabs(id, sec);
    const head = h('div', { class: 'ehead' }, h('h1', null, (meta.du_doan ? '' : 'Đề ') + meta.label), h('a', { class: 'muted small no-print', href: '#/' }, '← Tất cả đề'));
    root.append(head);
    if (!PRINT) root.append(tabs);
    const first = show.flatMap(s => s.mondai).find(m => m.qs.length)?.qs[0];
    if (!PRINT) root.append(toolbar(first && h('a', { class: 'btn primary', href: practiceUrl(first.id) }, 'Luyện từng câu')));

    const layout = h('div', { class: 'elayout' });
    const side = h('aside', { class: 'sidebar mside no-print' }, h('div', { class: 'sidetitle muted small' }, 'Nhảy nhanh'));
    const main = h('div', { class: 'emain' });
    show.forEach(s => {
      const secEl = h('section', { class: 'esec', id: 'sec-' + s.key });
      if (PRINT) secEl.append(h('h2', { class: 'sech' }, IDX.sec[s.key].ja + ' · ' + s.vi));
      s.mondai.filter(mo => mo.qs.length).forEach((mo, i) => {
        const anchor = 'mo-' + s.key + '-' + i;
        const m = h('section', { class: 'mondai', id: anchor }, mondaiHead(mo, ex), mondaiBody(mo, ex));
        secEl.append(m);
        if (!PRINT || s.key === show[0].key) side.append(h('a', { class: 'sidelink', href: 'javascript:void(0)', onclick: e => { e.preventDefault(); document.getElementById(anchor).scrollIntoView({ behavior: 'smooth', block: 'start' }); } },
          h('span', { class: 'sn' }, mo.n), h('span', { class: 'sb' }, h('span', { class: 'ja sj' }, mo.ja), h('span', { class: 'sv' }, mo.kind)), h('span', { class: 'sc' }, mo.qs.length)));
      });
      main.append(secEl);
    });
    layout.append(side, main);
    root.append(layout);
    app.replaceChildren(root);
    applyViPref();
    updateReadCount();
    if (PRINT) { document.body.dataset.ready = '1'; return; }
    if (no) gotoQ(no); else window.scrollTo(0, 0);
  }
  const examOf = qid => qid.replace(/-\d+$/, '');
  const practiceUrl = (qid, wrong = false) => '#/luyen/' + examOf(qid) + '/' + qid + (wrong ? '?sai=1' : '');
  let wrongQueue = [];
  function startWrong(ids) {
    wrongQueue = ids.slice();
    location.hash = practiceUrl(ids[0], true);
  }

  function choiceCard(q, number, pick, choose) {
    return h('article', { class: 'q', id: 'test-' + q.id, 'data-qid': q.id },
      h('header', { class: 'qh' }, h('span', { class: 'no' }, number),
        h('div', { class: 'stem ja', html: fmtStem(q.s || '（' + q.no + '）'), 'data-hl': 's:' + q.id })),
      h('div', { class: 'opts' + (q.o.some(o => (o.t || '').length > 22) ? ' one' : '') }, q.o.map((o, i) =>
        h('div', { class: 'opt test-option', role: 'button', tabindex: '0', 'aria-pressed': String(pick === i + 1),
          onclick: event => choose(i + 1, event.currentTarget) },
          h('span', { class: 'so' }, CIRC[i + 1]), h('span', { class: 'ja ot', html: optText(o) })))));
  }

  async function viewPractice(id, qid, wrong, tok, random) {
    if (!EXAM[id]) return notFound();
    const ex = await loadExam(id);
    if (tok !== A.token) return;
    if (SEC_KEYS.includes(qid)) {
      const sec = ex.sections.find(s => s.key === qid), q0 = sec && sec.mondai.flatMap(mo => mo.qs)[0];
      return q0 ? location.replace(practiceUrl(q0.id)) : notFound();
    }
    const groups = ex.sections.flatMap(s => s.mondai);
    const m = groups.find(m => m.qs.some(q => q.id === qid));
    if (!m) return notFound();
    const q = m.qs.find(q => q.id === qid);
    if (wrong && !wrongQueue.includes(qid)) wrongQueue = [...new Set([qid, ...A.lam.wrongIds()])];
    const ids = wrong ? wrongQueue : groups.flatMap(m => m.qs.map(q => q.id));
    const pos = ids.indexOf(qid);
    const one = { ...m, qs: [q] };
    document.title = 'Luyện câu ' + q.no + ' · ' + EXAM[id].label;
    const body = h('div');
    function draw(pick) {
      const answered = pick != null;
      body.replaceChildren(mondaiBody(one, ex, { testing: !answered, card: (q, mo, group) => answered
        ? qCard(q, mo, group, { pick, expanded: true })
        : choiceCard(q, q.no, null, so => {
          const key = 'ans:' + q.id;
          store.set(key, JSON.stringify(A.nghe.applyAnswer(store.json(key), so, so === q.a, Date.now())));
          random?.answer(so, so === q.a);
          draw(so);
        }) }));
      if (answered) {
        body.prepend(h('p', { role: 'status', class: pick === q.a ? 'ok' : 'bad' },
          (pick === q.a ? 'Đúng' : 'Sai') + ' · Đáp án đúng ' + CIRC[q.a]));
        body.append(h('div', { class: 'row' },
          A.understoodButton('doc', q.id, body.querySelector('.q')),
          h('button', { class: 'btn', onclick: () => draw(null) }, 'Làm lại câu này')));
      }
    }
    draw(random?.pick);
    app.replaceChildren(h('div', { class: 'practice stack' },
      random?.status,
      h('a', { href: random ? '#/luyen' : wrong ? '#/sai' : '#/de/' + id + '/' + SEC_OF_MONDAI(m.n) + '/' + q.no },
        random ? '‹ Chọn phần' : wrong ? '‹ Mục đã sai' : '‹ Xem đề'),
      h('h1', null, 'Luyện từng câu · ' + EXAM[id].label), mondaiHead(one), body,
      random?.nav || h('nav', { class: 'row' }, pos > 0 && h('a', { class: 'btn', href: practiceUrl(ids[pos - 1], wrong) }, '‹ Câu trước'),
        pos + 1 < ids.length && h('a', { class: 'btn primary', href: practiceUrl(ids[pos + 1], wrong) }, 'Câu tiếp ›'))));
  }

  function findQ(ex, no) {
    for (const s of ex.sections) for (const mo of s.mondai) for (const q of mo.qs) if (String(q.no) === String(no)) return { q, sec: s.key };
    return null;
  }
  function gotoQ(no) {
    const el = document.getElementById('q-' + no);
    if (!el) return;
    raf(() => { el.scrollIntoView({ block: 'center' }); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 2200); });
  }

  /* ---------- trang theo dạng ---------- */
  async function viewKind(key, tok) {
    const k = KIND[key];
    if (!k) return notFound();
    document.title = k.ja + ' · JLPT N2';
    resetObserver();
    const root = h('div', { class: 'kindview' + (k.sec === 'dokkai' ? ' wide' : '') });
    const chips = h('div', { class: 'kchips' }, IDX.kinds.map(x => h('a', { class: 'chip' + (x.key === key ? ' on' : ''), href: '#/dang/' + x.key }, x.ja)));
    root.append(h('div', { class: 'ehead' }, h('h1', null, h('span', { class: 'ja' }, k.ja), ' ', h('span', { class: 'kvi' }, k.vi)), h('a', { class: 'muted small', href: '#/' }, '← Trang chủ')),
      chips, A.lam.randomButton('doc', k.n), toolbar(), h('p', { class: 'muted small' }, k.count + ' câu qua 32 đề, nhóm theo đề (mới nhất trước).'));
    const list = h('div', { class: 'klist' });
    const status = h('p', { class: 'muted loading' }, 'Đang tải các đề…');
    root.append(list, status);
    app.replaceChildren(root);
    applyViPref();
    let done = 0;
    for (const e of IDX.exams) {
      let ex;
      try { ex = await loadExam(e.id); } catch (er) { status.textContent = er.message; return; }
      if (tok !== A.token) return;
      const mos = [];
      ex.sections.forEach(s => s.mondai.forEach(mo => { if (mo.n === k.n && mo.qs.length) mos.push({ mo, sec: s.key }); }));
      const blk = h('section', { class: 'kexam' }, h('h2', { class: 'kh' }, h('a', { href: '#/de/' + e.id + '/' + k.sec }, 'Đề ' + e.label), h('span', { class: 'muted small' }, ' · ' + mos.reduce((a, x) => a + x.mo.qs.length, 0) + ' câu')));
      mos.forEach(x => blk.append(mondaiBody(x.mo, ex)));
      list.append(blk);
      updateReadCount();
      done++;
      status.textContent = 'Đã tải ' + done + '/' + IDX.exams.length + ' đề…';
      if (done % 3 === 0) await tick();
    }
    status.remove();
    updateReadCount();
  }

  /* ---------- tìm kiếm ---------- */
  let FOLD = null;
  function foldChar(c) {
    const f = c.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/đ/g, 'd');
    return f.length === 1 ? f : c.toLowerCase().length === 1 ? c.toLowerCase() : c;
  }
  const foldStr = s => { let o = ''; for (const c of s) o += foldChar(c); return o; };
  function buildFold() {
    if (FOLD) return;
    FOLD = IDX.search.map(r => [foldStr(r[4]), foldStr(r[5])]);
  }
  function snippet(text, ftext, fq) {
    const i = ftext.indexOf(fq);
    if (i < 0) return null;
    const a = Math.max(0, i - 28), b = Math.min(text.length, i + fq.length + 48);
    return (a > 0 ? '…' : '') + esc(text.slice(a, i)) + '<mark>' + esc(text.slice(i, i + fq.length)) + '</mark>' + esc(text.slice(i + fq.length, b)) + (b < text.length ? '…' : '');
  }
  function resultItem(r, html) {
    const e = EXAM[r[0]], k = IDX.kinds.find(x => x.n === r[2]);
    return h('a', { class: 'hit card', href: '#/de/' + r[0] + '/' + SEC_BY_SK[r[3]] + '/' + r[1] },
      h('div', { class: 'hm muted small' }, (e ? e.label : r[0]) + ' · câu ' + r[1] + ' · ' + (k ? k.ja : '')),
      h('div', { class: 'hs ja', html: html }));
  }
  function viewSearch(q) {
    document.title = 'Tìm: ' + q + ' · JLPT N2';
    const inp = document.getElementById('searchInput'); if (inp && document.activeElement !== inp) inp.value = q;
    const root = h('div', { class: 'stack' }, h('div', { class: 'ehead' }, h('h1', null, 'Tìm kiếm'), h('a', { class: 'muted small', href: '#/' }, '← Trang chủ')));
    const fq = foldStr(q.trim());
    if (!fq) { root.append(h('p', { class: 'muted' }, 'Nhập từ khóa (tiếng Nhật hoặc tiếng Việt, có dấu hoặc không).')); app.replaceChildren(root); return; }
    buildFold();
    const hits = [];
    for (let i = 0; i < IDX.search.length; i++) {
      const r = IDX.search[i];
      let sn = null;
      if (FOLD[i][0].indexOf(fq) >= 0) sn = snippet(r[4], FOLD[i][0], fq);
      else if (FOLD[i][1].indexOf(fq) >= 0) sn = '<span class="vi">' + snippet(r[5], FOLD[i][1], fq) + '</span>';
      if (sn) hits.push([r, sn]);
    }
    root.append(h('p', { class: 'muted' }, hits.length + ' kết quả cho “' + q + '”' + (hits.length > 150 ? ' (hiện 150 đầu)' : '')));
    const list = h('div', { class: 'hits' });
    hits.slice(0, 150).forEach(x => list.append(resultItem(x[0], x[1])));
    root.append(list);
    app.replaceChildren(root);
  }

  /* ---------- đã đánh dấu ---------- */
  function viewStars() {
    document.title = 'Đã đánh dấu · JLPT N2';
    const ids = new Set(store.keys('star:'));
    const root = h('div', { class: 'stack' }, h('div', { class: 'ehead' }, h('h1', null, '⭐ Câu đã đánh dấu'), h('a', { class: 'muted small', href: '#/' }, '← Trang chủ')));
    const hits = IDX.search.filter(r => ids.has(r[0] + '-' + r[1]));
    if (!hits.length) root.append(h('p', { class: 'muted' }, 'Chưa có câu nào. Bấm ☆ ở góc phải mỗi câu để đánh dấu.'));
    else {
      root.append(h('p', { class: 'muted' }, hits.length + ' câu'));
      const list = h('div', { class: 'hits' });
      hits.forEach(r => list.append(resultItem(r, esc(r[4].slice(0, 160)))));
      root.append(list);
    }
    app.replaceChildren(root);
  }

  function notFound() { app.replaceChildren(h('p', null, 'Không tìm thấy trang. ', h('a', { href: '#/' }, 'Về trang chủ'))); }
  function fail(e) { app.replaceChildren(h('p', { class: 'bad' }, String(e.message || e)), h('p', null, h('a', { href: '#/' }, 'Về trang chủ'))); }

  A.doc = { applyViPref, resetObserver, countReadByExam, mondaiBody, mondaiHead, qCard, choiceCard, startWrong, viewPractice, fmtStem, optText, resultItem, viewExam, viewKind, viewSearch, viewStars };
})(window.N2APP);
