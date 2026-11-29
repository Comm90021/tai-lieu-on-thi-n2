(() => {
  'use strict';

  const [W, R, HV, M, SYN, ANT, REL, USE, MX, SRC, DE] = Array.from({ length: 11 }, (_, i) => i);
  const wordKey = word => word[W] + '|' + word[R];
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

  window.N2TVCORE = { wordKey, normalize, indexWords, randomOrder, queue, dayKey, plan, pack, unpack, merge, cleanState, virtualWindow };

  if (typeof document === 'undefined' || !document.getElementById('workspace')) return;

  const $ = id => document.getElementById(id);
  const data = window.N2TV;
  if (!data || !Array.isArray(data.words)) {
    $('missing').hidden = false;
    return;
  }
  const words = data.words;
  const index = indexWords(words);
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
  const prefs = Object.assign({
    books: allBooks, filters: {}, order: 'exam', reviewOrder: 'old', mask: 12, preset: 'meaning',
    flipMiss: true, layout: 'table', speed: 2, voice: false, hideKnown: false
  }, load('prefs', {}));
  const prefsVersion = load('prefsVersion', 0);
  const oldDefault = prefsVersion < 2 && [...prefs.books].sort().join(',') === 'DE,M2,T25';
  if (oldDefault) prefs.books = allBooks;
  if (oldDefault || 'size' in prefs) {
    delete prefs.size;
    save('prefs', prefs);
  }
  if (prefsVersion < 2) save('prefsVersion', 2);
  save('blk', null);
  save('undo', null);

  let seed = load('seed', 20261129), ranks = randomOrder(seed, words.length);
  let log = load('log', {}), positions = load('pos', {});
  const savedTab = load('tab', 'all');
  let tab = ['review', 'unread'].includes(savedTab) ? savedTab : 'all';
  let query = '', searchTimer, noticeTimer, persistTimer, listKey, progressDirty = false, positionDirty = false;
  let helpDismissed = load('help2', false);
  let shown = [], scoped = [], count = [0, 0, 0, 0], scopeIds = new Set();
  let height = 40, columns = 1, viewport = 0, offset = 0, railHeight = 0, maxScroll = 0;
  let focusRow = -1, focusId, keyboardLine, lineY = -1, gridColumn = 0, detailId, frame = 0, renderedRange = [0, 0];
  let running = false, paused = false, autoReveal, stepTime, previousTime, autoTop, endTime;
  let jaVoice = null, trackingScroll = 0;
  const revealed = new Set(), rowNodes = new Map(), groupNodes = new Map();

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

  function firstIndex(top = list.scrollTop) {
    return Math.min(Math.max(0, shown.length - 1), Math.floor(top / height) * columns);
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
    for (const button of $('layouts').querySelectorAll('button')) button.setAttribute('aria-pressed', button.dataset.layout === prefs.layout);
    $('flip-miss').checked = prefs.flipMiss;
    $('hide-known').checked = prefs.hideKnown;
    $('help').hidden = helpDismissed;
    $('speed').value = prefs.speed;
    $('voice').checked = prefs.voice;
    $('voice-mobile').checked = prefs.voice;
    study.classList.toggle('grid-layout', prefs.layout === 'grid');
    $('table-head').hidden = prefs.layout === 'grid';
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


  const badges = index.map(({ i, exams }) => exams ? '<span class="word-badge exam-badge" title="' + esc(
    [...new Set(words[i][DE].filter(item => item[3] === 'a').map(item => data.exams[item[0]] || item[0]))].join(', ')
  ) + '">đề</span>' : '');
  const missBadge = '<span class="word-badge miss-badge" hidden></span>';
  const actionsHTML = wordActions();

  function bodyHTML(id) {
    const word = words[id];
    const open = revealed.has(id) || autoReveal === id;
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
    badge.hidden = status !== 2 || misses < 2;
    if (!badge.hidden) badge.textContent = '×' + num(misses);
    row.querySelector('[data-word-action="detail"]').setAttribute('aria-expanded', String(id === detailId));
    row.querySelector('[data-word-action="known"]')?.setAttribute('aria-pressed', String(status === 1));
    row.querySelector('[data-word-action="toggle"]')?.setAttribute('aria-pressed', String(status === 2));
  }

  function refreshBody(id) {
    const row = rowNodes.get(id);
    if (!row) return;
    row.firstElementChild.innerHTML = bodyHTML(id);
    refreshRow(id);
  }

  function createGroup(n) {
    const group = document.createElement('div');
    group.className = 'virtual-row';
    group.style.transform = 'translateY(' + n * height + 'px)';
    const first = n * columns;
    const fragment = document.createDocumentFragment();
    for (let i = first; i < Math.min(first + columns, shown.length); i++) {
      const id = shown[i], row = document.createElement('article');
      row.className = 'word swipe';
      row.dataset.id = id;
      row.dataset.index = i;
      row.innerHTML = '<div class="word-body' + (prefs.layout === 'table' ? ' row-columns' : '') + '">' +
        bodyHTML(id) + '</div><span class="swipe-feedback" aria-hidden="true"></span>';
      rowNodes.set(id, row);
      refreshRow(id);
      fragment.append(row);
    }
    group.append(fragment);
    groupNodes.set(n, group);
    return group;
  }

  function clearRows() {
    rowNodes.clear();
    groupNodes.clear();
    renderedRange = [0, 0];
    spacer.replaceChildren();
  }

  function renderWindow(top) {
    const total = Math.ceil(shown.length / columns);
    const buffer = columns === 1 ? 30 : Math.max(1, Math.floor((120 / columns - Math.ceil(viewport / height) - 1) / 2));
    const [start, end] = virtualWindow(top, height, viewport, total, buffer);
    const [oldStart, oldEnd] = renderedRange;
    if (start === oldStart && end === oldEnd) return;
    for (const [n, group] of groupNodes) {
      if (n >= start && n < end) continue;
      for (const row of group.children) rowNodes.delete(Number(row.dataset.id));
      group.remove();
      groupNodes.delete(n);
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

  function updateFrame(now) {
    frame = 0;
    if (running) advance(now);
    renderScroll();
    if (running) {
      if (autoTop >= maxScroll) endTime ??= now;
      else endTime = undefined;
      if (endTime !== undefined && now - endTime >= prefs.speed * 1000) stopAuto();
      else requestFrame();
    }
  }

  function renderScroll(track = true) {
    const top = list.scrollTop;
    const first = firstIndex(top);
    if (keyboardLine?.top !== top) keyboardLine = undefined;
    const line = keyboardLine ? Math.round(keyboardLine.row * height - top + height / 2) : offset;
    if (line !== lineY) {
      $('reading-line').style.top = line + 'px';
      lineY = line;
    }
    const nextRow = shown.length ? Math.min(Math.ceil(shown.length / columns) - 1, Math.floor((top + line) / height)) : -1;
    const previousRow = focusRow;
    const previousId = focusId;
    focusRow = nextRow;
    focusId = nextRow < 0 ? undefined : shown[Math.min(shown.length - 1, nextRow * columns + gridColumn)];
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

  function geometry() {
    const grid = prefs.layout === 'grid';
    const width = list.clientWidth;
    height = grid ? 76 : phone.matches ? prefs.preset === 'syn' ? 82 : 64 : 40;
    columns = grid ? compact.matches && width < 600 ? 4 : Math.max(4, Math.min(9, Math.round(width / 125))) : 1;
    viewport = list.clientHeight;
    const box = list.getBoundingClientRect();
    const top = box.top;
    const barBottom = topbar.getBoundingClientRect().bottom;
    const totalRows = Math.ceil(shown.length / columns);
    const content = totalRows * height;
    const desired = Math.round(barBottom + (top + viewport - barBottom) * .35 - top);
    const shortLimit = Math.floor((totalRows - 1) / 2) * height;
    offset = Math.max(0, Math.min(viewport - 1, desired, content <= viewport ? shortLimit : Infinity));
    railHeight = box.height;
    // A short tail lets the final word reach the reading line.
    const tail = totalRows > 1 ? Math.max(0, viewport - offset - height) : 0;
    const total = content + tail;
    maxScroll = Math.max(0, total - viewport);
    spacer.style.height = content + 'px';
    list.style.setProperty('--tail', tail + 'px');
    list.style.setProperty('--row-height', height + 'px');
    list.style.setProperty('--columns', columns);
    $('reading-line').hidden = !shown.length;
    $('fast').hidden = !maxScroll;
    $('fast').setAttribute('aria-valuemax', String(shown.length || 1));
  }

  function reflow(first = firstIndex()) {
    const oldHeight = height, oldColumns = columns;
    keyboardLine = undefined;
    geometry();
    if (oldHeight !== height || oldColumns !== columns) {
      clearRows();
      jumpTo(first, 'top', false);
    } else {
      renderScroll(false);
    }
  }

  function jumpTo(i, align = 'top', track = true) {
    if (!shown.length) return;
    const row = Math.floor(Math.max(0, Math.min(i, shown.length - 1)) / columns);
    const destination = row * height - (align === 'line' ? offset : 0);
    const oldFocus = focusId;
    if (align !== 'line' || !track) focusRow = -1;
    list.scrollTop = destination;
    trackingScroll = list.scrollTop;
    keyboardLine = align === 'line' && track && destination < 0 ? { row, top: trackingScroll } : undefined;
    renderScroll(track);
    refreshRow(oldFocus);
  }

  function rebuild({ preserve = false, initial = false, keepDetail = false } = {}) {
    const first = firstIndex(), anchor = shown[first];
    if (!preserve) remember();
    stopAuto();
    if (!keepDetail) closeDetail();
    revealed.clear();
    listKey = signature();
    shown = queueFor();
    list.dataset.total = shown.length;
    $('jump-number').max = shown.length || 1;
    $('empty').hidden = !!shown.length;
    clearRows();
    geometry();
    const position = positions[listKey];
    const restored = preserve ? shown.indexOf(anchor) : position ? shown.findIndex(id => index[id].key === position.key) : -1;
    const i = Math.min(Math.max(0, shown.length - 1), restored >= 0 ? restored : preserve ? first : position?.i || 0);
    focusRow = -1;
    gridColumn = 0;
    list.scrollTop = 0;
    if (shown.length) jumpTo(i, 'top', !i && initial && tab === 'all' && !query);
    else renderScroll(false);
    $('resume').hidden = !(initial && shown.length && i > 0);
    if (!$('resume').hidden) {
      $('resume-label').textContent = 'Tiếp tục từ #' + num(i + 1) + ' · ' + words[shown[i]][W];
      reflow(i);
      jumpTo(i, 'top', false);
    }
    updateAutoControls();
    updateProgress();
  }

  function flip(id) {
    const word = words[id];
    const hasMask = maskOptions.some(([field]) => isMasked(field) && word[field] &&
      !(field === R && word[R] === word[W]) && !(field === W && kanaOnly(word)));
    if (prefs.layout === 'table' && !hasMask) {
      mark(id, 2);
      return;
    }
    const open = revealed.has(id);
    if (open) revealed.delete(id);
    else revealed.add(id);
    refreshBody(id);
    if (!open && prefs.flipMiss && autoReveal !== id && entry(state, index[id].key)[0] !== 2) mark(id, 2);
  }

  function updateDetailMarks() {
    const s = entry(state, index[detailId].key)[0];
    document.querySelector('[data-action="detail-miss"]').setAttribute('aria-pressed', String(s === 2));
    document.querySelector('[data-action="detail-known"]').setAttribute('aria-pressed', String(s === 1));
  }

  function showDetail(id) {
    if (id === undefined) return;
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
    const top = Math.floor(i / columns) * height;
    if (top < list.scrollTop || top + height > list.scrollTop + viewport) jumpTo(i, 'line', false);
    showDetail(next);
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
    const available = prefs.layout === 'table' && !!shown.length;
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
    if (!shown.length || prefs.layout !== 'table' || (maxScroll > 0 && list.scrollTop >= maxScroll)) return;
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
      const elapsed = Math.min(50, now - previousTime);
      autoTop = Math.min(maxScroll, autoTop + elapsed * height / (prefs.speed * 1000));
      list.scrollTop = autoTop;
      trackingScroll = list.scrollTop;
    }
    previousTime = now;
    const next = Math.min(shown.length - 1, Math.floor((list.scrollTop + offset) / height));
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

  let swipe, suppressClickUntil = 0;
  list.addEventListener('pointerdown', event => {
    if (event.pointerType === 'mouse' || event.target.closest('button')) return;
    const row = event.target.closest('.word');
    if (row) swipe = { row, pointer: event.pointerId, x: event.clientX, y: event.clientY, active: false };
  });
  list.addEventListener('pointermove', event => {
    if (!swipe || event.pointerId !== swipe.pointer) return;
    const dx = event.clientX - swipe.x, dy = event.clientY - swipe.y;
    if (!swipe.active && (Math.abs(dx) <= 10 || Math.abs(dx) <= Math.abs(dy))) {
      if (running && Math.abs(dy) > 10) stopAuto(true);
      return;
    }
    swipe.active = true;
    swipe.row.dataset.swipe = dx < 0 ? 'miss' : 'known';
    swipe.row.lastElementChild.textContent = dx < 0 ? '✗' : '✓';
    swipe.row.firstElementChild.style.transform = 'translateX(' + Math.max(-85, Math.min(85, dx)) + 'px)';
  });
  function endSwipe(event) {
    if (!swipe || event.pointerId !== swipe.pointer) return;
    const { row, active, x } = swipe;
    const dx = event.clientX - x;
    delete row.dataset.swipe;
    row.firstElementChild.style.transform = '';
    swipe = undefined;
    if (!active || event.type === 'pointercancel') return;
    suppressClickUntil = performance.now() + 300;
    if (Math.abs(dx) >= Math.min(70, row.offsetWidth * .25)) {
      if (running) stopAuto(true);
      mark(Number(row.dataset.id), dx < 0 ? 2 : 1);
      try { navigator.vibrate?.(10); } catch (error) {}
    }
  }
  list.addEventListener('pointerup', endSwipe);
  list.addEventListener('pointercancel', endSwipe);
  list.addEventListener('click', event => {
    if (performance.now() < suppressClickUntil) return;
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
    else if (action) mark(id, action === 'known' ? 1 : 2);
    else flip(id);
  });

  const fast = $('fast'), bubble = $('fast-bubble');
  let drag;
  function fastMove(event) {
    if (drag?.pointer !== event.pointerId) return;
    const ratio = Math.max(0, Math.min(1, (event.clientY - drag.top - 15) / Math.max(1, railHeight - 30)));
    const i = Math.round(ratio * (shown.length - 1));
    jumpTo(i, 'top', false);
    bubble.textContent = '#' + num(i + 1) + ' · ' + words[shown[i]][W];
    bubble.style.top = Math.max(16, Math.min(railHeight - 16, event.clientY - drag.top)) + 'px';
  }
  fast.addEventListener('pointerdown', event => {
    if (event.button !== 0) return;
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
    const next = { Home: 0, End: shown.length - 1, ArrowUp: first - columns, ArrowDown: first + columns,
      PageUp: first - Math.floor(viewport / height) * columns, PageDown: first + Math.floor(viewport / height) * columns };
    if (!(event.key in next)) return;
    event.preventDefault();
    event.stopPropagation();
    stopAuto();
    jumpTo(next[event.key], 'top', false);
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
    rebuild();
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
      ['X / 2', 'Đánh chưa thuộc'], ['D / 1', 'Đánh thuộc'], ['Enter', 'Mở chi tiết'], ['G', 'Nhảy tới số thứ tự'],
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
    reflow();
    for (const id of rowNodes.keys()) refreshBody(id);
  }

  function goTop() {
    stopAuto();
    $('resume').hidden = true;
    reflow(0);
    jumpTo(0, 'top', false);
  }

  const actions = {
    top: goTop,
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
    const button = event.target.closest('button');
    if (!button) return;
    const { action, book, filter, mask, preset, layout, tab: nextTab, wordAction } = button.dataset;
    if (action) actions[action]?.();
    if (wordAction === 'speak' && detailId !== undefined) speak(detailId);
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
      prefs.layout = layout;
      applyMasks();
    }
    if (mask !== undefined) {
      prefs.mask ^= 1 << Number(mask);
      prefs.preset = '';
      applyMasks();
    }
    if (preset) {
      prefs.preset = preset;
      prefs.mask = presets.find(([key]) => key === preset)[2];
      applyMasks();
    }
  });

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
    jumpTo(i - 1, 'top', false);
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
      jumpTo(next * columns + gridColumn, 'line');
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
  const resize = new ResizeObserver(() => reflow());

  $('workspace').hidden = false;
  renderControls();
  recalcScope();
  rebuild({ initial: true });
  resize.observe(list);
  resize.observe(topbar);
  updateVoice();
  window.speechSynthesis?.addEventListener('voiceschanged', updateVoice);
  window.addEventListener('hashchange', checkImportHash);
  checkImportHash();
})();
