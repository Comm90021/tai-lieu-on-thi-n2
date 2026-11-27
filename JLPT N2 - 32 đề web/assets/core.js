/* Tiện ích dùng chung cho trang JLPT N2. */
(function () {
  'use strict';
  const app = document.getElementById('app');
  const query = new URLSearchParams(location.search);
  const PRINT = query.get('print') === '1';
  const DEMO = query.get('demo') || '';
  const D = window.N2DATA;
  const N = window.N2NGHE;
  const IDX = D.__index;
  const DD = D.__dudoan?.exams || [];
  const EXAM = Object.fromEntries([...IDX.exams, ...DD].map(e => [e.id, e]));
  const SEC_KEYS = ['moji', 'bunpou', 'dokkai'];
  const SEC_OF_MONDAI = n => n <= 6 ? 'moji' : n <= 9 ? 'bunpou' : 'dokkai';
  const CIRC = ['', '①', '②', '③', '④', '⑤'];

  function storage(prefix) {
    const memory = new Map();
    return {
      get(k, fallback = null) {
        if (memory.has(k)) return memory.get(k) ?? fallback;
        if (!DEMO) try { return localStorage.getItem(prefix + k) ?? fallback; } catch (_) {}
        return fallback;
      },
      set(k, v) {
        memory.set(k, String(v));
        if (!DEMO) try { localStorage.setItem(prefix + k, v); memory.delete(k); } catch (_) {}
      },
      del(k) {
        memory.set(k, null);
        if (!DEMO) try { localStorage.removeItem(prefix + k); memory.delete(k); } catch (_) {}
      },
      keys(pre) {
        const keys = new Set();
        if (!DEMO) try {
          for (let i = 0; i < localStorage.length; i++) {
            const k = localStorage.key(i);
            if (k?.startsWith(prefix + pre)) keys.add(k.slice(prefix.length));
          }
        } catch (_) {}
        for (const [k, v] of memory) if (k.startsWith(pre)) {
          if (v === null) keys.delete(k);
          else keys.add(k);
        }
        return [...keys].map(key => key.slice(pre.length));
      },
      json(k, fallback = null) {
        try { return JSON.parse(this.get(k)) ?? fallback; } catch (_) { return fallback; }
      }
    };
  }

  const store = storage('n2de:');
  const ngheStore = storage('n2nghe:');
  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  function h(tag, attrs, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'html') e.innerHTML = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const c of kids.flat(Infinity)) {
      if (c != null && c !== false) e.append(c.nodeType ? c : String(c));
    }
    return e;
  }

  const loading = new Map();
  function load(part, id) {
    const ns = part === 'nghe' ? N : D;
    if (!/^(n2-\d{4}-\d{2}|du-doan-[a-z0-9-]+)$/.test(id)) return Promise.reject(new Error('Mã đề không hợp lệ'));
    if (ns[id]) return Promise.resolve(ns[id]);
    const src = 'data/' + (part === 'nghe' ? 'nghe/' : '') + id + '.js';
    if (!loading.has(src)) loading.set(src, new Promise((resolve, reject) => {
      const script = h('script', { src });
      script.onload = () => ns[id] ? resolve(ns[id]) : reject(new Error('Thiếu dữ liệu ' + id));
      script.onerror = () => reject(new Error('Không tải được ' + src));
      document.head.append(script);
    }).catch(error => { loading.delete(src); throw error; }));
    return loading.get(src);
  }

  function daysTo(now) {
    const date = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    return (Date.UTC(2026, 11, 6) - date) / 86400000;
  }
  const listenTotal = e => Object.values(e?.counts || {}).reduce((a, b) => a + b, 0);
  function examTabs(id, active) {
    const e = EXAM[id], n = N.__index.exams.find(x => x.id === id);
    const tabs = SEC_KEYS.map(key => ({ key, ...IDX.sec[key], count: e?.counts[key] }));
    tabs.push({ key: 'choukai', ja: '聴解', vi: 'Nghe', count: listenTotal(n) });
    return h('nav', { class: 'sectabs', 'aria-label': 'Các phần của đề' }, tabs.map(t =>
      h('a', { class: 'sectab' + (t.key === active ? ' on' : ''), href: '#/de/' + id + '/' + t.key,
        'aria-current': t.key === active ? 'page' : null },
      h('span', { class: 'ja' }, t.ja), h('span', { class: 'muted small' }, t.vi + ' · ' + (t.count || 0) + ' câu'))));
  }

  const initialTheme = PRINT ? 'light' : store.get('theme') || ngheStore.get('theme');
  if (initialTheme === 'light' || initialTheme === 'dark') document.documentElement.dataset.theme = initialTheme;
  window.N2APP = { app, PRINT, DEMO, D, N, IDX, DD, EXAM, SEC_KEYS, SEC_OF_MONDAI, CIRC, h, esc, store, ngheStore, load, daysTo, listenTotal, examTabs };
})();
