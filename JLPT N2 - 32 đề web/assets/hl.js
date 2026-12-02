/* Tô sáng (highlight) + cho chọn/chép chữ trong lựa chọn — 02/12/2026.
   Phần tử có data-hl="<khóa>" (bài đọc, câu hỏi) tô được: bôi đen chữ → thanh dưới màn hình "Tô vàng/Tô xanh/Tô hồng";
   chạm vào chỗ đã tô → "Xóa tô". Lưu localStorage "n2hl:<khóa>" = [[đầu, cuối, màu], ...] theo vị trí ký tự. */
(function () {
  'use strict';
  var PRE = 'n2hl:';
  var COLORS = [['y', 'Tô vàng'], ['g', 'Tô xanh'], ['p', 'Tô hồng']];
  function load(k) { try { return JSON.parse(localStorage.getItem(PRE + k)) || []; } catch (e) { return []; } }
  function save(k, a) { try { if (a.length) localStorage.setItem(PRE + k, JSON.stringify(a)); else localStorage.removeItem(PRE + k); } catch (e) {} }

  function texts(el) {
    var out = [], w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) { return n.parentElement && n.parentElement.closest('.no-hl, rt') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; }
    });
    var n; while ((n = w.nextNode())) out.push(n);
    return out;
  }
  function unwrap(el) {
    el.querySelectorAll('mark.hl').forEach(function (m) {
      var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); p.removeChild(m);
    });
    el.normalize();
  }
  function apply(el) {
    var k = el && el.getAttribute('data-hl'); if (!k) return;
    unwrap(el);
    var rs = load(k); if (!rs.length) return;
    rs.forEach(function (r) {
      var pos = 0;
      texts(el).forEach(function (t) {
        var len = t.data.length, a = Math.max(r[0], pos), b = Math.min(r[1], pos + len);
        if (a < b) {
          var mid = t; if (a > pos) mid = t.splitText(a - pos);
          if (b < pos + len) mid.splitText(b - a);
          var m = document.createElement('mark'); m.className = 'hl hl-' + (r[2] || 'y');
          mid.parentNode.insertBefore(m, mid); m.appendChild(mid);
        }
        pos += len;
      });
    });
  }
  function offsetOf(el, node, off) {
    var pos = 0, list = texts(el);
    if (node.nodeType !== 3) { // vị trí giữa các phần tử con
      var r = document.createRange(); r.setStart(node, off); r.collapse(true);
      for (var i = 0; i < list.length; i++) {
        var tr = document.createRange(); tr.selectNodeContents(list[i]);
        if (r.compareBoundaryPoints(Range.START_TO_START, tr) <= 0) return pos;
        pos += list[i].data.length;
      }
      return pos;
    }
    for (var j = 0; j < list.length; j++) { if (list[j] === node) return pos + off; pos += list[j].data.length; }
    return -1;
  }
  function hostOf(n) { var e = n && (n.nodeType === 1 ? n : n.parentElement); return e && e.closest('[data-hl]'); }

  /* thanh công cụ */
  var bar = document.createElement('div'); bar.className = 'hlbar no-print'; bar.hidden = true;
  var pending = null; // {el, a, b} hoặc {el, del:[idx]}
  function show(kind) {
    bar.textContent = '';
    if (kind === 'add') COLORS.forEach(function (c) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'hlbtn hl-' + c[0]; b.textContent = '🖍 ' + c[1];
      b.addEventListener('mousedown', function (e) { e.preventDefault(); });
      b.addEventListener('click', function () { addHl(c[0]); }); bar.appendChild(b);
    });
    else {
      var d = document.createElement('button'); d.type = 'button'; d.className = 'hlbtn'; d.textContent = '✕ Xóa tô chỗ này';
      d.addEventListener('click', delHl); bar.appendChild(d);
    }
    var x = document.createElement('button'); x.type = 'button'; x.className = 'hlbtn ghost'; x.textContent = 'Đóng';
    x.addEventListener('click', hide); bar.appendChild(x);
    bar.hidden = false;
  }
  function hide() { bar.hidden = true; pending = null; }
  function addHl(color) {
    if (!pending || pending.del) return hide();
    var k = pending.el.getAttribute('data-hl'), rs = load(k).filter(function (r) { return r[1] <= pending.a || r[0] >= pending.b; });
    rs.push([pending.a, pending.b, color]); rs.sort(function (x, y) { return x[0] - y[0]; });
    save(k, rs); apply(pending.el);
    var s = window.getSelection(); if (s) s.removeAllRanges();
    hide();
  }
  function delHl() {
    if (!pending || !pending.del) return hide();
    var k = pending.el.getAttribute('data-hl'), at = pending.at;
    save(k, load(k).filter(function (r) { return !(r[0] <= at && at < r[1]); }));
    apply(pending.el); hide();
  }
  var timer = null;
  document.addEventListener('selectionchange', function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      var s = window.getSelection();
      if (!s || s.isCollapsed || !s.rangeCount) { if (pending && !pending.del) hide(); return; }
      var r = s.getRangeAt(0), el = hostOf(r.startContainer);
      if (!el || hostOf(r.endContainer) !== el) { if (pending && !pending.del) hide(); return; }
      var a = offsetOf(el, r.startContainer, r.startOffset), b = offsetOf(el, r.endContainer, r.endOffset);
      if (a < 0 || b <= a) return;
      pending = { el: el, a: a, b: b }; show('add');
    }, 250);
  });
  document.addEventListener('click', function (e) {
    var m = e.target.closest && e.target.closest('mark.hl'); if (!m) return;
    var s = window.getSelection(); if (s && !s.isCollapsed) return;
    var el = hostOf(m); if (!el) return;
    var first = null; texts(m).some(function (t) { first = t; return true; });
    if (!first) return;
    pending = { el: el, del: true, at: offsetOf(el, first, 0) }; show('del');
  });

  /* lựa chọn dạng div role=button: bôi đen chữ thì không tính là bấm chọn; Enter/Space để chọn bằng bàn phím */
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[role="button"]'); if (!b) return;
    var s = window.getSelection();
    if (s && !s.isCollapsed && s.toString().trim() && b.contains(s.anchorNode)) { e.stopPropagation(); e.preventDefault(); }
  }, true);
  document.addEventListener('keydown', function (e) {
    var b = e.target; if (!b || !b.matches || !b.matches('[role="button"]') || b.getAttribute('aria-disabled') === 'true') return;
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); b.click(); }
  }, true);

  /* tự tô lại khi phần tử data-hl mới được vẽ */
  function scan(root) {
    if (root.nodeType !== 1) return;
    if (root.hasAttribute('data-hl')) apply(root);
    root.querySelectorAll('[data-hl]').forEach(apply);
  }
  function start() {
    document.body.appendChild(bar);
    new MutationObserver(function (ms) {
      ms.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.nodeType === 1 && !(n.matches && n.matches('mark.hl'))) scan(n); }); });
    }).observe(document.body, { childList: true, subtree: true });
    scan(document.body);
  }
  if (document.body) start(); else document.addEventListener('DOMContentLoaded', start);
  window.N2HL = { apply: apply };
})();
