/* Luyện nghe N2. */
(function () {
  "use strict";
  var EXAM_DATE = [2026, 12, 6]; // năm, tháng (1–12), ngày
  var CIRC = ["①", "②", "③", "④", "⑤"];

  function applyAnswer(prev, sel, correct, now) {
    prev = prev || {};
    var w = !!prev.w, s = prev.s || 0;
    if (!correct) { w = true; s = 0; }
    else if (w) { s += 1; if (s >= 2) { w = false; s = 0; } }
    const lastWrong = correct ? prev.lastWrong ?? (prev.ok === false ? prev.sel : null) : sel;
    return { sel: sel, ok: !!correct, n: (prev.n || 0) + 1, t: now, w: w, s: s, lastWrong };
  }
  function parseItemId(id) {
    var m = /^(.*)-m(\d)-(.+)$/.exec(id);
    return m ? { ex: m[1], n: +m[2], no: m[3] } : null;
  }
  function scoreExam(exam, picks) {
    var res = { per: [], total: 0, max: 0, wrong: [], blank: 0 };
    exam.mondai.forEach(function (m) {
      var r = { n: m.n, kind: m.kind, ok: 0, max: 0 };
      m.items.forEach(function (it) {
        r.max++;
        var p = picks[it.id];
        if (p == null) { res.blank++; res.wrong.push({ m: m, it: it, sel: null }); }
        else if (p === it.answer) r.ok++;
        else res.wrong.push({ m: m, it: it, sel: p });
      });
      res.total += r.ok; res.max += r.max; res.per.push(r);
    });
    return res;
  }
  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  function daysTo(now) {
    var t = new Date(EXAM_DATE[0], EXAM_DATE[1] - 1, EXAM_DATE[2]);
    var s = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    return Math.round((t - s) / 86400000);
  }
  function spClass(sp) {
    var c = (sp || "").charAt(0);
    return c === "男" ? "m" : c === "女" ? "f" : c === "ナ" ? "n" : "o";
  }
  function scaled60(ok, max) { return max ? Math.round(ok / max * 60) : 0; }
  function roundScore(exam, picks) {
    var res = { ok: 0, done: 0, max: 0, sc: 0, per: [] };
    exam.mondai.forEach(function (m) {
      var r = { n: m.n, kind: m.kind, ok: 0, done: 0, max: 0 };
      m.items.forEach(function (it) {
        r.max++;
        var p = picks[it.id];
        if (p != null) { r.done++; if (p === it.answer) r.ok++; }
      });
      res.ok += r.ok; res.done += r.done; res.max += r.max; res.per.push(r);
    });
    res.sc = scaled60(res.ok, res.max);
    return res;
  }
  var PURE = { applyAnswer: applyAnswer, parseItemId: parseItemId, scoreExam: scoreExam, daysTo: daysTo, spClass: spClass, shuffle: shuffle, scaled60: scaled60, roundScore: roundScore };
  if (typeof module !== "undefined" && module.exports) { module.exports = PURE; return; }
  const A = window.N2APP;
  const { h, app, DEMO, ngheStore: store } = A;
  const IDX = A.N.__index;
  const loadExam = id => A.load("nghe", id);
  function mount(node) { app.replaceChildren(node); window.scrollTo(0, 0); }

  function getAns(id) { try { return JSON.parse(store.get("ans:" + id, "null")); } catch (e) { return null; } }
  function putAns(id, sel, correct) {
    if (sel == null) return;
    var rec = applyAnswer(getAns(id), sel, correct, Date.now());
    store.set("ans:" + id, JSON.stringify(rec));
    return rec;
  }
  function allAns() {
    var o = {};
    store.keys("ans:").forEach(function (k) { try { o[k] = JSON.parse(store.get("ans:" + k)); } catch (e) {} });
    return o;
  }

  /* ----- vòng luyện có chấm điểm (vong:<id>, vonglog:<id>) ----- */
  function canWrite() { return !(DEMO === "answered" || DEMO === "seed"); }
  function readJ(k) { try { return JSON.parse(store.get(k, null)); } catch (e) { return null; } }
  function saveVong(ex, v) { if (canWrite()) store.set("vong:" + ex.id, JSON.stringify(v)); }
  function getVong(ex) {
    var v = readJ("vong:" + ex.id);
    if (v && typeof v === "object" && v.picks && typeof v.picks === "object") return v;
    v = { t0: Date.now(), picks: {}, logged: false };
    flat(ex).forEach(function (x) {
      var rec = getAns(x.it.id);
      if (rec && rec.sel != null) v.picks[x.it.id] = rec.sel;
    });
    saveVong(ex, v);
    return v;
  }
  function vongPick(ex, itemId, so) {
    var v = getVong(ex);
    if (v.picks[itemId] == null) { v.picks[itemId] = so; saveVong(ex, v); }
    return v;
  }
  function vongLog(ex) { var a = readJ("vonglog:" + ex.id); return Array.isArray(a) ? a : []; }
  function logVong(ex, v, partial) {
    if (v.logged) return;
    var rs = roundScore(ex, v.picks);
    if (rs.done === 0) return;
    var log = vongLog(ex);
    log.unshift({ t: Date.now(), ok: rs.ok, done: rs.done, max: rs.max, sc: rs.sc, partial: !!partial });
    if (log.length > 20) log.length = 20;
    v.logged = true;
    if (canWrite()) {
      store.set("vonglog:" + ex.id, JSON.stringify(log));
      saveVong(ex, v);
    }
  }
  function newVong(ex) {
    var v = getVong(ex);
    var rs = roundScore(ex, v.picks);
    if (rs.done > 0 && !v.logged) logVong(ex, v, rs.done < rs.max);
    var nv = { t0: Date.now(), picks: {}, logged: false };
    saveVong(ex, nv);
    return nv;
  }
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  function fmtT(t) {
    var d = new Date(t);
    return pad2(d.getDate()) + "/" + pad2(d.getMonth() + 1) + "/" + d.getFullYear() + " " + pad2(d.getHours()) + ":" + pad2(d.getMinutes());
  }
  function rateTxt(rs) { return rs.done ? " (đúng " + Math.round(rs.ok / rs.done * 100) + "% số đã làm)" : ""; }
  function scoreTag(sc) {
    return h("span", { class: "tag " + (sc >= 19 ? "yes" : "no") }, sc >= 19 ? "Qua điểm liệt 聴解 (≥19)" : "Dưới điểm liệt 19/60");
  }

  function loadMany(ids, onProg) {
    var out = [], i = 0;
    function next() {
      if (i >= ids.length) return Promise.resolve(out);
      if (onProg) onProg(i, ids.length, ids[i]);
      return loadExam(ids[i]).then(function (d) { out.push(d); i++; return next(); });
    }
    return next();
  }
  function examInfo(id) { return IDX.exams.filter(function (e) { return e.id === id; })[0]; }
  function realExams() { return IDX.exams.filter(function (e) { return !e.du_doan; }); }
  function usableExams() { return realExams().filter(function (e) { return e.status.audio && e.status.answers !== false; }); }
  function flat(exam) {
    var o = [];
    exam.mondai.forEach(function (m) { m.items.forEach(function (it) { o.push({ m: m, it: it }); }); });
    return o;
  }
  function mondaiOf(exam, n) { return exam.mondai.filter(function (m) { return m.n === n; })[0]; }
  /* Đề thật chỉ in lựa chọn ở 問題1, 問題2 và 問題5 phần 2 (質問1/質問2: số câu có gạch nối "2-1", "3-2"…). Câu hỏi không bao giờ in. */
  function printedOpts(m, it) { return m.n === 1 || m.n === 2 || (m.n === 5 && String(it.no).indexOf("-") >= 0); }
  function listText(m, it, answered) { return (answered && printedOpts(m, it) && it.question_ja) || "(nghe và chọn)"; }
  /* Chữ giữ chỗ của câu chọn hình (ảnh chung đã hiện), không in ra. */
  var PLACEHOLDER_TEXT = /^\(hình \d+\)$/;
  /* Mọi lựa chọn cùng một ảnh = ảnh chụp cả khối lựa chọn: hiện một lần, không lặp trong từng nút. */
  function sharedImg(it) {
    var o = it.options || [];
    if (!o.length || !o[0].img) return null;
    return o.every(function (x) { return x.img === o[0].img; }) ? o[0].img : null;
  }
  function itemOf(exam, n, no) {
    var m = mondaiOf(exam, n);
    if (!m) return null;
    var it = m.items.filter(function (x) { return x.no === no; })[0];
    return it ? { m: m, it: it } : null;
  }
  function href(ex, n, no) { return "#/ky/" + ex + "/m" + n + "/" + no; }
  function srcChip(it) {
    if (!it || !it.src) return null;
    var s = it.src;
    return h("a", { class: "chip src", href: "#/ky/n2-" + s.ky + "/m" + s.n + "/" + encodeURIComponent(s.no), title: "Xem câu gốc" },
      "Nguồn: kỳ " + s.label + " · 問題" + s.n + " câu " + s.no);
  }
  function srcList(m) {
    var w = m.items.filter(function (it) { return it.src; });
    if (!w.length) return null;
    return h("div", { class: "srclist small" }, w.map(function (it) { return h("div", null, "câu " + it.no + " · ", srcChip(it)); }));
  }
  function examStats(e, ans) {
    var done = 0, ok = 0, pre = e.id + "-m";
    for (var k in ans) if (k.indexOf(pre) === 0 && ans[k]) { done++; if (ans[k].ok) ok++; }
    return { done: done, ok: ok, total: A.listenTotal(e) };
  }
  function cellClass(rec) { return rec ? (rec.ok ? "ok" : "bad") : "todo"; }
  function wrongIds(ans) { return Object.keys(ans).filter(function (k) { return ans[k] && ans[k].w; }); }

  var queue = null; // {title, refs:[{ex,n,no}]}
  var cleanups = [];
  function cleanup() { cleanups.forEach(function (f) { try { f(); } catch (e) {} }); cleanups = []; keyHandler = null; }
  var keyHandler = null;
  document.addEventListener("keydown", function (ev) {
    if (!keyHandler || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    var t = ev.target, tag = t && t.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || (t && t.isContentEditable)) return;
    keyHandler(ev);
  });

  function progressBar(label) {
    var bar = h("div", { class: "pbar-fill" });
    var txt = h("span", { class: "muted small" }, label || "Đang tải…");
    var box = h("div", { class: "loading card" }, txt, h("div", { class: "pbar" }, bar));
    box.update = function (i, n, id) { bar.style.width = (i / n * 100) + "%"; txt.textContent = "Đang nạp dữ liệu " + (i + 1) + "/" + n + " · " + id; };
    return box;
  }
  function errBox(e) { return h("div", { class: "card bad" }, "Lỗi: " + (e && e.message || e), h("p", { class: "small muted" }, "Đã chạy build_web.py chưa?")); }

  function statusChips(s) {
    return h("div", { class: "chips" }, [["audio", "音声"], ["script", "script"], ["answers", "đáp án"], ["vi", "dịch"]].map(function (x) {
      return h("span", { class: "tag " + (s[x[0]] ? "yes" : "no") }, (s[x[0]] ? "✓ " : "– ") + x[1]);
    }));
  }
  /* ================= Kỳ ================= */
  function vongSum(ex, v) {
    var rs = roundScore(ex, v.picks), fl = flat(ex), first = fl[0];
    var open = fl.filter(function (x) { return v.picks[x.it.id] == null; })[0] || first;
    if (rs.done === rs.max && !v.logged) logVong(ex, v, false); // xong vòng qua chế độ ngẫu nhiên / câu sai
    var hist = vongLog(ex);
    function go(x) { location.hash = href(ex.id, x.m.n, x.it.no); }
    var box = h("div", { class: "card vong-sum" },
      h("h3", null, "Điểm vòng luyện"),
      h("div", null, "✔ " + rs.ok + " đúng · đã làm " + rs.done + "/" + rs.max + rateTxt(rs) + " · ước tính " + rs.sc + "/60"),
      rs.done === rs.max ? scoreTag(rs.sc) : rs.done > 0 ? h("span", { class: "muted small" }, "Điểm /60 tính câu chưa làm là sai — làm hết vòng để biết có qua điểm liệt 19 không.") : null,
      h("div", { class: "row" }, rs.per.map(function (r) { return h("span", { class: "chip" }, "問題" + r.n + ": " + r.ok + "/" + r.done); })),
      h("div", { class: "row" },
        h("button", { class: "btn primary", type: "button", onclick: function () { go(open); } }, "▶ Tiếp tục"),
        h("button", { class: "btn", type: "button", onclick: function () {
          if (!confirm("Bắt đầu vòng mới? Điểm vòng này được lưu vào lịch sử.")) return;
          newVong(ex); go(first);
        } }, "↻ Làm lại từ đầu")));
    if (hist.length) box.append(h("details", { class: "fold" }, h("summary", null, "Các lần trước (" + hist.length + ")"),
      h("div", { class: "small" }, hist.slice(0, 10).map(function (r) {
        return h("div", null, fmtT(r.t) + " · " + r.ok + "/" + r.max + " · " + r.sc + "/60" + (r.partial ? " (bỏ dở " + r.done + "/" + r.max + ")" : ""));
      }))));
    return box;
  }
  function viewExam(id, tok) {
    mount(progressBar("Đang tải kỳ " + id + "…"));
    return loadExam(id).then(function (ex) {
      if (tok !== A.token) return;
      document.title = ex.label + " · 聴解 · JLPT N2";
      var vong = getVong(ex);
      var root = h("div", { class: "stack" },
        h("div", { class: "row between" }, h("div", null, h("a", { href: "#/" }, "← Trang chủ"), h("h1", null, (ex.du_doan ? "" : "Kỳ ") + ex.label)),
          h("div", { class: "row" }, h("a", { class: "btn primary", href: "#/thi/" + id }, "▶ Nghe liền như thi thật"),
            h("a", { class: "btn", href: "?print=1#/ky/" + id, target: "_blank" }, "🖨 In nghe"))),
        h("div", { class: "doc" }, A.examTabs(id, "choukai")),
        statusChips(ex.status),
        vongSum(ex, vong),
        ex.mondai.map(function (m) {
          var ok = 0, done = 0;
          m.items.forEach(function (it) { var p = vong.picks[it.id]; if (p != null) { done++; if (p === it.answer) ok++; } });
          return h("div", { class: "card" },
            h("div", { class: "row between" }, h("h3", null, "問題" + m.n + " ", h("span", { class: "ja kj2" }, m.kind), " · " + m.kind_vi),
              h("span", { class: "muted small" }, "đúng " + ok + " · " + done + "/" + m.items.length)),
            h("div", { class: "cells" }, m.items.map(function (it) {
              var p = vong.picks[it.id];
              return h("a", { class: "cell " + (p == null ? "todo" : p === it.answer ? "ok" : "bad"), href: href(id, m.n, it.no), title: listText(m, it, p != null) }, it.no);
            })), srcList(m));
        }),
        h("div", { class: "legend small muted" }, h("span", { class: "cell todo sm" }, ""), " chưa làm ", h("span", { class: "cell ok sm" }, ""), " đúng ", h("span", { class: "cell bad sm" }, ""), " sai"));
      mount(root);
    });
  }

  /* ================= Luyện từng câu ================= */
  function vongResultCard(ex, rs) {
    var pct = rs.max ? Math.round(rs.ok / rs.max * 100) : 0;
    var first = flat(ex)[0];
    function restart() {
      newVong(ex);
      var target = href(ex.id, first.m.n, first.it.no);
      if (location.hash === target) A.route(); else location.hash = target;
    }
    return h("div", { class: "card result-card" },
      h("h3", null, "🎉 Xong vòng: " + rs.ok + "/" + rs.max + " (" + pct + "%) · ước tính " + rs.sc + "/60"),
      h("div", null, scoreTag(rs.sc)),
      h("div", { class: "row" }, rs.per.map(function (r) { return h("span", { class: "chip" }, "問題" + r.n + ": " + r.ok + "/" + r.max); })),
      h("div", { class: "row" },
        h("button", { class: "btn primary", type: "button", onclick: restart }, "↻ Vòng mới"),
        h("a", { class: "btn", href: "#/de/" + ex.id + "/choukai" }, "Về kỳ")));
  }
  function viewPractice(id, n, no, tok) {
    mount(progressBar("Đang tải…"));
    return loadExam(id).then(function (ex) {
      if (tok !== A.token) return;
      var found = itemOf(ex, n, no);
      if (!found) return mount(h("div", { class: "card" }, "Không có câu này. ", h("a", { href: "#/ky/" + id }, "Về danh sách")));
      var m = found.m, it = found.it;
      var order = flat(ex), pos = order.map(function (x) { return x.it.id; }).indexOf(it.id);
      var prevRef = null, nextRef = null, qpos = -1;
      if (queue) {
        qpos = queue.refs.map(function (r) { return r.ex + "|" + r.n + "|" + r.no; }).indexOf(id + "|" + n + "|" + no);
      }
      if (qpos >= 0) {
        if (qpos > 0) prevRef = queue.refs[qpos - 1];
        if (qpos < queue.refs.length - 1) nextRef = queue.refs[qpos + 1];
      } else {
        if (pos > 0) { var a = order[pos - 1]; prevRef = { ex: id, n: a.m.n, no: a.it.no }; }
        if (pos < order.length - 1) { var b = order[pos + 1]; nextRef = { ex: id, n: b.m.n, no: b.it.no }; }
      }
      var go = function (r) { if (r) location.hash = href(r.ex, r.n, r.no); };

      var state = { sel: null, unlocked: false, showVi: store.get("showvi", "1") === "1" };
      var prevRec = getAns(it.id);
      var hideOptText = !printedOpts(m, it);

      /* trình phát */
      var playerHost = h("div", { class: "sticky-player" });
      var root = h("div", { class: "stack practice" });
      var crumbs = h("div", { class: "row between small" },
        h("div", null, h("a", { href: "#/ky/" + id }, "← Kỳ " + ex.label), "  ·  問題" + m.n + " " + m.kind + " (" + m.kind_vi + ")"),
        queue && qpos >= 0 ? h("span", { class: "chip on" }, queue.title + " · " + (qpos + 1) + "/" + queue.refs.length) : h("span", { class: "muted" }, "Câu " + (pos + 1) + "/" + order.length));
      var player = new N2Player(playerHost, { skipGap: store.get("skipgap", "1") === "1" });
      var origSkip = player.setSkipGap;
      player.setSkipGap = function (on) { origSkip.call(player, on); store.set("skipgap", on ? "1" : "0"); };
      cleanups.push(function () { player.destroy(); });
      player.load(it.audio || "", { answerGap: it.answer_gap || 0 });
      if (!DEMO && it.audio) player.play();

      var scoreHost = h("div", { class: "card vong-bar" });
      var qCard = h("div", { class: "card" }), scriptHost = h("div"), navHost = h("div", { class: "row between" });
      root.append(crumbs, scoreHost, playerHost, qCard, scriptHost, navHost);
      var isQ = !!(queue && qpos >= 0);

      function choose(so) {
        if (state.sel != null) return;
        state.sel = so;
        var okk = so === it.answer;
        var v = null;
        if (canWrite()) {
          putAns(it.id, so, okk);
          v = vongPick(ex, it.id, so);
        }
        if (isQ) {
          queue.res = queue.res || {};
          if (!(it.id in queue.res)) queue.res[it.id] = (so === it.answer);
        } else if (v) {
          var rs0 = roundScore(ex, v.picks);
          if (rs0.done === rs0.max && !v.logged) logVong(ex, v, false);
        }
        state.unlocked = true;
        draw();
      }
      function drawScore() {
        scoreHost.textContent = "";
        if (isQ) {
          var qd = 0, qok = 0;
          for (var k in queue.res) { qd++; if (queue.res[k]) qok++; }
          scoreHost.append(h("div", null, "Phiên \"" + queue.title + "\": ✔ " + qok + " / " + qd + " đúng · " + (qpos + 1) + "/" + queue.refs.length));
          return;
        }
        var rs = roundScore(ex, getVong(ex).picks);
        var fill = h("div", { class: "pbar-fill" });
        fill.style.width = (rs.max ? rs.done / rs.max * 100 : 0) + "%";
        scoreHost.append(h("div", null, "Vòng này: ✔ " + rs.ok + " đúng · " + rs.done + "/" + rs.max + " câu" + rateTxt(rs) + " · ước tính " + rs.sc + "/60"),
          h("div", { class: "pbar" }, fill));
      }
      function drawQ() {
        qCard.textContent = "";
        var answered = state.sel != null;
        var sharedSrc = sharedImg(it);
        qCard.append(...[
          h("div", { class: "row between" }, h("span", { class: "qno" }, "問題" + m.n + " · " + it.no + "番"),
            prevRec ? h("span", { class: "chip " + (prevRec.ok ? "ok" : "bad") }, "Lần trước: " + (prevRec.ok ? "đúng" : "sai") + " (" + prevRec.n + " lần)") : null),
          srcChip(it),
          m.instr_ja ? h("details", { class: "fold" }, h("summary", null, "Hướng dẫn đề"), h("div", { class: "ja small" }, m.instr_ja)) : null,
          answered && it.question_ja ? h("p", { class: "ja question" }, it.question_ja) : h("p", { class: "muted" }, hideOptText ? "Nghe rồi chọn đáp án — đề thật không in câu hỏi lẫn lựa chọn ở phần này." : "Nghe câu hỏi rồi chọn đáp án — đề thật chỉ in các lựa chọn."),
          sharedSrc && (!hideOptText || answered) ? h("img", { src: sharedSrc, alt: "", class: "opts-img" }) : null,
          h("div", { class: "opts" }, it.options.map(function (o, i) {
            var cls = "opt";
            if (answered) { if (o.so === it.answer) cls += " right"; else if (o.so === state.sel) cls += " wrong"; }
            var showText = !hideOptText || answered;
            var body = [h("span", { class: "num" }, CIRC[o.so - 1] || o.so)];
            if (showText && o.text && !PLACEHOLDER_TEXT.test(o.text)) body.push(h("span", { class: "ja otext" }, o.text));
            if (showText && o.img && !sharedSrc) body.push(h("img", { src: o.img, alt: "" }));
            if (answered && state.showVi && o.vi) body.push(h("span", { class: "vi ovi" }, o.vi));
            return h("div", { class: cls + (answered ? " done" : ""), role: "button", tabindex: answered ? "-1" : "0", "aria-disabled": answered ? "true" : null, onclick: function () { choose(o.so); } }, body);
          }))].filter(Boolean));
        if (answered) {
          var okk = state.sel === it.answer;
          qCard.append(h("div", { class: "result " + (okk ? "ok" : "bad") }, okk ? "✔ Đúng!" : "✘ Sai — đáp án đúng là " + (CIRC[it.answer - 1] || it.answer),
            " ", h("button", { class: "btn", type: "button", onclick: function () { state.sel = null; prevRec = getAns(it.id); draw(); } }, "↻ Làm lại câu này")));
          if (it.ly_do) qCard.append(h("p", { class: "muted small ly" }, "Lý do chọn: " + it.ly_do));
        } else {
          qCard.append(h("div", { class: "muted small hint" }, "Phím 1–" + it.options.length + " để chọn · Space phát/dừng · ←/→ ±3s · A đặt A–B · L bỏ lặp · S tốc độ · R nghe lại · N/P câu sau/trước"));
        }
        if (!isQ && answered) {
          var rsq = roundScore(ex, getVong(ex).picks);
          if (rsq.done === rsq.max) qCard.append(vongResultCard(ex, rsq));
        }
      }
      function drawScript() {
        scriptHost.textContent = "";
        if (!state.unlocked) {
          scriptHost.append(h("div", { class: "card locked" }, h("span", null, "🔒 Script đang khóa — trả lời trước để mở. "),
            h("button", { class: "btn", type: "button", onclick: function () { state.unlocked = true; draw(); } }, "Xem script luôn")));
          return;
        }
        var hasVi = it.script.some(function (l) { return l.vi; });
        var card = h("div", { class: "card" });
        card.append(h("div", { class: "row between" }, h("h3", null, "Script"),
          h("button", { class: "btn", type: "button", onclick: function () { state.showVi = !state.showVi; store.set("showvi", state.showVi ? "1" : "0"); draw(); } }, state.showVi ? "Ẩn dịch" : "Hiện dịch")));
        if (!it.script.length) card.append(h("p", { class: "muted small" }, "Chưa có script cho câu này."));
        if (it.script_asr && it.script.length) card.append(h("p", { class: "muted small" }, "ⓘ Kỳ này không có script gốc: script được chép từ audio rồi soát lại, có thể lệch vài chữ — lấy audio làm chuẩn."));
        if (it.ocr_loi) card.append(h("p", { class: "muted small" }, "ⓘ Một phần chữ của câu này bị lỗi khi quét PDF — nghe audio và xem script để chắc."));
        it.script.forEach(function (l) {
          card.append(h("div", { class: "line" }, h("span", { class: "sp sp-" + spClass(l.sp) }, l.sp),
            h("div", { class: "txt" }, h("div", { class: "ja" }, l.ja), state.showVi && l.vi ? h("div", { class: "vi" }, l.vi) : null)));
        });
        if (!hasVi && it.script.length) card.append(h("p", { class: "muted small" }, "Chưa có bản dịch cho câu này."));
        var any = false;
        if (it.explain_vi) { any = true; card.append(h("details", { class: "fold", open: true }, h("summary", null, "Vì sao đúng"), h("p", null, it.explain_vi))); }
        if (it.traps_vi) { any = true; card.append(h("details", { class: "fold" }, h("summary", null, "Bẫy"), h("p", null, it.traps_vi))); }
        if (it.vocab && it.vocab.length) {
          any = true;
          card.append(h("details", { class: "fold" }, h("summary", null, "Từ vựng (" + it.vocab.length + ")"),
            h("table", { class: "vocab" }, it.vocab.map(function (v) { return h("tr", null, h("td", { class: "ja" }, v.w), h("td", { class: "ja muted" }, v.r), h("td", null, v.vi)); }))));
        }
        if (!any) card.append(h("p", { class: "muted small" }, "Chưa có giải thích / từ vựng (chưa có bản dịch)."));
        scriptHost.append(card);
      }
      function drawNav() {
        navHost.textContent = "";
        navHost.append(h("button", { class: "btn", type: "button", disabled: prevRef ? null : true, onclick: function () { go(prevRef); } }, "← Câu trước ", h("span", { class: "kbd" }, "P")),
          h("button", { class: "btn primary", type: "button", disabled: nextRef ? null : true, onclick: function () { go(nextRef); } }, "Câu sau → ", h("span", { class: "kbd" }, "N")));
      }
      function draw() { drawScore(); drawQ(); drawScript(); drawNav(); }
      draw();
      mount(root);
      keyHandler = function (ev) {
        var k = ev.key;
        if (k === "n" || k === "N") { go(nextRef); ev.preventDefault(); }
        else if (k === "p" || k === "P") { go(prevRef); ev.preventDefault(); }
        else if (/^[1-9]$/.test(k)) { var o = it.options.filter(function (x) { return x.so === +k; })[0]; if (o) choose(o.so); }
      };
      if (DEMO === "answered") choose(it.answer % it.options.length + 1);
      if (DEMO === "unlocked") { state.unlocked = true; draw(); }
    });
  }

  /* ================= Theo dạng ================= */
  function loadUsable(tok, root) {
    var bar = progressBar();
    root.append(bar);
    var ids = usableExams().map(function (e) { return e.id; });
    return loadMany(ids, function (i, n, id) { if (tok === A.token) bar.update(i, n, id); }).then(function (all) { bar.remove(); return all; });
  }
  function startQueue(title, refs) {
    if (!refs.length) { alert("Không có câu nào để luyện."); return; }
    queue = { title: title, refs: refs };
    location.hash = href(refs[0].ex, refs[0].n, refs[0].no);
  }
  function viewKind(n, tok) {
    var k = IDX.kinds.filter(function (x) { return x.n === n; })[0] || { kind: "問題" + n, kind_vi: "" };
    var root = h("div", { class: "stack" }, h("a", { href: "#/" }, "← Trang chủ"), h("h1", null, "問題" + n + " ", h("span", { class: "ja" }, k.kind), " · " + k.kind_vi));
    mount(root);
    return loadUsable(tok, root).then(function (all) {
      if (tok !== A.token) return;
      var ans = allAns(), refs = [], groups = [];
      all.slice().sort(function (a, b) { return a.ky < b.ky ? 1 : -1; }).forEach(function (ex) {
        var m = mondaiOf(ex, n);
        if (!m) return;
        groups.push({ ex: ex, m: m });
        m.items.forEach(function (it) { refs.push({ ex: ex.id, n: n, no: it.no, id: it.id }); });
      });
      var todo = refs.filter(function (r) { return !ans[r.id]; });
      root.append(h("div", { class: "row" }, A.lam.randomButton("nghe", n),
        h("button", { class: "btn primary", type: "button", onclick: function () { startQueue("Ngẫu nhiên", shuffle(refs).slice(0, 10)); } }, "🎲 Luyện ngẫu nhiên 10 câu"),
        h("button", { class: "btn", type: "button", onclick: function () { startQueue("Chưa làm", shuffle(todo)); } }, "Luyện các câu chưa làm (" + todo.length + ")"),
        h("span", { class: "muted small" }, refs.length + " câu · " + groups.length + " kỳ")));
      groups.forEach(function (g) {
        root.append(h("div", { class: "card" }, h("h3", null, (g.ex.du_doan ? "" : "Kỳ ") + g.ex.label),
          h("div", { class: "qlist" }, g.m.items.map(function (it) {
            return h("div", { class: "qitem" }, h("a", { class: "qrow", href: href(g.ex.id, n, it.no) }, h("span", { class: "cell sm " + cellClass(ans[it.id]) }, it.no),
              h("span", { class: "ja small qtxt" }, listText(g.m, it, !!ans[it.id]))), srcChip(it));
          }))));
      });
    });
  }

  /* ================= Câu đã sai ================= */
  function reviewPlayer() {
    let audio;
    function stop() {
      if (!audio) return;
      audio.pause();
      audio.removeAttribute("src");
      audio.load();
      audio.remove();
      audio = null;
    }
    cleanups.push(stop);
    return { stop, play(src, host) {
      stop();
      audio = h("audio", { controls: true, src });
      host.replaceChildren(audio);
      audio.play().catch(err => { if (err.name !== "AbortError") host.append(" Không phát được audio."); });
    } };
  }

  function reviewCard(ex, m, it, pick, player) {
    const host = h("div");
    const source = m.sourceId || ex.id;
    const image = sharedImg(it);
    const opts = it.options.length ? it.options : Array.from({ length: Math.max(3, it.answer || 0) }, (_, i) => ({ so: i + 1 }));
    return h("article", { class: "card stack listen-review", "data-id": it.id },
      h("h3", null, h("a", { href: href(source, m.n, it.no) }, (examInfo(source)?.label || source) + " · 問題" + m.n + " · Câu " + it.no)),
      h("div", { class: "ja", "data-hl": "nq:" + it.id }, it.question_ja || "（nghe câu hỏi trong audio）"),
      it.audio && h("button", { class: "btn", onclick: () => player.play(it.audio, host) }, "▶ Nghe"), host,
      image && h("img", { class: "opts-img", src: image, alt: "Hình các phương án" }),
      opts.map(o => h("div", { class: "review-choice " + (o.so === it.answer ? "ok" : o.so === pick ? "bad" : "") },
        CIRC[o.so - 1], " ", o.text, o.vi && h("div", { class: "vi" }, o.vi),
        !image && o.img && h("img", { src: o.img, alt: "" }),
        o.so === it.answer && " ✓ Đáp án đúng", o.so === pick && " · Bạn chọn")),
      pick == null && h("div", { class: "muted" }, "Chưa ghi nhận lựa chọn"),
      Boolean(it.script?.length) && h("div", null, h("h4", null, "Script"), it.script.map(l =>
        h("p", null, h("span", { class: "ja" }, l.sp, " ", l.ja), l.vi && h("span", { class: "vi" }, " ", l.vi)))),
      it.ly_do && h("p", null, h("b", null, "Lý do chọn · "), it.ly_do),
      it.explain_vi && h("p", null, h("b", null, "Vì sao đúng · "), it.explain_vi),
      it.traps_vi && h("p", null, h("b", null, "Bẫy · "), it.traps_vi));
  }

  function showReview(ex, picks, estimate, back) {
    const res = scoreExam(ex, picks);
    const player = reviewPlayer();
    const list = h("div", { class: "stack" });
    function draw(wrongOnly) {
      player.stop();
      const rows = flat(ex).filter(({ it }) => !wrongOnly || picks[it.id] !== it.answer);
      list.replaceChildren(...rows.map(({ m, it }) => reviewCard(ex, m, it, picks[it.id], player)));
      if (!rows.length) list.append("Không có câu sai hoặc bỏ trống.");
    }
    app.classList.add("nghe");
    mount(h("div", { class: "stack" }, h("a", { href: back }, "‹ Quay lại"), h("h1", null, ex.label + " · Nghe"),
      h("section", { class: "card result-card" }, h("h2", null, "Kết quả · " + res.total + "/" + res.max + " câu đúng"),
        h("p", null, estimate), h("div", { class: "row" }, res.per.map(r => h("span", { class: "chip" }, "問題" + r.n + " · " + r.ok + "/" + r.max))),
        h("div", { class: "row" }, h("button", { class: "btn", onclick: () => draw(false) }, "Xem lại tất cả"),
          h("button", { class: "btn", onclick: () => draw(true) }, "Chỉ câu sai"),
          h("a", { class: "btn", href: "#/lam/" + ex.id + "/nghe", onclick: e => {
            if (location.hash === e.currentTarget.hash) A.route();
          } }, "Làm lại"))), list));
    draw(false);
  }

  function viewWrong(tok, root) {
    var ans = allAns(), ids = wrongIds(ans).map(parseItemId).filter(Boolean);
    if (!ids.length) { root.append(h("div", { class: "card" }, "Chưa có câu sai nào. Cứ làm tiếp! 💪")); return Promise.resolve(); }
    var exIds = [], seen = {};
    ids.forEach(function (p) { if (!seen[p.ex] && examInfo(p.ex)) { seen[p.ex] = 1; exIds.push(p.ex); } });
    var bar = progressBar(); root.append(bar);
    return loadMany(exIds, function (i, n, id) { if (tok === A.token) bar.update(i, n, id); }).then(function (exams) {
      if (tok !== A.token) return;
      bar.remove();
      var byId = {}; exams.forEach(function (e) { byId[e.id] = e; });
      var rows = [];
      ids.forEach(function (p) {
        var ex = byId[p.ex]; if (!ex) return;
        var f = itemOf(ex, p.n, p.no); if (!f) return;
        rows.push({ ex: ex, m: f.m, it: f.it, rec: ans[f.it.id] });
      });
      const player = reviewPlayer();
      var mode = store.get("saimode", "ky");
      var body = h("div", { class: "stack" });
      function draw() {
        player.stop();
        body.textContent = "";
        var groups = {}, order = [];
        rows.forEach(function (r) {
          var key = mode === "ky" ? (r.ex.du_doan ? "" : "Kỳ ") + r.ex.label : "問題" + r.m.n + " " + r.m.kind + " · " + r.m.kind_vi;
          if (!groups[key]) { groups[key] = []; order.push(key); }
          groups[key].push(r);
        });
        order.sort();
        order.forEach(function (key) {
          body.append(h("div", { class: "card" }, h("h3", null, key), h("div", { class: "qlist" }, groups[key].map(function (r) {
            return reviewCard(r.ex, r.m, r.it, r.rec.lastWrong ?? (r.rec.ok ? null : r.rec.sel), player);
          }))));
        });
      }
      root.append(h("div", { class: "row" },
        h("button", { class: "btn primary", type: "button", onclick: function () { startQueue("Câu sai", shuffle(rows).map(function (r) { return { ex: r.ex.id, n: r.m.n, no: r.it.no }; })); } }, "Luyện lại các câu sai (" + rows.length + ")"),
        h("span", { class: "muted small" }, "Nhóm theo:"),
        h("button", { class: "chip" + (mode === "ky" ? " on" : ""), type: "button", onclick: function () { mode = "ky"; store.set("saimode", mode); sync(); } }, "Kỳ"),
        h("button", { class: "chip" + (mode === "dang" ? " on" : ""), type: "button", onclick: function () { mode = "dang"; store.set("saimode", mode); sync(); } }, "Dạng")));
      function sync() { var chips = root.querySelectorAll(".chip"); chips[0].classList.toggle("on", mode === "ky"); chips[1].classList.toggle("on", mode === "dang"); draw(); }
      root.append(body); draw();
    });
  }

  /* ================= Nghe liền như thi thật ================= */
  function viewMock(id, tok) {
    mount(progressBar("Đang tải…"));
    return loadExam(id).then(function (ex) {
      if (tok !== A.token) return;
      renderMock(ex);
    });
  }

  function renderMock(ex, config) {
    const id = ex.id;
    const picks = config?.picks || {};
    let submitted = false;
    const started = Date.now();
    document.title = ex.label + " · 聴解 · JLPT N2";
    var root = h("div", { class: "stack mock" });
    const clock = config ? h("strong", { class: "test-clock", "aria-label": "Đồng hồ" }, "00:00") : null;
    var playerHost = h("div", { class: "sticky-player" });
    var sheet = h("div", { class: "stack" });
    var info = h("div", { class: "muted small" }, "Phát nối liên tục như thi thật (không bỏ khoảng lặng). Chọn đáp án ngay trên phiếu khi đang nghe; script chỉ hiện sau khi nộp.");
    const submitButton = h("button", { class: "btn primary", type: "button", onclick: submit }, "Nộp bài");
    root.append(h("div", { class: "row between" }, h("div", null, h("a", { href: config?.href || "#/ky/" + id }, config ? "← Bộ đề" : "← Kỳ " + ex.label), h("h1", null, config ? ex.label + " · 聴解" : "Thi thật · " + ex.label)),
      h("div", { class: "row" }, clock, submitButton)), info);
    if (config?.notice) root.append(config.notice);
    root.append(playerHost, sheet);

    const tracks = [];
    ex.mondai.forEach(function (m) {
      if (m.intro_audio) tracks.push({ src: m.intro_audio, answerGap: 0, label: "問題" + m.n + " 説明", m: m.n, ids: [] });
      const audioTracks = new Map();
      m.items.forEach(it => {
        if (!it.audio) return;
        if (audioTracks.has(it.audio)) audioTracks.get(it.audio).ids.push(it.id);
        else {
          const track = { src: it.audio, label: "問題" + m.n + " " + it.no + "番", ids: [it.id] };
          audioTracks.set(it.audio, track);
          tracks.push(track);
        }
      });
    });
    var player = new N2Player(playerHost, { skipGap: false, showSkip: false });
    const elapsed = () => Math.floor((Date.now() - started) / 1000);
    const timer = clock ? setInterval(() => {
      const sec = elapsed();
      clock.textContent = [Math.floor(sec / 60), sec % 60].map(n => String(n).padStart(2, "0")).join(":");
    }, 1000) : null;
    let errorTimer;
    cleanups.push(() => { clearTimeout(errorTimer); clearInterval(timer); player.destroy(); });
    function hilite(i) {
      var cur = tracks[i];
      Array.prototype.forEach.call(sheet.querySelectorAll(".qbox"), function (b) { b.classList.toggle("now", !!cur && cur.ids.includes(b.dataset.id)); });
    }
    player.onerror = function () { errorTimer = setTimeout(function () { if (player.list && player.idx < player.list.length - 1 && !submitted) player.nextTrack(true); }, 1500); };
    player.onended = function () { info.textContent = "Hết bài nghe. Kiểm tra lại phiếu rồi bấm “Nộp bài”."; };

    function drawSheet() {
      sheet.replaceChildren(...ex.mondai.map(m => {
        const maxO = Math.max(3, ...m.items.map(it => it.options.length));
        const boxes = m.items.map((it, i) => {
          const printed = printedOpts(m, it) && it.options.some(o => o.text || o.img);
          const box = h("div", { class: "qbox" + (printed ? " printed-options" : ""), "data-id": it.id },
            h("div", { class: "qn" }, config ? i + 1 : it.no));
          const shared = printed ? sharedImg(it) : null;
          const answers = printed ? h("div", { class: "printed-answers" }) : box;
          if (printed) {
            if (shared) box.append(h("img", { src: shared, alt: "", class: "opts-img" }));
            box.append(answers);
          }
          const options = it.options.length ? it.options : Array.from({ length: maxO }, (_, j) => ({ so: j + 1 }));
          for (const [j, option] of options.entries()) {
            const so = option.so;
            const selected = picks[it.id] === so;
            let cls = "bub" + (selected ? " sel" : "");
            if (submitted) cls += so === it.answer ? " right" : selected ? " wrong" : "";
            answers.append(h(printed ? "div" : "button", { class: cls, type: printed ? null : "button", role: printed ? "button" : null, tabindex: printed ? (submitted ? "-1" : "0") : null,
              disabled: !printed && submitted, "aria-disabled": printed && submitted ? "true" : null, "aria-pressed": String(selected),
              onclick: () => {
                if (submitted) return;
                picks[it.id] = so;
                config?.save(picks);
                drawSheet();
                hilite(player.idx);
                const next = [...sheet.querySelectorAll(".qbox")].find(b => b.dataset.id === it.id);
                next?.querySelectorAll("button")[j]?.focus({ preventScroll: true });
              } }, CIRC[so - 1],
              printed && option.text && !PLACEHOLDER_TEXT.test(option.text) ? h("span", { class: "ja small" }, option.text) : null,
              printed && option.img && !shared ? h("img", { src: option.img, alt: "" }) : null));
          }
          return box;
        });
        return h("div", { class: "card" }, h("h3", null, "問題" + m.n + " ", h("span", { class: "ja kj2" }, m.kind)),
          h("div", { class: "qboxes" }, boxes));
      }));
    }
    function submit(skipConfirm) {
      if (submitted) return;
      var blank = scoreExam(ex, picks).blank;
      if (blank && skipConfirm !== true && !confirm("Còn " + blank + " câu chưa chọn. Vẫn nộp?")) return;
      submitted = true; player.pause(); clearInterval(timer);
      submitButton.disabled = true;
      if (!DEMO) ex.mondai.forEach(function (m) { m.items.forEach(function (it) { if (picks[it.id] != null) putAns(it.id, picks[it.id], picks[it.id] === it.answer); }); });
      const estimate = A.lam.recordListening(id, ex.mondai, picks, elapsed());
      config?.onSubmit();
      cleanup();
      showReview(ex, picks, estimate, config?.href || "#/ky/" + id);
    }
    drawSheet();
    mount(root);
    player.playlist(tracks.map(function (t) { return { src: t.src, answerGap: 0, label: t.label }; }), {
      autoplay: !DEMO, onTrack: function (i) { hilite(i); }
    });
    if (DEMO === "submitted" || DEMO === "nop") {
      ex.mondai.forEach(function (m) { m.items.forEach(function (it, i) { picks[it.id] = (i % 4 === 3) ? (it.answer % it.options.length + 1) : it.answer; }); });
      picks[ex.mondai[0].items[0].id] = null;
      submit(true);
    } else if (DEMO === "picks") {
      ex.mondai.forEach(function (m) { m.items.forEach(function (it, i) { if (i < 3) picks[it.id] = 1 + i % 3; }); });
      drawSheet();
    }
  }

  /* ================= In ================= */
  function viewPrint(id, tok) {
    return loadExam(id).then(function (ex) {
      if (tok !== A.token) return;
      document.title = "Luyện nghe N2 — " + ex.label;
      var root = h("div", { class: "print-doc" }, h("h1", null, "聴解 JLPT N2 — " + ex.label));
      ex.mondai.forEach(function (m) {
        var sec = h("section", { class: "pr-m" }, h("h2", null, "問題" + m.n + " " + m.kind + " · " + m.kind_vi), m.instr_ja ? h("p", { class: "ja small" }, m.instr_ja) : null);
        m.items.forEach(function (it) {
          var el = h("div", { class: "pr-item" }, h("div", { class: "qno" }, "問題" + m.n + " · " + it.no + "番"), srcChip(it),
            it.question_ja ? h("p", { class: "ja" }, it.question_ja) : null,
            h("ol", { class: "pr-opts" }, it.options.map(function (o) {
              return h("li", { class: o.so === it.answer ? "right" : "" }, h("span", { class: "ja" }, (CIRC[o.so - 1] || o.so) + " " + (o.text || "")), o.vi ? h("span", { class: "vi" }, "  " + o.vi) : null, o.so === it.answer ? " ✔" : "");
            })),
            h("p", null, h("b", null, "Đáp án: " + (CIRC[it.answer - 1] || it.answer))),
            it.script.map(function (l) {
              return h("div", { class: "line" }, h("span", { class: "sp sp-" + spClass(l.sp) }, l.sp), h("div", { class: "txt" }, h("div", { class: "ja" }, l.ja), l.vi ? h("div", { class: "vi" }, l.vi) : null));
            }),
            it.ly_do ? h("p", null, h("b", null, "Lý do chọn: "), it.ly_do) : null,
            it.explain_vi ? h("p", null, h("b", null, "Giải thích: "), it.explain_vi) : null,
            it.traps_vi ? h("p", null, h("b", null, "Bẫy: "), it.traps_vi) : null,
            it.vocab && it.vocab.length ? h("p", { class: "small" }, h("b", null, "Từ vựng: "), it.vocab.map(function (v) { return v.w + "（" + v.r + "）" + v.vi; }).join(" / ")) : null);
          sec.append(el);
        });
        root.append(sec);
      });
      mount(root);
      document.body.dataset.ready = "1";
    });
  }

  if (DEMO === "seed") {
    IDX.exams.forEach(function (e) {
      for (var k in e.counts) for (var i = 0; i < e.counts[k]; i++) {
        var n = +k.slice(1), no = (n === 5 && e.counts[k] === 4) ? ["1", "2", "3-1", "3-2"][i] : String(i + 1);
        if (e.status.audio && (i * 7 + n) % 5 !== 0) {
          var okk = (i + n) % 3 !== 0;
          store.set("ans:" + e.id + "-m" + n + "-" + no, JSON.stringify({ sel: 1, ok: okk, n: 1, t: 0, w: !okk, s: 0 }));
        }
      }
    });
  }
  A.nghe = { ...PURE, allAns, putAns, realExams, examInfo, examStats, wrongIds, href, progressBar, cleanup, viewExam, viewPractice, viewKind, viewWrong, viewMock, renderMock, showReview, viewPrint };
})();
