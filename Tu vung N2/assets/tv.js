(() => {
  'use strict';

  const [W, R, HV, M, SYN, ANT, REL, USE, MX, SRC, DE] = Array.from({ length: 11 }, (_, i) => i);
  // word[11] = cách đọc gốc khi trang đã sửa cách đọc lỗi (N2TN.r): khóa tiến độ vẫn theo bản gốc
  const wordKey = word => word[W] + '|' + (word[11] ?? word[R]);
  const entry = (state, key) => state[key] || [0, 0, 0];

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

  function queue(index, state, { books, tab = 'all', filters = {}, order, ranks, query = '', hideKnown = false }) {
    const selected = new Set(books);
    const terms = normalize(query).trim().split(/\s+/).filter(Boolean);
    const rows = [];
    for (const item of index) {
      if (!item.books.some(book => selected.has(book))) continue;
      const [s, miss, t] = entry(state, item.key);
      if ((tab === 'review' && s !== 2) || (tab === 'unread' && s !== 0) || (hideKnown && s === 1)) continue;
      if (filters.multi && item.bookCount < 2 || filters.exam && !item.exams || filters.kata && !item.kata) continue;
      if (terms.every(term => item.search.includes(term))) rows.push(tab === 'review' ? { ...item, miss, t } : item);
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
      if (!length || (!s && byte) || position + length > words.length) throw new Error('Mã không hợp lệ');
      for (let j = 0; j < length; j++, position++) {
        if (s) result[wordKey(words[position])] = [s, byte >> 2, now];
      }
    }
    if (position !== words.length) throw new Error('Mã không đủ dữ liệu');
    return result;
  }

  function merge(left, right, now) {
    const priority = [0, 2, 3, 1];
    const result = Object.create(null);
    for (const key of new Set([...Object.keys(left), ...Object.keys(right)])) {
      const [a, missesA] = entry(left, key);
      const [b, missesB] = entry(right, key);
      if (a || b) result[key] = [priority[a] >= priority[b] ? a : b, Math.max(missesA, missesB), now];
    }
    return result;
  }

  function cleanState(value) {
    if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Tiến độ không hợp lệ');
    const result = Object.create(null);
    for (const [key, item] of Object.entries(value)) {
      if (!key.includes('|') || !Array.isArray(item) || ![1, 2, 3].includes(item[0]) ||
          !Number.isSafeInteger(item[1]) || item[1] < 0 || !Number.isFinite(item[2]) || item[2] < 0) {
        throw new Error('Tiến độ không hợp lệ');
      }
      result[key] = item.slice(0, 3);
    }
    return result;
  }

  function virtualWindow(scrollTop, height, viewport, total, buffer = 30) {
    const first = Math.min(total, Math.max(0, Math.floor(scrollTop / height)));
    const last = Math.min(total, Math.max(first, Math.ceil((scrollTop + viewport) / height)));
    return [Math.max(0, first - buffer), Math.min(total, last + buffer)];
  }

  function makeTops(heights) {
    const tops = new Float64Array(heights.length + 1);
    for (let n = 0; n < heights.length; n++) tops[n + 1] = tops[n] + heights[n];
    return tops;
  }

  function rowAt(tops, y) {
    let low = 0, high = tops.length - 1;
    if (high <= 0) return -1;
    while (low + 1 < high) {
      const mid = (low + high) >>> 1;
      if (tops[mid] <= y) low = mid;
      else high = mid;
    }
    return low;
  }

  function virtualWindowVar(tops, scrollTop, viewport, buffer = viewport * 1.25) {
    if (tops.length <= 1) return [0, 0];
    const startY = scrollTop - buffer;
    if (startY >= tops[tops.length - 1]) return [tops.length - 1, tops.length - 1];
    const start = rowAt(tops, startY);
    const edge = scrollTop + viewport + buffer;
    const end = rowAt(tops, edge);
    return [start, Math.max(start, end + Number(tops[end] < edge))];
  }

  const cardFields = [[HV, 'Hán Việt'], [SYN, 'Đồng nghĩa'], [ANT, 'Trái nghĩa'], [REL, 'Liên quan'],
    [USE, 'Cách dùng'], [MX, 'Nghĩa khác'], [DE, 'Đã ra đề'], [SRC, 'Nguồn']];
  const allFields = cardFields.reduce((bits, [field]) => bits | (1 << field), 0);
  const compactFields = 1 << HV;
  const scales = [.85, 1, 1.15, 1.3, 1.5];

  function migratePrefs(saved, version, books) {
    const prefs = Object.assign({
      books, filters: {}, order: 'exam', reviewOrder: 'old', mask: 0, preset: 'all',
      flipMiss: true, layout: 'card', speed: 2, voice: false, hideKnown: false, fields: allFields, scale: 1
    }, saved);
    if (version < 2 && [...prefs.books].sort().join(',') === 'DE,M2,T25') prefs.books = books;
    if (version < 3) Object.assign(prefs, { layout: 'card', preset: 'all', mask: 0 });
    delete prefs.size;
    return prefs;
  }

  window.N2TVCORE = {
    wordKey, normalize, indexWords, randomOrder, queue, dayKey, plan, pack, unpack, merge, cleanState,
    virtualWindow, makeTops, rowAt, virtualWindowVar, migratePrefs
  };

  if (typeof document === 'undefined' || !document.getElementById('workspace')) return;

  const $ = id => document.getElementById(id);
  const data = window.N2TV;
  if (!data || !Array.isArray(data.words)) {
    $('missing').hidden = false;
    return;
  }
  const words = data.words;
  // Sửa cách đọc lỗi trong dữ liệu gốc (trợ từ を/が dính đầu, lỗi chép) theo N2TN.r — 02/12/2026
  if (window.N2TN && window.N2TN.src_v === data.v && window.N2TN.r) {
    for (const [i, r] of Object.entries(window.N2TN.r)) {
      const w = words[+i];
      if (w && w[11] == null) { w[11] = w[R]; w[R] = r; }
    }
  }
  const index = indexWords(words);
  const bank = window.N2TN;
  const tnKinds = [['mix', 'Trộn'], ['doc', 'Cách đọc'], ['nghia', 'Nghĩa'],
    ['dong', 'Đồng nghĩa'], ['trai', 'Trái nghĩa']];
  const tnSources = [['priority', 'Ưu tiên'], ['red', 'Chỉ từ đỏ'],
    ['exam', 'Chỉ đã ra đề'], ['books', 'Theo sách đang bật']];
  const tnReady = bank?.src_v === data.v && tnKinds.slice(1).every(([key]) => Array.isArray(bank[key]));
  const n2Books = new Set(data.books.filter(book => book.lv === 'N2' && book.key !== 'DE').map(book => book.key));
  const bookNames = new Map(data.books.map(book => [book.key, book.name]));
  const allBooks = data.books.map(book => book.key);
  const demo = new URLSearchParams(location.search).has('demo');
  const num = new Intl.NumberFormat('vi-VN', { minimumGroupingDigits: 1 }).format;
  const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
  const compact = matchMedia('(max-width: 999px)');
  const phone = matchMedia('(max-width: 759px)');
  const list = $('list'), spacer = $('spacer'), study = $('study'), dialog = $('dialog');
  const topbar = document.querySelector('.topbar');
  const speeds = [1, 1.5, 2, 3, 5];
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
  const savedPrefs = load('prefs', {});
  const prefsVersion = load('prefsVersion', 0);
  const prefs = migratePrefs(savedPrefs, prefsVersion, allBooks);
  if (prefsVersion < 3 || 'size' in savedPrefs) {
    save('prefs', prefs);
  }
  if (prefsVersion < 3) save('prefsVersion', 3);
  save('blk', null);
  save('undo', null);

  let seed = load('seed', 20261129), ranks = randomOrder(seed, words.length);
  let log = load('log', {}), positions = load('pos', {});
  const savedTab = load('tab', 'all');
  let tab = ['review', 'unread'].includes(savedTab) ? savedTab : 'all';
  let query = '', searchTimer, noticeTimer, persistTimer, listKey, progressDirty = false, positionDirty = false;
  let helpDismissed = load('help2', false);
  let shown = [], scoped = [], count = [0, 0, 0, 0], scopeIds = new Set();
  let heights = [], tops = makeTops(heights), columns = 1, viewport = 0, offset = 0, railHeight = 0, maxScroll = 0;
  let width = 0, fixedHeight = 40;
  let focusRow = -1, focusId, keyboardLine, lineY = -1, gridColumn = 0, detailId, frame = 0, renderedRange = [0, 0];
  let running = false, paused = false, autoReveal, stepTime, previousTime, autoTop, endTime;
  let jaVoice = null, trackingScroll = 0;
  const revealed = new Set(), rowNodes = new Map(), groupNodes = new Map();
  const unmeasured = new Map();
  const tnSaved = load('tn', {});
  const tnStats = Object.fromEntries(tnKinds.slice(1).map(([kind]) => {
    const counts = tnSaved.d?.[kind];
    return [kind, Array.isArray(counts) && counts.length === 2 &&
      counts.every(n => Number.isSafeInteger(n) && n >= 0) && counts[1] <= counts[0] ? counts : [0, 0]];
  }));
  const tnSeen = new Set(Array.isArray(tnSaved.seen) ? tnSaved.seen.filter(key => typeof key === 'string') : []);
  const tnDrawn = new Set();
  const tnHistory = [];
  let tnMode = 'mix', tnSource = 'priority', tnReverse = false, tnCursor = -1;
  let tnActive = false, tnChangedState = false, tnChangedScale = false;

  function notify(message) {
    $('notice').textContent = message;
    $('notice').hidden = false;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => { $('notice').hidden = true; }, 3000);
  }

  function queueFor() {
    return queue(index, state, {
      books: prefs.books, tab, filters: prefs.filters, order: tab === 'review' ? prefs.reviewOrder : prefs.order,
      ranks, query, hideKnown: prefs.hideKnown
    });
  }

  function signature() {
    const order = tab === 'review' ? prefs.reviewOrder : prefs.order;
    return JSON.stringify([allBooks.filter(book => prefs.books.includes(book)), tab, order,
      order === 'shuffle' ? seed : 0, filters.map(([key]) => !!prefs.filters[key]), !!prefs.hideKnown, normalize(query).trim()]);
  }

  function recalcScope() {
    const selected = new Set(prefs.books);
    scoped = index.filter(item => item.books.some(book => selected.has(book)));
    scopeIds = new Set(scoped.map(item => item.i));
    count = [0, 0, 0, 0];
    for (const item of scoped) count[entry(state, item.key)[0]]++;
  }

  let summary = '';
  function updateProgress(first = firstIndex()) {
    const [fresh, known, wrong, read] = count;
    const done = known + wrong + read;
    const now = new Date();
    const daily = log[dayKey(now)]?.q || 0;
    const schedule = plan(fresh, now);
    const remaining = schedule.passed ? 'Đã qua kỳ thi' :
      'còn ' + num(schedule.days) + ' ngày → ~' + num(schedule.perDay) + ' từ/ngày';
    $('scanned').textContent = 'Đã lướt ' + num(done) + ' / ' + num(scoped.length);
    $('progress').max = scoped.length || 1;
    $('progress').value = done;
    $('totals').textContent = 'Thuộc ' + num(known) + ' · Từ đỏ ' + num(wrong);
    $('today').textContent = 'Hôm nay đã lướt ' + num(daily);
    $('plan').textContent = remaining;
    $('review-count').textContent = '(' + num(wrong) + ')';
    summary = ' · đã lướt ' + num(done) + ' · đỏ ' + num(wrong) + ' · hôm nay ' + num(daily) + ' · ' + remaining;
    updateStatus(first);
  }

  function firstIndex() {
    return focusRow < 0 ? 0 : Math.min(shown.length - 1, focusRow * columns + gridColumn);
  }

  function updateStatus(first) {
    const text = '#' + num(shown.length ? first + 1 : 0) + ' / ' + num(shown.length) + summary;
    if ($('list-status').textContent !== text) $('list-status').textContent = text;
  }

  function flush() {
    clearTimeout(persistTimer);
    if (progressDirty) {
      save('st', state);
      save('log', log);
      progressDirty = false;
    }
    if (positionDirty) {
      save('pos', positions);
      positionDirty = false;
    }
  }

  function deferSave() {
    clearTimeout(persistTimer);
    persistTimer = setTimeout(flush, 500);
  }

  function remember(first = firstIndex()) {
    if (!listKey || !shown.length) return;
    if (positions[listKey]?.i === first && positions[listKey]?.key === index[shown[first]].key) return;
    if (!positions[listKey] && first === 0) return;
    positions[listKey] = { i: first, key: index[shown[first]].key };
    positionDirty = true;
    deferSave();
  }

  function setState(id, next, now) {
    const key = index[id].key;
    const [previous, misses] = entry(state, key);
    if (next === previous) return false;
    state[key] = [next, misses + Number(next === 2), now];
    if (scopeIds.has(id)) {
      count[previous]--;
      count[next]++;
    }
    if (!previous) {
      const daily = log[dayKey(new Date(now))] ||= { q: 0 };
      daily.q = (daily.q || 0) + 1;
    }
    progressDirty = true;
    refreshRow(id);
    return true;
  }

  function mark(id, target) {
    if (id === undefined) return;
    const previous = entry(state, index[id].key)[0];
    setState(id, previous === target ? 3 : target, Date.now());
    deferSave();
    if (prefs.hideKnown && tab === 'all' && (target === 1 || previous === 1)) {
      const wasRunning = running;
      rebuild({ preserve: true, keepDetail: true });
      if (wasRunning) toggleAuto();
    } else updateProgress();
    if (detailId === id) updateDetailMarks();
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
    $('order').replaceChildren(...(tab === 'review' ? reviewOrders : orders).map(([value, title]) => new Option(title, value)));
    $('order').value = tab === 'review' ? prefs.reviewOrder : prefs.order;
    $('shuffle').hidden = tab === 'review' || prefs.order !== 'shuffle';
    $('masks').innerHTML = maskOptions.map(([i, label]) => chip(label, 'mask', i, isMasked(i))).join('');
    $('presets').innerHTML = presets.map(([key, label]) => chip(esc(label), 'preset', key, prefs.preset === key)).join('');
    $('preset-select').value = prefs.preset;
    $('card-fields').innerHTML = cardFields.map(([field, label]) => chip(label, 'field', field, fieldShown(field))).join('');
    $('card-density').hidden = prefs.layout !== 'card';
    const full = !!(prefs.fields & ~compactFields);
    $('card-density').textContent = full ? 'Đầy đủ' : 'Gọn';
    $('card-density').setAttribute('aria-pressed', full);
    $('scale-down').disabled = prefs.scale === scales[0];
    $('scale-up').disabled = prefs.scale === scales.at(-1);
    list.style.setProperty('--tv-scale', prefs.scale);
    for (const button of $('layouts').querySelectorAll('button')) button.setAttribute('aria-pressed', button.dataset.layout === prefs.layout);
    $('flip-miss').checked = prefs.flipMiss;
    $('hide-known').checked = prefs.hideKnown;
    $('help').hidden = helpDismissed;
    $('speed').value = prefs.speed;
    $('voice').checked = prefs.voice;
    $('voice-mobile').checked = prefs.voice;
    study.classList.toggle('grid-layout', prefs.layout === 'grid');
    study.classList.toggle('card-layout', prefs.layout === 'card');
    $('table-head').hidden = prefs.layout !== 'table';
    study.classList.toggle('show-syn', prefs.preset === 'syn');
    updateAutoControls();
  }

  const isMasked = field => !!(prefs.mask & (1 << field));
  const kanaOnly = word => !/\p{Script=Han}/u.test(word[W]);
  const fieldShown = field => !!(prefs.fields & (1 << field));

  function cell(word, field, cls, open, extra = '') {
    const content = field === R && word[R] === word[W] ? '' : word[field];
    const mask = content && !open && isMasked(field) && (field !== W || !kanaOnly(word));
    return '<span class="cell ' + cls + (mask ? ' mask' : '') + '"' + extra +
      (field === W || field === R || field === SYN ? ' lang="ja"' : '') + '>' + esc(content) + '</span>';
  }

  function wordActions(card = false) {
    const extra = card ? '<button data-word-action="speak" aria-label="Đọc từ" title="Đọc từ">🔊</button>' :
      '';
    const detail = card ? '' : '<button data-word-action="detail" aria-label="Chi tiết" aria-expanded="false" title="Chi tiết">▾</button>';
    return '<span class="word-actions">' + extra + '<button data-word-action="known" aria-label="Đánh thuộc" title="Đánh thuộc">✓</button>' +
      '<button data-word-action="toggle" aria-label="Bật/tắt chưa thuộc" title="Bật/tắt chưa thuộc">✗</button>' +
      detail + '</span>';
  }

  function faceField(word) {
    return [W, R, M].find(field => word[field] && (!isMasked(field) || field === W && kanaOnly(word)));
  }


  const badges = index.map(({ i, exams }) => exams ? '<span class="word-badge exam-badge" title="' + esc(
    [...new Set(words[i][DE].filter(item => item[3] === 'a').map(item => data.exams[item[0]] || item[0]))].join(', ')
  ) + '">đề</span>' : '');
  const missBadge = '<span class="word-badge miss-badge" hidden></span>';
  const actionsHTML = wordActions();
  const cardActionsHTML = wordActions(true);

  function bodyHTML(id) {
    const word = words[id];
    const open = revealed.has(id) || autoReveal === id;
    if (prefs.layout === 'card') {
      return '<div class="card-heading"><div class="card-terms">' + cell(word, W, 'term ja', open) +
        (word[R] !== word[W] && word[R] ? cell(word, R, 'reading ja', open) : '') +
        (word[HV] && fieldShown(HV) ? cell(word, HV, 'hv muted', open) : '') +
        (fieldShown(DE) ? badges[id] : '') + missBadge + '</div>' + cardActionsHTML + '</div>' +
        cell(word, M, 'meaning', open) + detailHTML(id, true, open);
    }
    if (prefs.layout === 'table') {
      return '<span class="term-wrap">' + cell(word, W, 'term ja', open) + badges[id] + missBadge + '</span>' +
        cell(word, R, 'reading ja', open) + cell(word, HV, 'hv muted small', open) +
        cell(word, M, 'meaning', open) + cell(word, SYN, 'syn-col ja', true) + actionsHTML;
    }
    const face = open ? W : faceField(word);
    const front = face === undefined ? '<span class="mask">□□□□</span>' :
      cell(word, face, face === M ? 'meaning' : 'term ja', true);
    return '<span class="grid-front">' + front + missBadge + '</span>' + (open ?
      '<span class="grid-fields">' + cell(word, R, 'reading ja', true) + cell(word, M, 'meaning', true) + '</span>' : '') +
      '<button class="grid-detail" data-word-action="detail" aria-label="Chi tiết" title="Chi tiết">▾</button>';
  }

  function refreshRow(id) {
    const row = rowNodes.get(id);
    if (!row) return;
    const [status, misses] = entry(state, index[id].key);
    row.dataset.state = status;
    row.classList.toggle('focused', id === focusId);
    const badge = row.querySelector('.miss-badge');
    const missLabel = status === 2 && misses >= 2 ? '×' + num(misses) : '';
    if (badge.textContent !== missLabel) {
      badge.textContent = missLabel;
      badge.hidden = !missLabel;
      if (prefs.layout === 'card' && row.parentElement) scheduleMeasure(Number(row.dataset.index), row.parentElement);
    }
    row.querySelector('[data-word-action="detail"]')?.setAttribute('aria-expanded', String(id === detailId));
    row.querySelector('[data-word-action="known"]')?.setAttribute('aria-pressed', String(status === 1));
    row.querySelector('[data-word-action="toggle"]')?.setAttribute('aria-pressed', String(status === 2));
  }

  function refreshBody(id) {
    const row = rowNodes.get(id);
    if (!row) return;
    row.firstElementChild.innerHTML = bodyHTML(id);
    refreshRow(id);
    if (prefs.layout === 'card') scheduleMeasure(Math.floor(Number(row.dataset.index) / columns), row.parentElement);
  }

  function createGroup(n) {
    const group = document.createElement('div');
    group.className = 'virtual-row';
    group.style.transform = 'translateY(' + tops[n] + 'px)';
    const first = n * columns;
    const fragment = document.createDocumentFragment();
    for (let i = first; i < Math.min(first + columns, shown.length); i++) {
      const id = shown[i], row = document.createElement('article');
      row.className = 'word';
      row.dataset.id = id;
      row.dataset.index = i;
      row.innerHTML = '<div class="word-body' + (prefs.layout === 'table' ? ' row-columns' : '') + '">' +
        bodyHTML(id) + '</div>';
      rowNodes.set(id, row);
      refreshRow(id);
      fragment.append(row);
    }
    group.append(fragment);
    groupNodes.set(n, group);
    if (prefs.layout === 'card') {
      group.classList.add('awaiting-height');
      scheduleMeasure(n, group);
    }
    return group;
  }

  function clearRows() {
    rowNodes.clear();
    groupNodes.clear();
    unmeasured.clear();
    renderedRange = [0, 0];
    spacer.replaceChildren();
  }

  function renderWindow(top) {
    const buffer = prefs.layout === 'grid' ? Math.min(viewport * 1.25, Math.max(0,
      (Math.floor(120 / columns) - Math.ceil(viewport / fixedHeight) - 2) * fixedHeight / 2)) : viewport * 1.25;
    const [start, end] = virtualWindowVar(tops, top, viewport, buffer);
    const [oldStart, oldEnd] = renderedRange;
    if (start === oldStart && end === oldEnd) return;
    for (const [n, group] of groupNodes) {
      if (n >= start && n < end) continue;
      for (const row of group.children) rowNodes.delete(Number(row.dataset.id));
      group.remove();
      groupNodes.delete(n);
      unmeasured.delete(n);
    }
    const before = document.createDocumentFragment(), after = document.createDocumentFragment();
    for (let n = start; n < Math.min(end, oldStart); n++) before.append(createGroup(n));
    for (let n = Math.max(start, oldEnd); n < end; n++) after.append(createGroup(n));
    spacer.prepend(before);
    spacer.append(after);
    renderedRange = [start, end];
  }

  function updateRail(top, first) {
    const fast = $('fast');
    const travel = Math.max(0, railHeight - 30);
    const y = maxScroll ? Math.round(top / maxScroll * travel) : 0;
    $('fast-thumb').style.transform = 'translateY(' + y + 'px)';
    const value = String(shown.length ? first + 1 : 1);
    if (fast.getAttribute('aria-valuenow') !== value) fast.setAttribute('aria-valuenow', value);
  }

  function requestFrame() {
    if (!frame) frame = requestAnimationFrame(updateFrame);
  }

  function scheduleMeasure(n, group) {
    unmeasured.set(n, group);
    requestFrame();
  }

  function measureRows() {
    if (!unmeasured.size) return;
    let changed = false;
    const top = list.scrollTop, anchor = focusRow;
    const inset = anchor < 0 ? 0 : Math.max(0, top + lineY - tops[anchor]);
    for (const [n, group] of unmeasured) {
      const measured = group.offsetHeight;
      if (measured && measured !== heights[n]) {
        heights[n] = measured;
        changed = true;
      }
    }
    for (const group of unmeasured.values()) group.classList.remove('awaiting-height');
    unmeasured.clear();
    if (!changed) return;
    tops = makeTops(heights);
    sizeSpacer();
    for (const [n, group] of groupNodes) group.style.transform = 'translateY(' + tops[n] + 'px)';
    if (anchor >= 0) {
      scrollToLine(anchor, tops[anchor] + Math.min(inset, heights[anchor] - 1));
      if (running) autoTop = list.scrollTop;
    }
    renderScroll(false);
  }

  function updateFrame(now) {
    frame = 0;
    if (tnActive) return;
    if (running) advance(now);
    renderScroll();
    measureRows();
    if (running) {
      if (focusRow === heights.length - 1) endTime ??= now;
      else endTime = undefined;
      if (endTime !== undefined && now - endTime >= prefs.speed * 1000) stopAuto();
      else requestFrame();
    }
  }

  function renderScroll(track = true) {
    if (tnActive) return;
    const top = list.scrollTop;
    if (keyboardLine?.top !== top) keyboardLine = undefined;
    const line = keyboardLine ? keyboardLine.y - top : offset;
    if (line !== lineY) {
      $('reading-line').style.top = line + 'px';
      lineY = line;
    }
    const nextRow = rowAt(tops, top + line);
    const previousRow = focusRow;
    const previousId = focusId;
    focusRow = nextRow;
    focusId = nextRow < 0 ? undefined : shown[Math.min(shown.length - 1, nextRow * columns + gridColumn)];
    const first = firstIndex();
    if (track && nextRow >= 0 && nextRow !== previousRow) {
      const from = previousRow < 0 ? (top === 0 ? 0 : nextRow) : previousRow;
      const now = Date.now();
      let changed = false;
      for (let i = Math.min(from, nextRow) * columns; i < Math.min(shown.length, (Math.max(from, nextRow) + 1) * columns); i++) {
        const id = shown[i];
        if (!state[index[id].key]) changed = setState(id, 3, now) || changed;
      }
      if (changed) {
        updateProgress(first);
        deferSave();
      }
    }
    if (previousId !== focusId) {
      refreshRow(previousId);
      refreshRow(focusId);
    }
    renderWindow(top);
    updateStatus(first);
    updateRail(top, first);
    remember(first);
  }

  const cardText = words.map(word => cardFields.map(([field]) => {
    if (field === DE) return word[DE].length;
    if (field === SRC) return word[SRC].map(([key, n]) => (bookNames.get(key) || key) + ' · ' + n).join(', ').length;
    return field === MX ? word[MX].join('; ').length : word[field]?.length || 0;
  }));

  function estimateCard(id) {
    const word = words[id], scale = prefs.scale;
    const body = Math.max(1, width - 21);
    const lines = (length, available, charWidth) => Math.max(1, Math.ceil(length * charWidth * scale / Math.max(1, available)));
    const heading = word[W].length * 1.35 + (word[R] === word[W] ? 0 : word[R].length) +
      (fieldShown(HV) ? (word[HV]?.length || 0) * .45 : 0);
    let estimate = 23 + Math.max(32, lines(heading + 2, body - 96, 15) * 27 * scale);
    estimate += lines(word[M].length, body, 7.5) * 21 * scale;
    let half = 0;
    for (let i = 1; i < cardFields.length; i++) {
      const [field] = cardFields[i], length = cardText[id][i];
      if (!length || !fieldShown(field)) continue;
      const wide = !compact.matches && field !== USE && field !== DE;
      const available = (wide ? (body - 16) / 2 : body) - (innerWidth < 420 ? 79 : 95) * scale;
      const size = field === DE ? lines(length, available, 112) * 23 * scale :
        lines(length, available, field <= REL ? 15 : 7) * 20 * scale;
      if (!wide || half) {
        estimate += wide ? Math.max(half, size) : half + size;
        half = 0;
      } else half = size;
    }
    return Math.ceil(estimate + half);
  }

  function geometry(reset = false) {
    const grid = prefs.layout === 'grid';
    const oldWidth = width, oldColumns = columns, oldHeight = fixedHeight;
    width = list.clientWidth;
    fixedHeight = Math.ceil((grid ? 76 : phone.matches ? prefs.preset === 'syn' ? 82 : 64 : 40) * prefs.scale);
    columns = grid ? compact.matches && width < 600 ? 4 : Math.max(4, Math.min(9, Math.round(width / 125))) : 1;
    viewport = list.clientHeight;
    const box = list.getBoundingClientRect();
    const desired = Math.round(topbar.getBoundingClientRect().bottom * .65 + (box.top + viewport) * .35 - box.top);
    if (reset || width !== oldWidth || columns !== oldColumns || fixedHeight !== oldHeight) {
      clearRows();
      heights = Array.from({ length: Math.ceil(shown.length / columns) }, (_, n) =>
        prefs.layout === 'card' ? estimateCard(shown[n]) : fixedHeight);
      tops = makeTops(heights);
    }
    const shortLimit = tops[Math.max(0, Math.floor((heights.length - 1) / 2))];
    offset = Math.max(0, Math.min(viewport - 1, desired, tops[heights.length] <= viewport ? shortLimit : Infinity));
    railHeight = box.height;
    list.style.setProperty('--row-height', fixedHeight + 'px');
    list.style.setProperty('--columns', columns);
    $('reading-line').hidden = !shown.length;
    $('fast').setAttribute('aria-valuemax', String(shown.length || 1));
    sizeSpacer();
  }

  function sizeSpacer() {
    const content = tops[heights.length];
    // The last row can reach the reading line even when it is shorter than the viewport.
    const last = heights.length > 1 ? tops[heights.length - 1] + 1 - offset : 0;
    maxScroll = Math.max(0, content - viewport, last);
    spacer.style.height = content + 'px';
    list.style.setProperty('--tail', Math.max(0, maxScroll + viewport - content) + 'px');
    $('fast').hidden = !maxScroll;
  }

  function reflow(first = firstIndex(), reset = false) {
    const inset = focusRow < 0 ? 1 : Math.max(1, list.scrollTop + lineY - tops[focusRow]);
    geometry(reset);
    jumpTo(first, false, inset);
    if (running) autoTop = list.scrollTop;
  }

  function scrollToLine(row, y) {
    list.scrollTop = Math.round(y - offset);
    trackingScroll = list.scrollTop;
    keyboardLine = rowAt(tops, trackingScroll + offset) === row ? undefined : { y, top: trackingScroll };
  }

  function jumpTo(i, track = true, inset = 1) {
    if (!shown.length) {
      renderScroll(false);
      return;
    }
    i = Math.max(0, Math.min(i, shown.length - 1));
    const row = Math.floor(i / columns);
    gridColumn = i % columns;
    scrollToLine(row, tops[row] + Math.min(inset, heights[row] - 1));
    renderScroll(track);
  }

  function rebuild({ preserve = false, initial = false, keepDetail = false, restore = false } = {}) {
    const first = firstIndex(), anchor = focusId;
    remember();
    stopAuto();
    if (!keepDetail) closeDetail();
    revealed.clear();
    listKey = signature();
    shown = queueFor();
    list.dataset.total = shown.length;
    $('jump-number').max = shown.length || 1;
    $('empty').hidden = !!shown.length;
    geometry(true);
    const position = positions[listKey];
    const anchored = initial || restore && position ? -1 : shown.indexOf(anchor);
    const restored = anchored >= 0 ? anchored : position ? shown.findIndex(id => index[id].key === position.key) : -1;
    const i = Math.min(Math.max(0, shown.length - 1), restored >= 0 ? restored : preserve ? first : position?.i || 0);
    focusRow = -1;
    gridColumn = 0;
    list.scrollTop = 0;
    if (shown.length) jumpTo(i, !i && initial && tab === 'all' && !query && location.hash !== '#tn');
    else renderScroll(false);
    $('resume').hidden = !(initial && shown.length && i > 0);
    if (!$('resume').hidden) {
      $('resume-label').textContent = 'Tiếp tục từ #' + num(i + 1) + ' · ' + words[shown[i]][W];
      reflow(i);
    }
    updateAutoControls();
    updateProgress();
  }

  function flip(id) {
    const word = words[id];
    const hasMask = prefs.layout === 'grid' ? maskOptions.some(([field]) => isMasked(field) && word[field]) :
      !!rowNodes.get(id)?.querySelector('.mask');
    const open = revealed.has(id);
    if (!open && !hasMask && prefs.layout !== 'grid') return;
    if (open) revealed.delete(id);
    else revealed.add(id);
    refreshBody(id);
    if (!open && hasMask && prefs.flipMiss && autoReveal !== id && entry(state, index[id].key)[0] !== 2) mark(id, 2);
  }

  function updateDetailMarks() {
    const s = entry(state, index[detailId].key)[0];
    document.querySelector('[data-action="detail-miss"]').setAttribute('aria-pressed', String(s === 2));
    document.querySelector('[data-action="detail-known"]').setAttribute('aria-pressed', String(s === 1));
  }

  function showDetail(id) {
    if (id === undefined || prefs.layout === 'card') return;
    stopAuto();
    if (compact.matches) setSettings(false, false);
    const previous = detailId;
    detailId = id;
    const word = words[id], i = shown.indexOf(id);
    $('detail-title').textContent = word[W];
    $('detail-reading').textContent = [word[R] === word[W] ? '' : word[R], word[HV]].filter(Boolean).join(' · ');
    $('detail-meaning').textContent = word[M];
    $('detail-content').innerHTML = detailHTML(id);
    document.querySelector('[data-action="detail-prev"]').disabled = i <= 0;
    document.querySelector('[data-action="detail-next"]').disabled = i < 0 || i >= shown.length - 1;
    $('detail-panel').hidden = false;
    $('detail-shade').hidden = false;
    $('workspace').classList.add('has-detail');
    updateDetailMarks();
    refreshRow(previous);
    refreshRow(id);
  }

  function closeDetail() {
    if (detailId === undefined) return;
    const previous = detailId;
    detailId = undefined;
    $('detail-panel').hidden = true;
    $('detail-shade').hidden = true;
    $('workspace').classList.remove('has-detail');
    refreshRow(previous);
  }

  function moveDetail(direction) {
    const i = shown.indexOf(detailId) + direction;
    if (i < 0 || i >= shown.length) return;
    const next = shown[i];
    const row = Math.floor(i / columns);
    if (tops[row] < list.scrollTop || tops[row + 1] > list.scrollTop + viewport) jumpTo(i, false);
    showDetail(next);
  }


  function detailHTML(id, card = false, open = true) {
    const word = words[id];
    const fields = card ? cardFields : [...cardFields.slice(0, 6), cardFields[7], cardFields[6]];
    const entries = [];
    for (const [field, label] of fields) {
      if (field === HV || (card && !fieldShown(field)) || !word[field]?.length) continue;
      const ja = field === SYN || field === ANT || field === REL;
      const hidden = card && !open && prefs.preset === 'syn';
      let content;
      if (field === DE) content = examLinks(word[DE], hidden);
      else if (field === SRC) content = word[SRC].map(([key, n]) => esc(bookNames.get(key) || key) + ' · ' + num(n)).join(', ');
      else if (field === MX) content = word[MX].map(esc).join(card ? '; ' : '<br>');
      else content = esc(word[field]);
      const pair = '<dt>' + label + '</dt><dd class="' + (ja ? 'ja ' : '') +
        (field === DE ? 'chips ' : '') + (hidden ? 'mask' : '') + '"' + (ja ? ' lang="ja"' : '') + '>' + content + '</dd>';
      entries.push(card ? '<div class="card-field' + (field === USE || field === DE ? ' card-wide' : '') +
        (field === SRC ? ' card-source' : '') + '">' + pair + '</div>' : pair);
    }
    if (card) return entries.length ? '<dl class="card-details">' + entries.join('') + '</dl>' : '';
    return '<dl>' + entries.join('') + '</dl><button class="btn" data-word-action="speak" aria-label="Đọc từ">🔊 Đọc từ</button>';
  }

  function examLinks(refs, hidden = false) {
    return refs.map(([exam, q, mon, type]) =>
      '<a class="chip' + (type === 'a' ? ' on' : ' exam-other') + '" href="../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/de/' +
      encodeURIComponent(exam) + '/moji/' + encodeURIComponent(q) + '"' + (hidden ? ' tabindex="-1"' : '') +
      '>Đề ' + esc(data.exams[exam] || exam) + ' · 問題' + esc(mon) + '</a>').join('');
  }

  function tnWeight(id) {
    const item = index[id], red = entry(state, item.key)[0] === 2;
    if (tnSource === 'red') return Number(red);
    if (tnSource === 'exam') return Number(!!item.exams);
    if (tnSource === 'books') return Number(item.books.some(key => prefs.books.includes(key)));
    if (!(item.exams || red || item.books.some(key => n2Books.has(key)))) return 0;
    return (item.exams ? 3 : 1) * (red ? 3 : 1);
  }

  function tnDraw() {
    let total = 0;
    const candidates = [];
    for (const [kind] of tnKinds.slice(1)) {
      if (tnMode !== 'mix' && kind !== tnMode) continue;
      for (const [id, answer, wrong] of bank[kind]) {
        const key = kind + '|' + index[id].key;
        if (tnDrawn.has(key)) continue;
        const weight = tnWeight(id);
        if (!weight) continue;
        total += weight;
        candidates.push({ kind, id, key, answer, wrong, total });
      }
    }
    if (!total) return null;
    const target = Math.random() * total;
    const { kind, id, key, answer, wrong } = candidates.find(row => row.total > target);
    const options = [answer, ...wrong];
    for (let i = options.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [options[i], options[j]] = [options[j], options[i]];
    }
    tnDrawn.add(key);
    return { kind, id, key, answer, options, picked: null };
  }

  function tnScale() {
    $('tn').style.setProperty('--tv-scale', prefs.scale);
    $('tn-scale-down').disabled = prefs.scale === scales[0];
    $('tn-scale-up').disabled = prefs.scale === scales.at(-1);
  }

  function tnOptionLabel(question, option) {
    return typeof option === 'number' ? words[option][question.kind === 'nghia' && !tnReverse ? M : W] : option;
  }

  function tnExplanation(question, option) {
    const word = words[question.id];
    if (typeof option === 'number') {
      const choice = words[option];
      return '<span class="ja" lang="ja">' + esc(choice[W]) + (choice[R] && choice[R] !== choice[W] ? ' · ' + esc(choice[R]) : '') + '</span> · ' + esc(choice[M]);
    }
    if (question.kind === 'doc') {
      return option === question.answer ? esc(word[M]) :
        'Cách đọc nhiễu của từ hỏi · ' + esc(word[M]);
    }
    const kana = /^[ぁ-ゖァ-ヺー]+$/.test(option);
    return (kana ? '<span class="ja" lang="ja">' + esc(option) + '</span>' : 'Chưa có cách đọc trong kho') +
      ' · ' + (option === question.answer ? (question.kind === 'dong' ? 'Gần nghĩa với ' : 'Trái nghĩa với ') +
        '<span class="ja" lang="ja">' + esc(word[W]) + '</span> (' + esc(word[M]) + ')' : 'Chưa có nghĩa trong kho');
  }

  function tnRenderAnswer(question) {
    const answered = question.picked !== null;
    const options = $('tn-options').children;
    for (const [i, option] of question.options.entries()) {
      const correct = answered && option === question.answer;
      const wrong = answered && option === question.picked && !correct;
      options[i].classList.toggle('tn-correct', correct);
      options[i].classList.toggle('tn-wrong', wrong);
      options[i].setAttribute('aria-disabled', answered);
      options[i].querySelector('.tn-option-meta').innerHTML = answered ?
        (correct ? '<strong class="ok">✓ Đáp án · </strong>' : wrong ? '<strong class="bad">✗ Đã chọn · </strong>' : '') +
        tnExplanation(question, option) : '';
    }
    $('tn-known').hidden = !answered;
    $('tn-known').disabled = entry(state, index[question.id].key)[0] === 1;
    if (!answered) {
      $('tn-answer').replaceChildren();
      return;
    }
    const word = words[question.id];
    const correct = question.picked === question.answer;
    const ja = question.kind !== 'nghia' || tnReverse;
    const refs = word[DE].filter(ref => ref[3] === 'a');
    $('tn-answer').innerHTML = '<p><strong class="' + (correct ? 'ok">✓ Đúng' : 'bad">✗ Sai') +
      '</strong> · Đáp án: <strong' + (ja ? ' class="ja" lang="ja"' : '') + '>' +
      esc(tnOptionLabel(question, question.answer)) + '</strong></p><p><span class="ja" lang="ja">' +
      [word[W], word[R]].map(esc).join(' · ') + '</span> · ' + [word[HV], word[M]].filter(Boolean).map(esc).join(' · ') + '</p>' +
      (refs.length ? '<div class="chips"><span class="word-badge exam-badge">Đã ra đề</span>' + examLinks(refs) + '</div>' : '');
  }

  function tnRenderStatus(question) {
    const kind = question?.kind ?? tnMode;
    const [done, correct] = tnStats[kind] || Object.values(tnStats).reduce(
      ([done, correct], [n, k]) => [done + n, correct + k], [0, 0]);
    const label = tnKinds.find(([key]) => key === kind)[1];
    $('tn-status').textContent = 'Trắc nghiệm · ' + label + ' · đã làm ' + num(done) +
      ' · đúng ' + num(correct) + ' (' + (done ? Math.round(100 * correct / done) : 0) + '%)';
  }

  function tnRender(focus = true) {
    const question = tnHistory[tnCursor];
    tnRenderStatus(question);
    $('tn-direction').hidden = tnMode !== 'nghia' && question?.kind !== 'nghia';
    $('tn-reverse').setAttribute('aria-pressed', tnReverse);
    $('tn-prev').disabled = tnCursor <= 0;
    $('tn-next').disabled = !question;
    $('tn-card').hidden = !question;
    $('tn-empty').hidden = !!question;
    $('tn-known').hidden = true;
    if (question) {
      const { id, kind, options } = question;
      const word = words[id], vi = kind === 'nghia' && tnReverse;
      const prompt = $('tn-prompt');
      $('tn-card').dataset.kind = kind;
      $('tn-card').dataset.id = id;
      $('tn-instruction').textContent = {
        doc: 'Chọn cách đọc đúng', nghia: vi ? 'Chọn từ tiếng Nhật' : 'Chọn nghĩa tiếng Việt',
        dong: 'Từ gần nghĩa nhất với', trai: 'Từ trái nghĩa với'
      }[kind];
      prompt.lang = vi ? 'vi' : 'ja';
      prompt.textContent = vi ? word[M] : kind === 'doc' ? word[W].trim().replace(/[（(][^()（）]*[）)]$/, '').trim() : word[W];
      const optionLang = kind === 'nghia' && !tnReverse ? 'vi' : 'ja';
      $('tn-options').innerHTML = options.map((option, i) =>
        '<div class="tn-option" role="button" tabindex="0" data-tn-option="' + i + '"><span class="tn-option-num">' +
        (i + 1) + '</span><div><span class="tn-option-label" lang="' + optionLang + '">' +
        esc(tnOptionLabel(question, option)) + '</span><div class="tn-option-meta"></div></div></div>').join('');
      tnRenderAnswer(question);
      if (focus) prompt.focus({ preventScroll: true });
    } else {
      $('tn-empty').textContent = 'Hết câu mới cho dạng và nguồn này trong phiên. Hãy đổi dạng hoặc nguồn.';
    }
    $('tn-scroll').scrollTop = 0;
  }

  function tnMove(direction) {
    const next = tnCursor + direction;
    if (next < 0 || direction > 0 && tnHistory[tnCursor] === null) return;
    if (next === tnHistory.length) tnHistory.push(tnDraw());
    tnCursor = next;
    tnRender();
  }

  function tnSelect(i) {
    const question = tnHistory[tnCursor];
    if (!question || question.picked !== null || i < 0 || i >= question.options.length) return;
    question.picked = question.options[i];
    const correct = question.picked === question.answer;
    tnStats[question.kind][0]++;
    if (correct) tnStats[question.kind][1]++;
    else tnMark(question.id, 2);
    tnSeen.add(question.key);
    save('tn', { d: tnStats, seen: [...tnSeen] });
    tnRenderStatus(question);
    tnRenderAnswer(question);
  }

  function tnMark(id, status) {
    if (!setState(id, status, Date.now())) return;
    tnChangedState = true;
    flush();
    updateProgress();
  }

  function tnFilters() {
    $('tn-kinds').innerHTML = tnKinds.map(([key, label]) => chip(label, 'tn-kind', key, tnMode === key)).join('');
    $('tn-sources').innerHTML = tnSources.map(([key, label]) => chip(label, 'tn-source', key, tnSource === key)).join('');
  }

  function tnRoute() {
    const active = tnReady && location.hash === '#tn';
    if (active === tnActive) return;
    if (active) {
      remember();
      stopAuto();
      closeDetail();
      setSettings(false, false);
      tnActive = true;
      topbar.inert = $('workspace').inert = true;
      $('tn').hidden = false;
      tnScale();
      tnFilters();
      if (tnCursor < 0) tnMove(1);
      else tnRender();
    } else {
      tnActive = false;
      $('tn').hidden = true;
      topbar.inert = $('workspace').inert = false;
      if (tnChangedState && (tab !== 'all' || prefs.hideKnown)) rebuild({ preserve: true });
      else if (tnChangedScale || list.clientWidth !== width || list.clientHeight !== viewport) reflow(firstIndex(), true);
      requestFrame();
      tnChangedState = tnChangedScale = false;
      $('tn-open').focus({ preventScroll: true });
    }
  }

  function tnExit() {
    if (history.state?.n2tvQuiz) history.back();
    else {
      history.replaceState(null, '', location.href.split('#')[0]);
      tnRoute();
    }
  }

  function tnKey(event, key) {
    if (key === 'escape') {
      event.preventDefault();
      tnExit();
    } else if (/^[1-4]$/.test(key)) {
      event.preventDefault();
      tnSelect(Number(key) - 1);
    } else {
      const option = event.target.closest('[data-tn-option]');
      const answered = tnHistory[tnCursor]?.picked != null;
      if ((key === ' ' || key === 'enter' && !answered) && option) {
        event.preventDefault();
        tnSelect(Number(option.dataset.tnOption));
      } else if (key === 'enter' && (option || !event.target.closest('button, a'))) {
        event.preventDefault();
        if (!$('tn-next').disabled) tnMove(1);
      }
    }
  }

  function updateVoice() {
    jaVoice = window.speechSynthesis?.getVoices().find(voice => /^ja(?:[-_]|$)/i.test(voice.lang)) || null;
    study.classList.toggle('has-ja-voice', !!jaVoice);
    if (prefs.layout === 'card' && rowNodes.size) reflow(firstIndex(), true);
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
    const available = prefs.layout !== 'grid' && !!shown.length;
    $('auto-controls').hidden = !available;
    $('quick-miss').hidden = !running;
    $('play').textContent = running ? '⏸' : '▶';
    $('play').setAttribute('aria-label', running ? 'Tạm dừng trượt' : 'Trượt tự động');
    $('voice-option').hidden = !jaVoice;
    $('voice-mobile-option').hidden = !jaVoice;
  }

  function stopAuto(resume = false) {
    if (!running && paused === resume) return;
    running = false;
    paused = resume;
    previousTime = stepTime = endTime = undefined;
    const old = autoReveal;
    autoReveal = undefined;
    refreshBody(old);
    updateAutoControls();
  }

  function toggleAuto() {
    if (running) {
      stopAuto(true);
      return;
    }
    if (!shown.length || prefs.layout === 'grid') return;
    keyboardLine = undefined;
    renderScroll();
    running = true;
    paused = false;
    autoTop = list.scrollTop;
    previousTime = stepTime = endTime = undefined;
    updateAutoControls();
    requestFrame();
  }

  function advance(now) {
    if (previousTime !== undefined) {
      let elapsed = Math.min(100, now - previousTime);
      let y = autoTop + offset;
      const duration = prefs.speed * 1000;
      while (elapsed > 0 && autoTop < maxScroll) {
        const row = rowAt(tops, y);
        const rate = heights[row] / duration;
        const remaining = Math.max(0, Math.min(tops[row + 1] - y, maxScroll - autoTop));
        if (!remaining) break;
        const distance = Math.min(remaining, elapsed * rate);
        elapsed -= distance / rate;
        y += distance;
        autoTop = Math.min(maxScroll, y - offset);
        if (distance < remaining) break;
      }
      list.scrollTop = autoTop;
      trackingScroll = list.scrollTop;
    }
    previousTime = now;
    const next = rowAt(tops, list.scrollTop + offset);
    const id = shown[next];
    if (id !== focusId || stepTime === undefined) {
      stepTime = now;
      const old = autoReveal;
      autoReveal = undefined;
      refreshBody(old);
      if (prefs.voice) speak(id, true);
    } else if (autoReveal === undefined && now - stepTime >= prefs.speed * 600) {
      autoReveal = id;
      refreshBody(id);
    }
  }

  function changeSpeed(speed) {
    if (!speeds.includes(speed)) return;
    prefs.speed = speed;
    $('speed').value = speed;
    save('prefs', prefs);
  }

  list.addEventListener('scroll', () => {
    if (running && list.scrollTop !== trackingScroll) stopAuto(true);
    requestFrame();
  }, { passive: true });
  list.addEventListener('wheel', () => { if (running) stopAuto(true); }, { passive: true });


  list.addEventListener('click', event => {
    if (event.target.closest('a')) return;
    const row = event.target.closest('.word');
    const action = event.target.closest('button')?.dataset.wordAction;
    if (running && !action) {
      stopAuto(true);
      return;
    }
    if (paused && !action) {
      toggleAuto();
      return;
    }
    if (!row) return;
    const id = Number(row.dataset.id);
    if (action === 'detail') showDetail(id);
    else if (action === 'speak') speak(id);
    else if (action) mark(id, action === 'known' ? 1 : 2);
    else flip(id);
  });

  const fast = $('fast'), bubble = $('fast-bubble');
  let drag;
  function fastMove(event) {
    if (drag?.pointer !== event.pointerId) return;
    const ratio = Math.max(0, Math.min(1, (event.clientY - drag.top - 15) / Math.max(1, railHeight - 30)));
    keyboardLine = undefined;
    list.scrollTop = Math.round(ratio * maxScroll);
    renderScroll();
    const i = firstIndex();
    bubble.textContent = '#' + num(i + 1) + ' · ' + words[shown[i]][W];
    bubble.style.top = Math.max(16, Math.min(railHeight - 16, event.clientY - drag.top)) + 'px';
  }
  fast.addEventListener('pointerdown', event => {
    if (event.button !== 0 || !shown.length) return;
    if (running) stopAuto(true);
    drag = { pointer: event.pointerId, top: fast.getBoundingClientRect().top };
    fast.setPointerCapture(event.pointerId);
    bubble.hidden = false;
    fastMove(event);
  });
  fast.addEventListener('pointermove', fastMove);
  fast.addEventListener('lostpointercapture', () => {
    drag = undefined;
    bubble.hidden = true;
  });
  fast.addEventListener('keydown', event => {
    const first = firstIndex();
    const y = list.scrollTop + lineY;
    const next = { Home: 0, End: shown.length - 1, ArrowUp: first - columns, ArrowDown: first + columns,
      PageUp: rowAt(tops, y - viewport) * columns, PageDown: rowAt(tops, y + viewport) * columns };
    if (!(event.key in next)) return;
    event.preventDefault();
    event.stopPropagation();
    stopAuto();
    jumpTo(next[event.key]);
  });

  function setSettings(open, focus = true) {
    if (open) {
      stopAuto();
      closeDetail();
    }
    $('settings').classList.toggle('open', open);
    $('settings-shade').hidden = !open;
    $('settings-toggle').setAttribute('aria-expanded', String(open));
    if (compact.matches && focus) (open ? $('settings-close') : $('settings-toggle')).focus({ preventScroll: true });
  }

  function setSearch(open) {
    topbar.classList.toggle('search-open', open);
    $('search-toggle').setAttribute('aria-expanded', String(open));
    if (open) $('search').focus();
    else {
      $('search').blur();
      if (compact.matches) $('search-toggle').focus();
    }
  }

  function searchNow() {
    const next = $('search').value.trim();
    if (next === query) return;
    query = next;
    rebuild({ restore: !query });
  }


  function clearImportHash() {
    if (location.hash.startsWith('#nhap=')) {
      try { history.replaceState(null, '', location.href.split('#')[0]); }
      catch (error) { location.hash = ''; }
    }
  }

  let modalCleanup = null;
  function modal(title, html, cleanup = null) {
    stopAuto();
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
      save('st', state);
      flush();
      recalcScope();
      rebuild({ preserve: true });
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
      ['X / 2', 'Đánh chưa thuộc'], ['D / 1', 'Đánh thuộc'], ['Enter', 'Mở chi tiết trong Bảng/Lưới'], ['G', 'Nhảy tới số thứ tự'],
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

  function changeList(apply) {
    apply();
    save('prefs', prefs);
    renderControls();
    recalcScope();
    rebuild();
  }

  function applyMasks() {
    stopAuto();
    revealed.clear();
    save('prefs', prefs);
    renderControls();
    reflow(firstIndex(), true);
  }

  function goTop() {
    stopAuto();
    $('resume').hidden = true;
    reflow(0);
  }

  function changeFields(fields) {
    prefs.fields = fields;
    save('prefs', prefs);
    renderControls();
    if (prefs.layout === 'card') reflow(firstIndex(), true);
  }

  function changeScale(direction) {
    const next = scales[scales.indexOf(prefs.scale) + direction];
    if (next === undefined) return;
    prefs.scale = next;
    save('prefs', prefs);
    renderControls();
    if (tnActive) {
      tnChangedScale = true;
      tnScale();
    } else reflow(firstIndex(), true);
  }

  function selectPreset(preset) {
    const match = presets.find(([key]) => key === preset);
    if (!match) return;
    prefs.preset = preset;
    prefs.mask = match[2];
    applyMasks();
  }

  const actions = {
    top: goTop,
    'card-density': () => changeFields(prefs.fields & ~compactFields ? compactFields : allFields),
    'scale-down': () => changeScale(-1),
    'scale-up': () => changeScale(1),
    'tn-open': () => {
      if (!tnReady || tnActive) return;
      history.pushState({ n2tvQuiz: true }, '', '#tn');
      tnRoute();
    },
    'tn-close': tnExit,
    'tn-prev': () => tnMove(-1),
    'tn-next': () => tnMove(1),
    'tn-reverse': () => {
      tnReverse = !tnReverse;
      tnRender(false);
    },
    'tn-known': () => {
      const question = tnHistory[tnCursor];
      if (!question || question.picked === null) return;
      tnMark(question.id, 1);
      $('tn-known').disabled = true;
    },
    auto: toggleAuto,
    'auto-miss': () => mark(focusId, 2),
    'hide-help': () => {
      helpDismissed = true;
      $('help').hidden = true;
      save('help2', true);
    },
    shuffle: () => changeList(() => {
      seed = (seed + 1) >>> 0;
      ranks = randomOrder(seed, words.length);
      save('seed', seed);
    }),
    'detail-close': closeDetail,
    'detail-prev': () => moveDetail(-1),
    'detail-next': () => moveDetail(1),
    'detail-miss': () => mark(detailId, 2),
    'detail-known': () => mark(detailId, 1),
    theme: toggleTheme,
    shortcuts: showKeys,
    'export-link': exportLink,
    copy: copyLink,
    share: () => navigator.share({ title: 'Tiến độ Từ vựng N2', url: $('transfer-link').value }).catch(() => {}),
    backup,
    file: () => $('backup-input').click(),
    print: printWords,
    close: () => dialog.close()
  };

  document.addEventListener('click', event => {
    if (tnActive) {
      const option = event.target.closest('[data-tn-option]');
      if (option) {
        const selection = window.getSelection();
        if (selection.isCollapsed || !option.contains(selection.anchorNode)) tnSelect(Number(option.dataset.tnOption));
        return;
      }
      const { tnKind, tnSource: source } = event.target.closest('button')?.dataset || {};
      if (tnKind && tnKind !== tnMode || source && source !== tnSource) {
        if (tnKind) tnMode = tnKind;
        if (source) tnSource = source;
        tnHistory.length = 0;
        tnCursor = -1;
        tnFilters();
        tnMove(1);
        if (tnHistory[tnCursor] === null)
          document.querySelector(tnKind ? '#tn-kinds .on' : '#tn-sources .on').focus();
      }
    }
    const button = event.target.closest('button');
    if (!button) return;
    const { action, book, filter, mask, preset, layout, field, fields, tab: nextTab, wordAction } = button.dataset;
    if (action) actions[action]?.();
    if (wordAction === 'speak' && button.closest('#detail-panel') && detailId !== undefined) speak(detailId);
    if (nextTab && nextTab !== tab) {
      tab = nextTab;
      save('tab', tab);
      renderControls();
      rebuild();
    }
    if (book) changeList(() => {
      prefs.books = prefs.books.includes(book) ? prefs.books.filter(key => key !== book) : [...prefs.books, book];
    });
    if (filter) changeList(() => { prefs.filters[filter] = !prefs.filters[filter]; });
    if (layout && layout !== prefs.layout) {
      if (layout === 'card') closeDetail();
      prefs.layout = layout;
      applyMasks();
    }
    if (field !== undefined) changeFields(prefs.fields ^ (1 << Number(field)));
    if (fields) changeFields(fields === 'all' ? allFields : 0);
    if (mask !== undefined) {
      prefs.mask ^= 1 << Number(mask);
      prefs.preset = '';
      applyMasks();
    }
    if (preset) selectPreset(preset);
  });

  $('preset-select').replaceChildren(...presets.map(([key, label]) => new Option(key === 'all' ? 'Không che' : label, key)),
    new Option('Tùy chỉnh', ''));
  $('preset-select').lastElementChild.disabled = true;
  $('preset-select').addEventListener('change', event => selectPreset(event.target.value));
  $('order').addEventListener('change', event => changeList(() => {
    prefs[tab === 'review' ? 'reviewOrder' : 'order'] = event.target.value;
  }));
  $('hide-known').addEventListener('change', event => changeList(() => { prefs.hideKnown = event.target.checked; }));
  $('speed').addEventListener('change', event => changeSpeed(Number(event.target.value)));
  $('flip-miss').addEventListener('change', event => { prefs.flipMiss = event.target.checked; save('prefs', prefs); });
  function changeVoice(event) {
    prefs.voice = event.target.checked;
    $('voice').checked = $('voice-mobile').checked = prefs.voice;
    save('prefs', prefs);
    if (prefs.voice && focusId !== undefined) speak(focusId, true);
  }
  $('voice').addEventListener('change', changeVoice);
  $('voice-mobile').addEventListener('change', changeVoice);
  $('jump').addEventListener('submit', event => {
    event.preventDefault();
    const i = $('jump-number').valueAsNumber;
    if (!Number.isInteger(i)) return;
    stopAuto();
    jumpTo(i - 1, false);
    list.focus({ preventScroll: true });
  });
  $('search').addEventListener('input', () => { clearTimeout(searchTimer); searchTimer = setTimeout(searchNow, 150); });
  $('search').addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    event.stopPropagation();
    $('search').value = '';
    searchNow();
    setSearch(false);
  });
  $('search-toggle').addEventListener('click', () => setSearch($('search-toggle').getAttribute('aria-expanded') !== 'true'));
  $('settings-toggle').addEventListener('click', () => setSettings(true));
  $('settings-close').addEventListener('click', () => setSettings(false));
  $('settings-shade').addEventListener('click', () => setSettings(false));
  $('detail-shade').addEventListener('click', closeDetail);
  compact.addEventListener('change', event => {
    if (!event.matches) setSettings(false, false);
    if (detailId !== undefined) $('detail-shade').hidden = !event.matches;
  });
  $('backup-input').addEventListener('change', async event => {
    const input = event.target, file = input.files[0];
    if (!file) return;
    try { offerImport(cleanState(JSON.parse(await file.text()))); }
    catch (error) { modal('Không đọc được file', '<p>File phải chứa tiến độ từ bản sao lưu Từ vựng N2.</p>'); }
    input.value = '';
  });

  document.addEventListener('keydown', event => {
    if (dialog.open || event.altKey || event.ctrlKey || event.metaKey) return;
    const key = event.key.toLowerCase();
    if (tnActive) {
      tnKey(event, key);
      return;
    }
    if (key === 'escape') {
      if (detailId !== undefined) closeDetail();
      else if ($('settings').classList.contains('open')) setSettings(false);
      else if (running) stopAuto(true);
      return;
    }
    if (event.target.closest('input, select, textarea, [contenteditable]')) return;
    if (key === ' ' && (running || paused) && !event.target.closest('#settings, #detail-panel')) {
      event.preventDefault();
      toggleAuto();
      return;
    }
    if (event.target.closest('button, a') && [' ', 'enter'].includes(key)) return;
    if (['j', 'k', 'arrowdown', 'arrowup'].includes(key)) {
      event.preventDefault();
      stopAuto();
      const direction = key === 'j' || key === 'arrowdown' ? 1 : -1;
      const next = Math.max(0, Math.min(Math.ceil(shown.length / columns) - 1, focusRow + direction));
      jumpTo(next * columns + gridColumn);
    } else if ((key === 'arrowleft' || key === 'arrowright') && columns > 1) {
      event.preventDefault();
      gridColumn = Math.min(columns - 1, Math.max(0, gridColumn + (key === 'arrowright' ? 1 : -1)));
      renderScroll(false);
    } else if (key === 'enter') showDetail(focusId);
    else if (key === 'x' || key === '2') mark(focusId, 2);
    else if (key === 'd' || key === '1') mark(focusId, 1);
    else if (key === 'a') toggleAuto();
    else if (key === ' ') {
      event.preventDefault();
      if (focusId !== undefined) flip(focusId);
    } else if (key === '[' || key === ']') {
      changeSpeed(speeds[Math.max(0, Math.min(speeds.length - 1, speeds.indexOf(prefs.speed) + (key === '[' ? -1 : 1)))]);
    } else if (key === '/') {
      event.preventDefault();
      setSearch(true);
    } else if (key === 'g' && !compact.matches) {
      event.preventDefault();
      $('jump-number').focus();
      $('jump-number').select();
    }
  });

  window.addEventListener('pagehide', () => {
    remember();
    flush();
  });
  const resize = new ResizeObserver(() => { if (!tnActive) reflow(); });

  $('workspace').hidden = false;
  renderControls();
  recalcScope();
  rebuild({ initial: true });
  resize.observe(list);
  resize.observe(topbar);
  updateVoice();
  window.speechSynthesis?.addEventListener('voiceschanged', updateVoice);
  $('tn-open').hidden = !tnReady;
  $('tn-unavailable').hidden = tnReady;
  window.addEventListener('hashchange', tnRoute);
  window.addEventListener('hashchange', checkImportHash);
  tnRoute();
  checkImportHash();
})();
