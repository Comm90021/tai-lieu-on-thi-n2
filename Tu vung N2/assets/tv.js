(() => {
  'use strict';

  const [W, R, HV, M, SYN, ANT, REL, USE, MX, SRC, DE] = Array.from({ length: 11 }, (_, i) => i);
  const wordKey = word => word[W] + '|' + word[R];
  const entry = (state, key) => state[key] || [0, 0, 0];
  const tested = word => word[DE].some(item => item[3] === 'a');

  function normalize(value) {
    return String(value ?? '').normalize('NFKC')
      .replace(/[ァ-ヶヽヾ]/g, char => String.fromCharCode(char.charCodeAt(0) - 96))
      .normalize('NFD').replace(/(?<=\p{Script=Latin})\p{M}+/gu, '')
      .replace(/[Đđ]/g, 'd').toLowerCase().normalize('NFC');
  }

  function indexWords(words) {
    return words.map((word, i) => {
      const books = [...new Set(word[SRC].map(source => source[0]))];
      return {
        i, key: wordKey(word), books, bookCount: books.filter(key => key !== 'DE').length,
        exams: word[DE].filter(item => item[3] === 'a').length,
        kata: /^[\p{Script=Katakana}ー]+$/u.test(word[W]),
        search: [word[W], word[R], word[HV], word[M], word[SYN]].map(normalize).join('\n')
      };
    });
  }

  function randomOrder(seed, length) {
    const order = Array.from({ length }, (_, i) => i);
    let value = seed >>> 0;
    for (let i = length - 1; i > 0; i--) {
      value = (Math.imul(value, 1664525) + 1013904223) >>> 0;
      const j = Math.floor(value / 4294967296 * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    const ranks = new Int32Array(length);
    order.forEach((id, rank) => { ranks[id] = rank; });
    return ranks;
  }

  function queue(index, state, { books, tab, filters = {}, order, ranks, query = '', status = 'all' }) {
    const selected = new Set(books);
    const terms = normalize(query).trim().split(/\s+/).filter(Boolean);
    const rows = [];
    for (const item of index) {
      if (!item.books.some(book => selected.has(book))) continue;
      const [s, miss, t] = entry(state, item.key);
      if (tab === 'review') {
        if (s === 2) rows.push({ ...item, miss, t });
        continue;
      }
      if (tab === 'new' && s !== 0) continue;
      if (tab === 'lookup' && status !== 'all' && s !== Number(status)) continue;
      if (filters.multi && item.bookCount < 2 || filters.exam && !item.exams || filters.kata && !item.kata) continue;
      if (terms.every(term => item.search.includes(term))) rows.push(item);
    }
    if (tab === 'review') rows.sort((a, b) => (order === 'miss' ? b.miss - a.miss : 0) || a.t - b.t || a.i - b.i);
    else if (order === 'shuffle' && ranks) rows.sort((a, b) => ranks[a.i] - ranks[b.i]);
    else if (order === 'multi') rows.sort((a, b) => b.bookCount - a.bookCount);
    else if (order === 'exam') rows.sort((a, b) => b.exams - a.exams);
    return rows.map(item => item.i);
  }

  function dayKey(now) {
    const pad = n => String(n).padStart(2, '0');
    return [now.getFullYear(), pad(now.getMonth() + 1), pad(now.getDate())].join('-');
  }

  function plan(remaining, now) {
    const days = (Date.UTC(2026, 11, 6) - Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())) / 86400000;
    return { days: Math.max(0, days), passed: days < 0, perDay: Math.ceil(remaining / Math.max(1, days)) };
  }

  function encode(bytes) {
    const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
    let result = '';
    for (let i = 0; i < bytes.length; i += 3) {
      const a = bytes[i], b = bytes[i + 1], c = bytes[i + 2];
      result += alphabet[a >> 2] + alphabet[((a & 3) << 4) | (b >> 4)];
      if (b !== undefined) result += alphabet[((b & 15) << 2) | (c >> 6)];
      if (c !== undefined) result += alphabet[c & 63];
    }
    return result;
  }

  function decode(code) {
    const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
    if (!/^[\w-]*$/.test(code) || code.length % 4 === 1) throw new Error('Mã không hợp lệ');
    let bits = 0, buffer = 0;
    const bytes = [];
    for (const char of code) {
      buffer = (buffer << 6) | alphabet.indexOf(char);
      bits += 6;
      if (bits >= 8) {
        bits -= 8;
        bytes.push((buffer >> bits) & 255);
      }
    }
    if (bits && (buffer & ((1 << bits) - 1))) throw new Error('Mã không hợp lệ');
    return bytes;
  }

  function pack(words, state) {
    const bytes = [];
    let last = -1, length = 0;
    for (const word of words) {
      const [s, miss] = entry(state, wordKey(word));
      const byte = s | (Math.min(miss, 63) << 2);
      if (byte !== last || length === 255) {
        if (length) bytes.push(length, last);
        last = byte;
        length = 0;
      }
      length++;
    }
    if (length) bytes.push(length, last);
    return encode(bytes);
  }

  function unpack(words, code, now) {
    const bytes = decode(code);
    const result = Object.create(null);
    let position = 0;
    if (bytes.length % 2) throw new Error('Mã không hợp lệ');
    for (let i = 0; i < bytes.length; i += 2) {
      const [length, byte] = [bytes[i], bytes[i + 1]];
      const s = byte & 3;
      if (!length || s === 3 || (!s && byte) || position + length > words.length) throw new Error('Mã không hợp lệ');
      for (let j = 0; j < length; j++, position++) {
        if (s) result[wordKey(words[position])] = [s, byte >> 2, now];
      }
    }
    if (position !== words.length) throw new Error('Mã không đủ dữ liệu');
    return result;
  }

  function merge(left, right, now) {
    const result = Object.create(null);
    for (const key of new Set([...Object.keys(left), ...Object.keys(right)])) {
      const [a, missesA] = entry(left, key);
      const [b, missesB] = entry(right, key);
      if (a || b) result[key] = [a && b && a !== b ? 2 : a || b, Math.max(missesA, missesB), now];
    }
    return result;
  }

  function cleanState(value) {
    if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Tiến độ không hợp lệ');
    const result = Object.create(null);
    for (const [key, item] of Object.entries(value)) {
      if (!key.includes('|') || !Array.isArray(item) || ![1, 2].includes(item[0]) ||
          !Number.isSafeInteger(item[1]) || item[1] < 0 || !Number.isFinite(item[2]) || item[2] < 0) {
        throw new Error('Tiến độ không hợp lệ');
      }
      result[key] = item.slice(0, 3);
    }
    return result;
  }

  window.N2TVCORE = { wordKey, normalize, indexWords, randomOrder, queue, dayKey, plan, pack, unpack, merge, cleanState };
  if (typeof document === 'undefined' || !document.getElementById('workspace')) return;

  const $ = id => document.getElementById(id);
  const data = window.N2TV;
  if (!data || !Array.isArray(data.words)) {
    $('missing').hidden = false;
    return;
  }
  $('workspace').hidden = false;
  const words = data.words;
  const index = indexWords(words);
  const byKey = new Map(index.map(item => [item.key, item.i]));
  const bookNames = new Map(data.books.map(book => [book.key, book.name]));
  const params = new URLSearchParams(location.search);
  const demo = params.get('demo');
  const num = n => n.toLocaleString('vi-VN', { minimumGroupingDigits: 1 });
  const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
  const compact = matchMedia('(max-width: 999px)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const list = $('list');
  const study = $('study');
  const dialog = $('dialog');
  const speeds = [1, 1.5, 2, 3, 5];
  const sizeOptions = [30, 50, 100];
  const maskOptions = [[W, 'Kanji'], [R, 'Đọc'], [HV, 'Hán Việt'], [M, 'Nghĩa']];
  const presets = [
    ['all', 'Xem hết', 0], ['meaning', 'Đoán nghĩa', 12],
    ['reading', '読み 問題1', 14], ['writing', '表記 問題2', 5], ['syn', '言い換え 問題5', 12]
  ];
  const filters = [['multi', 'Có trong ≥ 2 sách'], ['exam', 'Đã ra đề thật'], ['kata', 'Katakana']];
  const orders = [['book', 'Theo sách'], ['shuffle', 'Trộn'], ['multi', 'Nhiều sách trước'], ['exam', 'Đã ra đề trước']];
  const reviewOrders = [['old', 'Lâu chưa ôn trước'], ['miss', 'Sai nhiều trước']];

  function load(key, fallback) {
    if (demo) return fallback;
    try { return JSON.parse(localStorage.getItem('n2tv:' + key)) ?? fallback; }
    catch (error) { return fallback; }
  }

  function save(key, value) {
    if (demo) return;
    try {
      if (value === null) localStorage.removeItem('n2tv:' + key);
      else localStorage.setItem('n2tv:' + key, JSON.stringify(value));
    } catch (error) { notify('Trình duyệt không lưu được tiến độ trên thiết bị này.'); }
  }

  let state;
  try { state = cleanState(load('st', {})); }
  catch (error) { state = Object.create(null); }
  const prefs = Object.assign({
    books: ['M2', 'T25', 'DE'], filters: {}, order: 'exam', reviewOrder: 'old', mask: 12, preset: 'meaning',
    size: 50, flipMiss: true, layout: 'table', speed: 2, voice: false
  }, load('prefs', {}));
  let seed = load('seed', 20261129);
  let ranks = randomOrder(seed, words.length);
  let log = load('log', {});
  let undo = load('undo', null);
  let block = load('blk', null);
  const savedTab = load('tab', 'new');
  let tab = ['new', 'review', 'lookup'].includes(savedTab) ? savedTab : 'new';
  let lookupPage = 0, lookupStatus = 'all', query = '', searchTimer;
  const lookupCounted = new Map();
  let shown = [], lookupRows = [], rowNodes = new Map(), scoped = [], count = [0, 0, 0];
  let focus = -1, noticeTimer;
  const revealed = new Set(), details = new Set(), expanded = new Set();
  let autoMode = 'off', autoAt = -1, autoReveal = null, nextTimer, revealTimer, autoDone = false;
  let jaVoice = null;

  function notify(message) {
    $('notice').textContent = message;
    $('notice').hidden = false;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => { $('notice').hidden = true; }, 3000);
  }

  function queueFor(mode) {
    return queue(index, state, {
      books: prefs.books, tab: mode, filters: prefs.filters,
      order: mode === 'review' ? prefs.reviewOrder : prefs.order, ranks,
      query: mode === 'lookup' ? query : '', status: lookupStatus
    });
  }

  function scopeSignature(mode) {
    return JSON.stringify([prefs.books, prefs.size, mode === 'review' ? prefs.reviewOrder :
      [prefs.filters, prefs.order, prefs.order === 'shuffle' ? seed : 0]]);
  }

  function getBlock(mode) {
    return block?.[mode];
  }

  function buildBlock(mode, previous, repeat = false) {
    const available = queueFor(mode);
    let visited = mode === 'review' && previous ? previous.visited.filter(key => entry(state, key)[0] === 2) : [];
    const skip = new Set(visited);
    let candidates = available.filter(id => !skip.has(index[id].key));
    if (repeat && !candidates.length) {
      visited = [];
      candidates = available;
    }
    return {
      scope: scopeSignature(mode), number: previous ? previous.number + 1 : 1, visited,
      keys: candidates.slice(0, prefs.size).map(id => index[id].key),
      marks: {}, counted: {}, dirty: false
    };
  }

  function saveBlocks() { save('blk', block); }

  function ensureBlock(mode) {
    if (!block || typeof block !== 'object') block = {};
    const current = getBlock(mode);
    if (!current || current.scope !== scopeSignature(mode) || !Array.isArray(current.keys) ||
        current.keys.some(key => !byKey.has(key)) || !Array.isArray(current.visited)) {
      block[mode] = buildBlock(mode, null);
      saveBlocks();
    } else if (!current.keys.length && queueFor(mode).length) {
      block[mode] = buildBlock(mode, null);
      saveBlocks();
    }
    return block[mode];
  }

  function recalcScope() {
    const selected = new Set(prefs.books);
    scoped = index.filter(item => item.books.some(book => selected.has(book)));
    count = [0, 0, 0];
    for (const item of scoped) count[entry(state, item.key)[0]]++;
  }

  function updateProgress() {
    const [fresh, known, wrong] = count;
    const done = known + wrong;
    const daily = log[dayKey(new Date())] || { q: 0, o: 0 };
    const schedule = plan(fresh, new Date());
    $('scanned').textContent = 'Đã quét ' + num(done) + ' / ' + num(scoped.length);
    $('progress').max = scoped.length || 1;
    $('progress').value = done;
    $('totals').textContent = 'Thuộc ' + num(known) + ' · Chưa thuộc ' + num(wrong);
    $('today').textContent = 'Hôm nay · quét ' + num(daily.q) + ' · ôn ' + num(daily.o);
    $('plan').textContent = schedule.passed ? 'Đã qua kỳ thi' : 'Còn ' + num(schedule.days) + ' ngày · nên quét ~' + num(schedule.perDay) + ' từ/ngày';
    $('mobile-progress').textContent = $('scanned').textContent + ' · ' + $('totals').textContent;
    $('review-count').textContent = '(' + num(wrong) + ')';
    const current = getBlock(tab);
    if (tab !== 'lookup' && current?.keys.length) {
      const remaining = tab === 'new' ? fresh : wrong;
      $('block-subtitle').textContent = num(current.keys.length) + ' từ · còn ' + num(remaining) + (tab === 'new' ? ' từ chưa quét' : ' từ chưa thuộc');
    }
  }

  function chip(label, type, key, on) {
    return '<button class="chip' + (on ? ' on' : '') + '" data-' + type + '="' + esc(key) +
      '" aria-pressed="' + on + '">' + label + '</button>';
  }

  function renderControls() {
    for (const button of $('tabs').querySelectorAll('button')) {
      if (button.dataset.tab === tab) button.setAttribute('aria-current', 'page');
      else button.removeAttribute('aria-current');
    }
    $('books').innerHTML = data.books.map(book => chip(
      esc(book.name) + ' <span>' + num(book.n) + '</span>', 'book', book.key, prefs.books.includes(book.key)
    )).join('');
    $('filters').innerHTML = filters.map(([key, label]) => chip(label, 'filter', key, !!prefs.filters[key])).join('');
    $('extra-settings').hidden = tab === 'review';
    $('order').replaceChildren(...(tab === 'review' ? reviewOrders : orders).map(([value, title]) => new Option(title, value)));
    $('order').value = tab === 'review' ? prefs.reviewOrder : prefs.order;
    $('shuffle').hidden = tab === 'review' || prefs.order !== 'shuffle';
    $('masks').innerHTML = maskOptions.map(([i, label]) => chip(label, 'mask', i, isMasked(i))).join('');
    $('sizes').innerHTML = sizeOptions.map(n => chip(n, 'size', n, prefs.size === n)).join('');
    $('presets').innerHTML = presets.map(([key, label]) => chip(esc(label), 'preset', key, prefs.preset === key)).join('');
    for (const button of $('layouts').querySelectorAll('button')) button.setAttribute('aria-pressed', button.dataset.layout === prefs.layout);
    $('flip-miss').checked = prefs.flipMiss;
    $('lookup-filter').hidden = tab !== 'lookup';
    $('lookup-status').value = lookupStatus;
    $('workspace').classList.toggle('lookup', tab === 'lookup');
    $('help').hidden = helpDismissed;
    $('speed').value = prefs.speed;
    $('voice').checked = prefs.voice;
    $('voice-mobile').checked = prefs.voice;
    study.classList.toggle('show-syn', prefs.preset === 'syn');
    updateAutoControls();
  }

  const isMasked = field => !!(prefs.mask & (1 << field));
  const kanaOnly = word => !/\p{Script=Han}/u.test(word[W]);

  function cell(word, field, cls, open, extra = '') {
    const content = field === R && word[R] === word[W] ? '' : word[field];
    const mask = content && !open && isMasked(field) && (field !== W || !kanaOnly(word));
    return '<span class="cell ' + cls + (mask ? ' mask' : '') + '"' + extra +
      (field === W || field === R || field === SYN ? ' lang="ja"' : '') + '>' + esc(content) + '</span>';
  }

  function wordActions() {
    return '<span class="word-actions"><button data-word-action="known" aria-label="Đánh thuộc" title="Đánh thuộc">✓</button>' +
      '<button data-word-action="toggle" aria-label="Bật/tắt chưa thuộc" title="Bật/tắt chưa thuộc">✗</button>' +
      '<button data-word-action="detail" aria-label="Chi tiết" aria-expanded="false" title="Chi tiết">▾</button></span>';
  }

  function faceField(word) {
    return [W, R, M].find(field => word[field] && (!isMasked(field) || field === W && kanaOnly(word)));
  }

  function bodyHTML(id) {
    const word = words[id];
    const open = revealed.has(id) || autoReveal === id;
    const badge = tested(word) ? '<span class="word-badge exam-badge" title="' + esc(
      [...new Set(word[DE].filter(item => item[3] === 'a').map(item => data.exams[item[0]] || item[0]))].join(', ')
    ) + '">đề</span>' : '';
    const miss = '<span class="word-badge miss-badge" hidden></span>';
    if (prefs.layout === 'table') {
      return '<span class="term-wrap">' + cell(word, W, 'term ja', open) + badge + miss + '</span>' +
        cell(word, R, 'reading ja', open) + cell(word, HV, 'hv muted small', open) +
        cell(word, M, 'meaning', open) + cell(word, SYN, 'syn-col ja', open, ' title="' + esc(word[SYN]) + '"') + wordActions();
    }
    const face = faceField(word);
    const front = face === undefined ? '<span class="mask">□□□□</span>' :
      cell(word, face, face === M ? 'meaning' : 'term ja', true);
    const rest = [[W, 'ja'], [R, 'ja'], [HV, 'small muted'], [M, 'meaning'], [SYN, 'ja']]
      .filter(([field]) => field !== face && word[field] && !(field === R && word[R] === word[W]) &&
        (field !== SYN || prefs.preset === 'syn'))
      .map(([field, cls]) => cell(word, field, cls, true)).join('');
    return '<span>' + front + miss + '</span>' + badge + (expanded.has(id) ? '<div class="grid-fields">' + rest +
      '</div>' + wordActions() : '');
  }

  function detailHTML(id) {
    const word = words[id];
    const entries = [[SYN, 'Đồng nghĩa'], [ANT, 'Trái nghĩa'], [REL, 'Liên quan'], [USE, 'Cách dùng']]
      .filter(([field]) => word[field]).map(([field, label]) =>
        '<dt>' + label + '</dt><dd' + (field === USE ? '' : ' class="ja" lang="ja"') + '>' + esc(word[field]) + '</dd>');
    if (word[MX].length) entries.push('<dt>Nghĩa khác</dt><dd>' + word[MX].map(esc).join('<br>') + '</dd>');
    if (word[SRC].length) entries.push('<dt>Nguồn</dt><dd>' + word[SRC].map(([key, n]) =>
      esc(bookNames.get(key) || key) + ' · ' + num(n)).join(', ') + '</dd>');
    if (word[DE].length) entries.push('<dt>Đã ra đề</dt><dd class="chips">' + word[DE].map(([exam, q, mon, type]) =>
      '<a class="chip' + (type === 'a' ? ' on' : ' exam-other') + '" href="../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/de/' +
      encodeURIComponent(exam) + '/moji/' + encodeURIComponent(q) + '">Đề ' + esc(data.exams[exam] || exam) +
      ' · 問題' + esc(mon) + '</a>').join('') + '</dd>');
    return '<dl>' + entries.join('') + '</dl><button class="btn" data-word-action="speak" aria-label="Đọc từ">🔊 Đọc từ</button>';
  }

  function visualState(id) {
    const key = index[id].key;
    const current = getBlock(tab);
    if (tab === 'review' && !(key in current.marks)) return 0;
    return entry(state, key)[0];
  }

  function refreshRow(id) {
    const row = rowNodes.get(id);
    if (!row) return;
    const s = visualState(id);
    row.dataset.state = s;
    const misses = entry(state, index[id].key)[1];
    const badge = row.querySelector('.miss-badge');
    badge.hidden = s !== 2 || misses < 2;
    badge.textContent = '×' + num(misses);
    row.querySelector('[data-word-action="toggle"]')?.setAttribute('aria-pressed', String(s === 2));
  }

  function refreshBody(id) {
    const row = rowNodes.get(id);
    if (!row) return;
    row.classList.toggle('open-grid', expanded.has(id));
    row.querySelector('.word-body').innerHTML = bodyHTML(id);
    row.querySelector('[data-word-action="detail"]')?.setAttribute('aria-expanded', String(details.has(id)));
    refreshRow(id);
  }

  function renderList() {
    if (tab === 'lookup') {
      lookupRows = queueFor(tab);
      const lastPage = Math.max(0, Math.ceil(lookupRows.length / prefs.size) - 1);
      lookupPage = Math.min(lookupPage, lastPage);
      shown = lookupRows.slice(lookupPage * prefs.size, (lookupPage + 1) * prefs.size);
      $('block-title').textContent = 'Tra cứu từ vựng';
      $('block-subtitle').textContent = num(lookupRows.length) + ' từ';
      $('page-label').textContent = 'Trang ' + num(lookupPage + 1) + ' / ' + num(lastPage + 1);
      $('pagination').querySelector('[data-action="prev"]').disabled = lookupPage === 0;
      $('pagination').querySelector('[data-action="next"]').disabled = lookupPage === lastPage;
      $('pagination').hidden = !lastPage;
    } else {
      const current = ensureBlock(tab);
      shown = current.keys.map(key => byKey.get(key));
      $('block-title').textContent = shown.length ? 'Khối ' + num(current.number) :
        (tab === 'new' ? 'Không còn từ mới' : 'Không có từ cần ôn');
      $('block-subtitle').textContent = '';
      $('pagination').hidden = true;
    }
    const table = prefs.layout === 'table';
    list.className = table ? 'table-list' : 'grid-list';
    $('table-head').hidden = !table || !shown.length;
    list.innerHTML = shown.length ? shown.map(id => '<article class="word' + (expanded.has(id) ? ' open-grid' : '') +
      '" data-id="' + id + '"><div class="swipe"><span class="swipe-feedback" aria-hidden="true"></span><div class="word-body' +
      (table ? ' row-columns' : '') + '">' + bodyHTML(id) + '</div></div><div class="word-detail"' +
      (details.has(id) ? '>' + detailHTML(id) : ' hidden>') + '</div></article>').join('') :
      '<p class="empty muted">' + (tab === 'lookup' ? 'Không tìm thấy từ phù hợp.' : 'Hãy đổi phạm vi hoặc chuyển sang tab khác.') + '</p>';
    rowNodes = new Map([...list.querySelectorAll('.word')].map(row => [Number(row.dataset.id), row]));
    shown.forEach(refreshRow);
    if (shown.includes(focus)) rowNodes.get(focus).classList.add('focused');
    $('finish').disabled = !shown.length;
    $('undo').disabled = !undo;
    updateProgress();
    updateAutoControls();
  }

  function resetView(scroll = false) {
    stopAuto();
    if (scroll) lookupCounted.clear();
    focus = -1;
    revealed.clear();
    details.clear();
    expanded.clear();
    renderList();
    if (scroll) window.scrollTo(0, 0);
  }

  function recordState(key, value) {
    const old = entry(state, key)[0];
    if (old !== value?.[0]) {
      count[old]--;
      count[value?.[0] || 0]++;
    }
    if (value) state[key] = value;
    else delete state[key];
  }

  function mark(id, action) {
    const key = index[id].key;
    const current = tab === 'lookup' ? null : getBlock(tab);
    const [s, miss] = entry(state, key);
    const red = visualState(id) === 2;
    const now = Date.now();
    if (action === 'toggle' && red) {
      if (current) {
        const [before, priorMiss, priorTime] = current.marks[key]?.before || [s, miss, now];
        recordState(key, before ? [before, Math.max(priorMiss, miss), priorTime] : null);
        delete current.marks[key];
      } else {
        recordState(key, [1, miss, now]);
      }
    } else {
      const next = action === 'known' ? 1 : 2;
      if (current && !current.marks[key]) current.marks[key] = { before: entry(state, key).slice() };
      const counted = current ? current.counted[key] : lookupCounted.get(key);
      const nextMiss = next === 2 && !counted ? miss + 1 : Math.max(miss, counted || 0);
      if (current) {
        if (next === 2) current.counted[key] = nextMiss;
        current.marks[key].applied = next;
      } else if (next === 2) lookupCounted.set(key, nextMiss);
      recordState(key, [next, nextMiss, now]);
    }
    if (current) {
      current.dirty = true;
      saveBlocks();
    }
    save('st', state);
    refreshRow(id);
    updateProgress();
  }

  function finish() {
    if (tab === 'lookup' || !shown.length) return;
    const current = getBlock(tab);
    const now = Date.now(), today = dayKey(new Date(now));
    const before = Object.fromEntries(current.keys.map(key => [key, state[key] || null]));
    undo = { tab, block: current, before, today, priorLog: log[today] || null };
    const daily = { ...(log[today] || { q: 0, o: 0 }) };
    daily[tab === 'new' ? 'q' : 'o'] += current.keys.length;
    log[today] = daily;
    for (const key of current.keys) {
      const [s, miss] = entry(state, key);
      state[key] = [current.marks[key]?.applied === 2 && s === 2 ? 2 : 1, Math.max(miss, current.counted[key] || 0), now];
    }
    const prior = tab === 'review' ? { ...current, visited: [...new Set([...current.visited, ...current.keys])] } : current;
    block[tab] = buildBlock(tab, prior, true);
    save('st', state);
    save('log', log);
    save('undo', undo);
    saveBlocks();
    recalcScope();
    resetView(true);
  }

  function restore() {
    if (!undo) return;
    if (Object.values(block || {}).some(item => item.dirty) &&
        !window.confirm('Khôi phục lần Xong khối gần nhất? Các từ trùng với khối đã xong sẽ trở về trạng thái trước đó.')) return;
    for (const [key, value] of Object.entries(undo.before)) {
      if (value) state[key] = value;
      else delete state[key];
    }
    if (undo.priorLog) log[undo.today] = undo.priorLog;
    else delete log[undo.today];
    tab = undo.tab;
    if (undo.block.scope === scopeSignature(tab) && undo.block.keys.every(key => byKey.has(key))) block[tab] = undo.block;
    else delete block[tab];
    undo = null;
    save('st', state);
    save('log', log);
    save('undo', null);
    save('tab', tab);
    saveBlocks();
    recalcScope();
    renderControls();
    resetView(true);
  }

  function switchTab(next, scroll = true) {
    if (next === tab) return;
    tab = next;
    save('tab', tab);
    lookupPage = 0;
    renderControls();
    resetView(scroll);
  }

  function changeScope(affected, apply) {
    if (affected.some(mode => getBlock(mode)?.dirty) &&
        !window.confirm('Dựng lại khối đang dở? Các dấu đã lưu vẫn được giữ.')) {
      $('order').value = tab === 'review' ? prefs.reviewOrder : prefs.order;
      return;
    }
    apply();
    for (const mode of affected) if (block) delete block[mode];
    save('prefs', prefs);
    saveBlocks();
    lookupPage = 0;
    recalcScope();
    renderControls();
    resetView(true);
  }

  function applyMasks() {
    revealed.clear();
    save('prefs', prefs);
    renderControls();
    renderList();
  }

  function flip(id) {
    if (prefs.layout === 'grid') {
      if (expanded.delete(id)) {
        if (details.has(id)) toggleDetail(id);
      } else {
        expanded.add(id);
        if (prefs.flipMiss) mark(id, 'miss');
      }
      refreshBody(id);
      return;
    }
    const word = words[id];
    const hasMask = maskOptions.some(([field]) => isMasked(field) && word[field] &&
      !(field === R && word[R] === word[W]) && !(field === W && kanaOnly(word)));
    if (!hasMask) {
      mark(id, 'toggle');
    } else if (revealed.delete(id)) {
      refreshBody(id);
    } else {
      revealed.add(id);
      if (prefs.flipMiss) mark(id, 'miss');
      refreshBody(id);
    }
  }

  function toggleDetail(id) {
    if (!rowNodes.has(id)) return;
    const open = !details.delete(id);
    if (open) {
      details.add(id);
      if (prefs.layout === 'grid' && !expanded.has(id)) {
        expanded.add(id);
        refreshBody(id);
      }
    }
    const row = rowNodes.get(id);
    const panel = row.querySelector('.word-detail');
    panel.hidden = !open;
    panel.innerHTML = open ? detailHTML(id) : '';
    row.querySelector('[data-word-action="detail"]')?.setAttribute('aria-expanded', String(open));
  }

  function setFocus(id, scroll = false) {
    rowNodes.get(focus)?.classList.remove('focused');
    focus = id;
    const row = rowNodes.get(id);
    if (!row) return;
    row.classList.add('focused');
    if (scroll) {
      const target = window.scrollY + row.getBoundingClientRect().top - window.innerHeight * .35;
      window.scrollTo({ top: Math.max(0, target), behavior: reduced.matches ? 'auto' : 'smooth' });
    }
  }

  function updateVoice() {
    jaVoice = window.speechSynthesis?.getVoices().find(voice => /^ja(?:[-_]|$)/i.test(voice.lang)) || null;
    updateAutoControls();
  }

  function speak(id, silent = false) {
    if (!jaVoice || !window.speechSynthesis || typeof SpeechSynthesisUtterance === 'undefined') {
      if (!silent) notify('Thiết bị chưa có giọng đọc tiếng Nhật.');
      return;
    }
    const phrase = new SpeechSynthesisUtterance(words[id][R] || words[id][W]);
    phrase.lang = 'ja-JP';
    phrase.voice = jaVoice;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(phrase);
  }

  function updateAutoControls() {
    const autoAvailable = prefs.layout === 'table' && !!shown.length;
    const running = autoMode === 'running';
    $('auto-controls').hidden = !autoAvailable;
    $('play-top').hidden = !autoAvailable;
    $('quick-miss').hidden = !running;
    for (const button of [$('play'), $('play-top')]) {
      button.textContent = running ? '⏸' : '▶';
      button.setAttribute('aria-label', running ? 'Tạm dừng trượt' : 'Trượt tự động');
    }
    $('voice-option').hidden = !jaVoice;
    $('voice-mobile-option').hidden = !jaVoice;
    $('finish').classList.toggle('ready', autoDone);
    $('finish').hidden = tab === 'lookup';
    $('undo').hidden = tab === 'lookup';
    $('bottom-actions').hidden = tab === 'lookup' && !autoAvailable;
    $('workspace').classList.toggle('lookup-grid', tab === 'lookup' && !autoAvailable);
  }

  function clearAutoTimers() {
    clearTimeout(nextTimer);
    clearTimeout(revealTimer);
  }

  function clearAutoReveal() {
    const previous = autoReveal;
    autoReveal = null;
    if (previous !== null && !revealed.has(previous)) refreshBody(previous);
  }

  function stopAuto(done = false) {
    clearAutoTimers();
    if (autoMode !== 'off' && prefs.voice) window.speechSynthesis?.cancel();
    autoMode = 'off';
    autoDone = done;
    autoAt = -1;
    clearAutoReveal();
    updateAutoControls();
  }

  function runAuto(i) {
    clearAutoTimers();
    clearAutoReveal();
    if (i >= shown.length) {
      stopAuto(true);
      return;
    }
    autoMode = 'running';
    autoDone = false;
    autoAt = i;
    const id = shown[i];
    setFocus(id, true);
    updateAutoControls();
    const duration = prefs.speed * 1000;
    revealTimer = setTimeout(() => {
      autoReveal = id;
      refreshBody(id);
      if (prefs.voice) speak(id, true);
    }, prefs.mask ? duration * .6 : 0);
    nextTimer = setTimeout(() => runAuto(i + 1), duration);
  }

  function toggleAuto() {
    if (prefs.layout !== 'table' || !shown.length) return;
    if (autoMode === 'running') {
      clearAutoTimers();
      if (prefs.voice) window.speechSynthesis?.cancel();
      autoMode = 'paused';
      updateAutoControls();
    } else {
      const start = autoMode === 'paused' ? autoAt : autoDone ? 0 : Math.max(0, shown.indexOf(focus));
      runAuto(start);
    }
  }

  function changeSpeed(speed) {
    prefs.speed = speed;
    $('speed').value = speed;
    save('prefs', prefs);
    if (autoMode === 'running') runAuto(autoAt);
  }

  let gesture = null, ignoreClickUntil = 0;
  list.addEventListener('pointerdown', event => {
    if (event.pointerType !== 'touch' || event.target.closest('button, a') || !event.isPrimary) return;
    const swipe = event.target.closest('.swipe');
    if (!swipe) return;
    gesture = { pointerId: event.pointerId, swipe, x: event.clientX, y: event.clientY, axis: null };
  });
  list.addEventListener('pointermove', event => {
    if (!gesture || event.pointerId !== gesture.pointerId) return;
    const dx = event.clientX - gesture.x, dy = event.clientY - gesture.y;
    if (!gesture.axis && Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy)) {
      gesture.axis = 'x';
      gesture.swipe.setPointerCapture(event.pointerId);
    } else if (!gesture.axis && Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) {
      gesture.axis = 'y';
    }
    if (gesture.axis !== 'x') return;
    gesture.swipe.dataset.swipe = dx < 0 ? 'miss' : 'known';
    gesture.swipe.firstElementChild.textContent = dx < 0 ? '✗' : '✓';
    gesture.swipe.lastElementChild.style.transform = 'translateX(' + dx + 'px)';
  });
  function endSwipe(event) {
    if (!gesture || event.pointerId !== gesture.pointerId) return;
    const { swipe, x, axis } = gesture;
    gesture = null;
    if (axis !== 'x') return;
    delete swipe.dataset.swipe;
    swipe.lastElementChild.style.transform = '';
    ignoreClickUntil = performance.now() + 350;
    const dx = event.clientX - x;
    if (event.type !== 'pointerup' || Math.abs(dx) < Math.min(70, swipe.offsetWidth * .25)) return;
    const id = Number(swipe.closest('.word').dataset.id);
    if (autoMode === 'off') setFocus(id);
    mark(id, dx < 0 ? 'miss' : 'known');
    navigator.vibrate?.(10);
  }
  list.addEventListener('pointerup', endSwipe);
  list.addEventListener('pointercancel', endSwipe);
  list.addEventListener('click', event => {
    if (performance.now() < ignoreClickUntil || event.target.closest('a')) return;
    const row = event.target.closest('.word');
    if (!row) return;
    const id = Number(row.dataset.id);
    const action = event.target.closest('[data-word-action]')?.dataset.wordAction;
    if (action === 'speak') { speak(id); return; }
    if (action === 'detail') {
      if (autoMode === 'off') setFocus(id);
      toggleDetail(id);
      return;
    }
    if (action) {
      if (autoMode === 'off') setFocus(id);
      mark(id, action);
    } else if (autoMode !== 'off') {
      toggleAuto();
    } else if (event.target.closest('.word-body')) {
      setFocus(id);
      flip(id);
    }
  });

  function setSettings(open) {
    $('settings').classList.toggle('open', open);
    $('settings-shade').hidden = !open;
    $('settings-toggle').setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('settings-open', open);
    if (compact.matches) (open ? $('settings-close') : $('settings-toggle')).focus({ preventScroll: true });
  }

  function setSearch(open) {
    document.querySelector('.topbar').classList.toggle('search-open', open);
    $('search-toggle').setAttribute('aria-expanded', String(open));
    if (open) $('search').focus();
    else {
      $('search').blur();
      if (compact.matches) $('search-toggle').focus();
    }
  }

  function searchNow() {
    query = $('search').value;
    lookupPage = 0;
    if (tab === 'lookup') resetView(true);
    else switchTab('lookup');
  }

  function clearImportHash() {
    if (location.hash.startsWith('#nhap=')) {
      try { history.replaceState(null, '', location.href.split('#')[0]); }
      catch (error) { location.hash = ''; }
    }
  }

  let modalCleanup = null;
  function modal(title, html, cleanup = null) {
    modalCleanup = cleanup;
    $('dialog-title').textContent = title;
    $('dialog-body').innerHTML = html;
    if (!dialog.open) dialog.showModal();
  }
  dialog.addEventListener('close', () => {
    modalCleanup?.();
    modalCleanup = null;
  });

  function offerImport(incoming, cleanup) {
    modal('Nhập tiến độ', '<p>Chọn cách nhập ' + num(Object.keys(incoming).length) +
      ' từ có tiến độ.</p><div class="chips"><button class="btn primary" data-import="merge">Gộp</button>' +
      '<button class="btn" data-import="replace">Thay hẳn</button><button class="btn" data-action="close">Hủy</button></div>', cleanup);
    $('dialog-body').onclick = event => {
      const mode = event.target.dataset.import;
      if (!mode) return;
      state = mode === 'merge' ? merge(state, incoming, Date.now()) : incoming;
      block = null;
      undo = null;
      save('st', state);
      saveBlocks();
      save('undo', null);
      recalcScope();
      resetView(true);
      dialog.close();
      notify('Đã nhập tiến độ.');
    };
  }

  function checkImportHash() {
    if (!location.hash.startsWith('#nhap=')) return;
    const value = location.hash.slice(6);
    const dot = value.indexOf('.');
    if (value.slice(0, dot) !== data.v) {
      modal('Khác phiên bản', '<p>Dữ liệu từ vựng khác phiên bản — tải lại trang ở cả hai máy rồi tạo link mới.</p>', clearImportHash);
      return;
    }
    try {
      offerImport(unpack(words, value.slice(dot + 1), Date.now()), clearImportHash);
    } catch (error) {
      modal('Không đọc được link', '<p>Mã tiến độ không hợp lệ.</p>', clearImportHash);
    }
  }

  function exportLink() {
    const link = location.href.split('#')[0] + '#nhap=' + data.v + '.' + pack(words, state);
    modal('Link chuyển máy', '<textarea id="transfer-link" readonly aria-label="Link chuyển máy">' + esc(link) +
      '</textarea><div class="chips"><button class="btn primary" data-action="copy">Chép</button>' +
      (typeof navigator.share === 'function' ? '<button class="btn" data-action="share">Chia sẻ</button>' : '') + '</div>');
    $('transfer-link').focus();
    $('transfer-link').select();
  }

  async function copyLink() {
    const field = $('transfer-link');
    try {
      await navigator.clipboard.writeText(field.value);
      notify('Đã chép link.');
    } catch (error) {
      field.focus();
      field.select();
      let copied = false;
      try { copied = document.execCommand('copy'); } catch (fallbackError) {}
      if (!copied) {
        let message = $('copy-message');
        if (!message) {
          message = document.createElement('p');
          message.id = 'copy-message';
          message.className = 'small muted';
          field.after(message);
        }
        message.textContent = 'Link đã được chọn. Dùng lệnh Chép của trình duyệt.';
      }
    }
  }

  function backup() {
    const url = URL.createObjectURL(new Blob([JSON.stringify(state)], { type: 'application/json' }));
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = 'tuvung-n2-' + dayKey(new Date()) + '.json';
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function printWords() {
    const rows = scoped.filter(item => entry(state, item.key)[0] === 2);
    $('print-sheet').innerHTML = '<h1>Từ vựng chưa thuộc · ' + num(rows.length) + '</h1><table><thead><tr>' +
      '<th>Từ</th><th>Đọc</th><th>Hán Việt</th><th>Nghĩa</th></tr></thead><tbody>' + rows.map(item => {
      const word = words[item.i];
      return '<tr><td class="ja" lang="ja">' + esc(word[W]) + '</td><td class="ja" lang="ja">' +
        esc(word[R] === word[W] ? '' : word[R]) + '</td><td>' + esc(word[HV]) + '</td><td>' + esc(word[M]) + '</td></tr>';
    }).join('') + '</tbody></table>';
    window.print();
  }

  function showKeys() {
    const commands = [['↓ / J, ↑ / K', 'Di chuyển tiêu điểm'], ['Space', 'Lật từ hoặc tạm dừng / chạy tiếp'],
      ['X / 2', 'Đánh chưa thuộc'], ['D / 1', 'Đánh thuộc'], ['Enter', 'Mở chi tiết'], ['N', 'Xong khối'],
      ['A', 'Bật / tắt trượt tự động'], ['[ / ]', 'Đổi tốc độ'], ['/', 'Tìm từ'], ['Esc', 'Đóng']];
    modal('Phím tắt', '<dl>' + commands.map(([key, label]) => '<dt><kbd class="kbd">' + esc(key) +
      '</kbd></dt><dd>' + label + '</dd>').join('') + '</dl>');
  }

  function toggleTheme() {
    const root = document.documentElement;
    const current = root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    root.dataset.theme = current === 'dark' ? 'light' : 'dark';
    if (!demo) {
      try { localStorage.setItem('n2de:theme', root.dataset.theme); } catch (error) {}
    }
  }

  let helpDismissed = !!load('help', false);
  const actions = {
    theme: toggleTheme, shortcuts: showKeys, finish, undo: restore, auto: toggleAuto,
    'auto-miss': () => { if (focus !== -1) mark(focus, 'miss'); },
    shuffle: () => changeScope(['new'], () => {
      seed = (seed + 1) >>> 0;
      ranks = randomOrder(seed, words.length);
      save('seed', seed);
    }),
    'hide-help': () => { helpDismissed = true; $('help').hidden = true; save('help', true); },
    prev: () => { lookupPage--; resetView(true); },
    next: () => { lookupPage++; resetView(true); },
    'export-link': exportLink, copy: copyLink,
    share: async () => {
      try { await navigator.share({ title: 'Tiến độ Từ vựng N2', url: $('transfer-link').value }); }
      catch (error) { if (error.name !== 'AbortError') copyLink(); }
    },
    backup, file: () => $('backup-input').click(), print: printWords,
    close: () => dialog.close()
  };

  document.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    const option = button.dataset;
    if (option.action) actions[option.action]?.();
    if (option.tab) switchTab(option.tab);
    if (option.book) changeScope(['new', 'review'], () => {
      prefs.books = prefs.books.includes(option.book) ? prefs.books.filter(key => key !== option.book) : [...prefs.books, option.book];
    });
    if (option.filter) changeScope(['new'], () => { prefs.filters[option.filter] = !prefs.filters[option.filter]; });
    if (option.size && Number(option.size) !== prefs.size) changeScope(['new', 'review'], () => { prefs.size = Number(option.size); });
    if (option.mask) {
      prefs.mask ^= 1 << Number(option.mask);
      prefs.preset = 'custom';
      applyMasks();
    }
    if (option.preset && option.preset !== prefs.preset) {
      const preset = presets.find(item => item[0] === option.preset);
      prefs.preset = preset[0];
      prefs.mask = preset[2];
      applyMasks();
    }
    if (option.layout && option.layout !== prefs.layout) {
      prefs.layout = option.layout;
      save('prefs', prefs);
      renderControls();
      resetView();
    }
  });

  $('order').addEventListener('change', event => {
    const order = event.target.value;
    const review = tab === 'review';
    changeScope([review ? 'review' : 'new'], () => { prefs[review ? 'reviewOrder' : 'order'] = order; });
  });
  $('lookup-status').addEventListener('change', event => { lookupStatus = event.target.value; lookupPage = 0; resetView(true); });
  $('speed').addEventListener('change', event => changeSpeed(Number(event.target.value)));
  $('flip-miss').addEventListener('change', event => { prefs.flipMiss = event.target.checked; save('prefs', prefs); });
  function changeVoice(event) {
    prefs.voice = event.target.checked;
    $('voice').checked = prefs.voice;
    $('voice-mobile').checked = prefs.voice;
    if (!prefs.voice) window.speechSynthesis?.cancel();
    save('prefs', prefs);
  }
  $('voice').addEventListener('change', changeVoice);
  $('voice-mobile').addEventListener('change', changeVoice);
  $('search').addEventListener('input', () => { clearTimeout(searchTimer); searchTimer = setTimeout(searchNow, 150); });
  $('search').addEventListener('keydown', event => {
    if (event.key === 'Enter') {
      clearTimeout(searchTimer);
      searchNow();
      setSearch(false);
    }
  });
  $('search-toggle').addEventListener('click', () => setSearch($('search-toggle').getAttribute('aria-expanded') !== 'true'));
  $('settings-toggle').addEventListener('click', () => setSettings(true));
  $('settings-close').addEventListener('click', () => setSettings(false));
  $('settings-shade').addEventListener('click', () => setSettings(false));
  compact.addEventListener('change', event => { if (!event.matches) setSettings(false); });
  $('backup-input').addEventListener('change', async event => {
    const input = event.target;
    const file = input.files[0];
    if (!file) return;
    try { offerImport(cleanState(JSON.parse(await file.text()))); }
    catch (error) { modal('Không đọc được file', '<p>File phải chứa tiến độ từ bản sao lưu Từ vựng N2.</p>'); }
    input.value = '';
  });

  document.addEventListener('keydown', event => {
    const key = event.key.toLowerCase();
    if (event.altKey || event.ctrlKey || event.metaKey || dialog.open) return;
    if (key === 'escape') {
      if ($('settings').classList.contains('open')) setSettings(false);
      else if (document.activeElement === $('search') || $('search-toggle').getAttribute('aria-expanded') === 'true') setSearch(false);
      else if (details.has(focus)) toggleDetail(focus);
      else if (expanded.has(focus)) flip(focus);
      else if (autoMode !== 'off') stopAuto();
      return;
    }
    if (event.target.closest('input, select, textarea, [contenteditable]')) return;
    if (key === '/') { event.preventDefault(); setSearch(true); return; }
    if (key === ' ' && autoMode !== 'off') { event.preventDefault(); toggleAuto(); return; }
    if (event.target.closest('button, a') && [' ', 'enter'].includes(key)) return;
    if (['arrowdown', 'arrowup', 'j', 'k'].includes(key) && shown.length) {
      event.preventDefault();
      if (autoMode !== 'off') stopAuto();
      const delta = key === 'arrowdown' || key === 'j' ? 1 : -1;
      const i = shown.indexOf(focus);
      setFocus(shown[Math.max(0, Math.min(shown.length - 1, i + delta))], true);
    } else if (key === 'n') finish();
    else if (key === 'a') toggleAuto();
    else if (key === '[' || key === ']') {
      const i = speeds.indexOf(prefs.speed) + (key === '[' ? -1 : 1);
      changeSpeed(speeds[Math.min(speeds.length - 1, Math.max(0, i))]);
    } else if (shown.length && [' ', 'x', '2', 'd', '1', 'enter'].includes(key)) {
      event.preventDefault();
      if (focus === -1) setFocus(shown[0]);
      if (key === ' ') flip(focus);
      else if (key === 'enter') toggleDetail(focus);
      else mark(focus, key === 'x' || key === '2' ? 'miss' : 'known');
    }
  });

  addEventListener('hashchange', checkImportHash);
  window.speechSynthesis?.addEventListener('voiceschanged', updateVoice);

  if (demo === 'dark') document.documentElement.dataset.theme = 'dark';
  if (['grid', 'luoi'].includes(demo)) prefs.layout = 'grid';
  if (demo === 'sai') {
    tab = 'review';
    const sample = queueFor('new').slice(0, 65);
    sample.forEach((id, i) => { state[index[id].key] = [2, i % 4 + 1, i]; });
    const sampleBlock = ensureBlock(tab);
    sample.slice(0, 7).forEach(id => {
      sampleBlock.marks[index[id].key] = { applied: 2, before: state[index[id].key] };
    });
  }
  recalcScope();
  updateVoice();
  renderControls();
  renderList();
  if (demo === 'chitiet' && shown.length) {
    const best = shown.find(id => words[id][DE].length && words[id][SYN]) ?? shown.find(id => words[id][DE].length) ?? shown[0];
    toggleDetail(best);
    if (shown.indexOf(best) > 8) rowNodes.get(best).scrollIntoView({ block: 'center' });
  }
  if (demo === 'caidat') setSettings(true);
  checkImportHash();
})();
