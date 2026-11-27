/* player.js — N2Player: trình phát âm thanh dùng chung (JS thuần, không phụ thuộc). */
(function (global) {
  "use strict";
  var RATES = [0.75, 0.9, 1, 1.1, 1.25];

  function fmt(t) {
    if (!isFinite(t) || t < 0) t = 0;
    var m = Math.floor(t / 60), s = Math.floor(t % 60);
    return m + ":" + (s < 10 ? "0" : "") + s;
  }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /**
   * new N2Player(container, opts)
   * opts: { prefix:'n2nghe:', keys:true, skipGap:false, showSkip:true, onTime, onEnded, onError }
   */
  function N2Player(container, opts) {
    opts = opts || {};
    this.opts = opts;
    this.prefix = opts.prefix || "n2nghe:";
    this.audio = new Audio();
    this.audio.preload = "auto";
    this.answerGap = 0;
    this.skipGap = !!opts.skipGap;
    this.A = null; this.B = null;
    this.rate = parseFloat(lsGet(this.prefix + "rate", "1")) || 1;
    this.audio.playbackRate = this.rate;
    this.ontime = opts.onTime || null;
    this.onended = opts.onEnded || null;
    this.onerror = opts.onError || null;
    this.list = null; this.idx = -1; this.onTrack = null;
    this._gapDone = false;
    this._src = null;
    this._buildUI(container);
    this._bindAudio();
    if (opts.keys !== false) this._bindKeys();
    this._renderRate();
    this._renderSkip();
  }
  var P = N2Player.prototype;
  N2Player.RATES = RATES;
  N2Player.fmt = fmt;

  P._buildUI = function (container) {
    var self = this;
    var root = this.root = el("div", "n2p");
    var row = el("div", "n2p-row");
    var b = function (cls, txt, title, fn) {
      var x = el("button", "n2p-btn " + cls, txt);
      x.type = "button"; x.title = title; x.setAttribute("aria-label", title);
      x.addEventListener("click", function (ev) { ev.preventDefault(); fn.call(self); x.blur(); });
      return x;
    };
    this.btnPrevTrack = b("n2p-trk", "⏮", "Đoạn trước", function () { this.prevTrack(); });
    this.btnPlay = b("n2p-play", "▶", "Phát / dừng (Space)", this.toggle);
    this.btnBack = b("", "−3s", "Lùi 3 giây (←)", function () { this.seekBy(-3); });
    this.btnFwd = b("", "+3s", "Tới 3 giây (→)", function () { this.seekBy(3); });
    this.btnNextTrack = b("n2p-trk", "⏭", "Đoạn sau", function () { this.nextTrack(); });
    this.btnRestart = b("", "↺", "Nghe lại từ đầu (R)", function () { this.restart(); });
    this.btnPrevTrack.hidden = this.btnNextTrack.hidden = true;

    var bar = this.bar = el("div", "n2p-bar");
    this.barFill = el("div", "n2p-fill");
    this.barBuf = el("div", "n2p-gap");
    this.barA = el("div", "n2p-mk n2p-mkA"); this.barB = el("div", "n2p-mk n2p-mkB");
    this.barLoop = el("div", "n2p-loop");
    this.barGapMark = el("div", "n2p-gapzone");
    bar.append(this.barGapMark, this.barLoop, this.barFill, this.barA, this.barB);
    bar.setAttribute("role", "slider"); bar.tabIndex = 0;
    bar.setAttribute("aria-label", "Thanh tiến độ");
    var dragging = false;
    var seekTo = function (ev) {
      var r = bar.getBoundingClientRect();
      var f = Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width));
      var d = self.audio.duration;
      if (isFinite(d)) { self.audio.currentTime = f * d; self._gapDone = false; self._updateTime(); }
    };
    bar.addEventListener("pointerdown", function (ev) { dragging = true; try { bar.setPointerCapture(ev.pointerId); } catch (e) {} seekTo(ev); });
    bar.addEventListener("pointermove", function (ev) { if (dragging) seekTo(ev); });
    var up = function () { dragging = false; };
    bar.addEventListener("pointerup", up); bar.addEventListener("pointercancel", up);

    this.timeEl = el("span", "n2p-time", "0:00 / 0:00");
    this.btnRate = b("n2p-rate", "1×", "Đổi tốc độ (S)", this.cycleRate);
    this.btnAB = b("n2p-ab", "A–B", "Đặt điểm A rồi B để lặp (A)", this.markAB);
    this.btnClr = b("n2p-clr", "✕ lặp", "Bỏ lặp (L)", this.clearLoop);
    this.btnClr.hidden = true;
    this.btnSkip = b("n2p-skip", "⏭ bỏ lặng", "Bỏ qua khoảng lặng làm bài ở cuối", function () { this.setSkipGap(!this.skipGap); });
    if (this.opts.showSkip === false) this.btnSkip.hidden = true;

    row.append(this.btnPrevTrack, this.btnPlay, this.btnBack, this.btnFwd, this.btnNextTrack, this.btnRestart);
    var row2 = el("div", "n2p-row n2p-row2");
    row2.append(bar, this.timeEl);
    var row3 = el("div", "n2p-row n2p-row3");
    this.trackEl = el("span", "n2p-track");
    row3.append(this.btnRate, this.btnAB, this.btnClr, this.btnSkip, this.trackEl);
    this.msg = el("div", "n2p-msg"); this.msg.hidden = true;
    root.append(row, row2, row3, this.msg);
    container.appendChild(root);
  };

  P._bindAudio = function () {
    var self = this, a = this.audio;
    a.addEventListener("timeupdate", function () { self._tick(); });
    a.addEventListener("loadedmetadata", function () { self._updateTime(); self._renderGapZone(); });
    a.addEventListener("durationchange", function () { self._updateTime(); self._renderGapZone(); });
    a.addEventListener("play", function () { self.btnPlay.textContent = "⏸"; self.root.classList.add("playing"); });
    a.addEventListener("pause", function () { self.btnPlay.textContent = "▶"; self.root.classList.remove("playing"); });
    a.addEventListener("ended", function () { self._finish(); });
    a.addEventListener("error", function () {
      var m = self._src ? "Chưa có audio cho câu này" : "Chưa nạp audio";
      self.showMessage(m + (self._src ? " (" + self._src + ")" : ""), true);
      self.btnPlay.textContent = "▶";
      if (self.onerror) self.onerror(m);
    });
  };

  P._bindKeys = function () {
    var self = this;
    this._kh = function (ev) {
      if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
      var t = ev.target, tag = t && t.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || (t && t.isContentEditable)) return;
      if (!self.root.isConnected) return;
      var k = ev.key, used = true;
      if (k === " " || k === "Spacebar") { if (tag === "BUTTON") return; self.toggle(); }
      else if (k === "ArrowLeft") self.seekBy(-3);
      else if (k === "ArrowRight") self.seekBy(3);
      else if (k === "a" || k === "A") self.markAB();
      else if (k === "l" || k === "L") self.clearLoop();
      else if (k === "s" || k === "S") self.cycleRate();
      else if (k === "r" || k === "R") self.restart();
      else used = false;
      if (used) ev.preventDefault();
    };
    document.addEventListener("keydown", this._kh);
  };

  P.destroy = function () {
    try { this.audio.pause(); this.audio.removeAttribute("src"); this.audio.load(); } catch (e) {}
    if (this._kh) document.removeEventListener("keydown", this._kh);
    if (this.root.parentNode) this.root.parentNode.removeChild(this.root);
  };

  P.showMessage = function (text, isErr) {
    this.msg.hidden = !text;
    this.msg.textContent = text || "";
    this.msg.className = "n2p-msg" + (isErr ? " err" : "");
  };

  /* ---- nạp & điều khiển ---- */
  P.load = function (src, o) {
    o = o || {};
    this.list = null; this.idx = -1; this.onTrack = null;
    this.btnPrevTrack.hidden = this.btnNextTrack.hidden = true;
    this.trackEl.textContent = "";
    this._loadSrc(src, o.answerGap || 0);
  };
  P._loadSrc = function (src, gap) {
    this.audio.pause();
    this.clearLoop();
    this._gapDone = false;
    this.answerGap = gap || 0;
    this._src = src || null;
    this.showMessage("");
    this._renderGapZone();
    if (!src) {
      this.audio.removeAttribute("src"); this.audio.load();
      this.showMessage("Chưa có audio cho câu này", true);
      this._updateTime();
      return;
    }
    this.audio.src = src;
    this.audio.playbackRate = this.rate;
    this.audio.load();
    this._updateTime();
  };
  P.play = function () {
    var self = this;
    if (!this._src) { this.showMessage("Chưa có audio cho câu này", true); return Promise.resolve(); }
    if (this._gapDone) { this.audio.currentTime = 0; this._gapDone = false; }
    var p = this.audio.play();
    if (p && p.catch) p.catch(function () {});
    return p;
  };
  P.pause = function () { this.audio.pause(); };
  P.toggle = function () { if (this.audio.paused) this.play(); else this.pause(); };
  P.seekBy = function (s) {
    var d = this.audio.duration, t = this.audio.currentTime + s;
    if (t < 0) t = 0;
    if (isFinite(d) && t > d) t = d;
    this.audio.currentTime = t; this._gapDone = false; this._updateTime();
  };
  P.restart = function () { this.audio.currentTime = 0; this._gapDone = false; this.play(); };
  P.setRate = function (r) {
    this.rate = r; this.audio.playbackRate = r;
    lsSet(this.prefix + "rate", String(r)); this._renderRate();
  };
  P.cycleRate = function () {
    var i = RATES.indexOf(this.rate);
    this.setRate(RATES[(i + 1) % RATES.length]);
  };
  P._renderRate = function () { this.btnRate.textContent = this.rate + "×"; };
  P.setSkipGap = function (on) { this.skipGap = !!on; this._renderSkip(); };
  P._renderSkip = function () {
    this.btnSkip.classList.toggle("on", this.skipGap);
    this.btnSkip.setAttribute("aria-pressed", this.skipGap ? "true" : "false");
  };

  /* ---- A–B ---- */
  P.setA = function () { this.A = this.audio.currentTime; if (this.B != null && this.B <= this.A) this.B = null; this._renderLoop(); };
  P.setB = function () {
    if (this.A == null) { this.setA(); return; }
    var t = this.audio.currentTime;
    if (t <= this.A + 0.3) return;
    this.B = t; this._renderLoop();
    this.audio.currentTime = this.A;
  };
  P.markAB = function () { if (this.A == null || this.B != null) { this.A = null; this.B = null; this.setA(); } else this.setB(); };
  P.clearLoop = function () { this.A = null; this.B = null; this._renderLoop(); };
  P._renderLoop = function () {
    var d = this.audio.duration, hasD = isFinite(d) && d > 0;
    var pc = function (t) { return (hasD ? Math.min(100, t / d * 100) : 0) + "%"; };
    this.barA.style.display = this.A != null && hasD ? "block" : "none";
    this.barB.style.display = this.B != null && hasD ? "block" : "none";
    if (this.A != null && hasD) this.barA.style.left = pc(this.A);
    if (this.B != null && hasD) this.barB.style.left = pc(this.B);
    this.barLoop.style.display = this.A != null && this.B != null && hasD ? "block" : "none";
    if (this.A != null && this.B != null && hasD) {
      this.barLoop.style.left = pc(this.A); this.barLoop.style.width = ((this.B - this.A) / d * 100) + "%";
    }
    this.btnClr.hidden = this.A == null;
    this.btnAB.classList.toggle("on", this.A != null);
    this.btnAB.textContent = this.A == null ? "A–B" : (this.B == null ? "A… đặt B" : "A–B ✓");
  };
  P._renderGapZone = function () {
    var d = this.audio.duration;
    if (this.answerGap > 0 && isFinite(d) && d > this.answerGap) {
      this.barGapMark.style.display = "block";
      this.barGapMark.style.left = ((d - this.answerGap) / d * 100) + "%";
      this.barGapMark.style.width = (this.answerGap / d * 100) + "%";
    } else this.barGapMark.style.display = "none";
  };

  /* ---- tiến trình ---- */
  P._tick = function () {
    var a = this.audio, t = a.currentTime, d = a.duration;
    if (this.A != null && this.B != null && t >= this.B) { a.currentTime = this.A; t = this.A; }
    if (this.skipGap && this.answerGap > 0 && isFinite(d) && !this._gapDone && t >= d - this.answerGap - 0.05 && (this.B == null)) {
      this._gapDone = true;
      this._finish(true);
      return;
    }
    this._updateTime();
    if (this.ontime) this.ontime(t, d);
  };
  P._updateTime = function () {
    var a = this.audio, d = a.duration, t = a.currentTime;
    var hasD = isFinite(d) && d > 0;
    this.barFill.style.width = hasD ? (t / d * 100) + "%" : "0%";
    this.timeEl.textContent = fmt(t) + " / " + (hasD ? fmt(d) : "–:––");
    this.bar.setAttribute("aria-valuenow", Math.round(t));
    this._renderLoop();
  };
  P._finish = function (viaGap) {
    this.audio.pause();
    if (viaGap) { try { this.audio.currentTime = Math.max(0, this.audio.duration - 0.01); } catch (e) {} }
    this._updateTime();
    if (this.list && this.idx < this.list.length - 1) {
      var self = this;
      this._advance(1, true);
      return;
    }
    if (this.onended) this.onended(!!viaGap);
  };

  /* ---- playlist: phát nối ---- */
  // items: chuỗi src hoặc {src, answerGap, label}
  P.playlist = function (items, o) {
    o = o || {};
    this.list = items.map(function (x) { return typeof x === "string" ? { src: x, answerGap: 0 } : x; });
    this.onTrack = o.onTrack || null;
    this.idx = -1;
    var multi = this.list.length > 1;
    this.btnPrevTrack.hidden = this.btnNextTrack.hidden = !multi;
    this._goto(o.start || 0, o.autoplay !== false);
  };
  P._goto = function (i, autoplay) {
    if (!this.list || i < 0 || i >= this.list.length) return;
    this.idx = i;
    var it = this.list[i];
    this._loadSrc(it.src, it.answerGap || 0);
    this.trackEl.textContent = "Đoạn " + (i + 1) + "/" + this.list.length + (it.label ? " · " + it.label : "");
    if (this.onTrack) this.onTrack(i, it);
    if (autoplay) this.play();
  };
  P._advance = function (d, autoplay) { this._goto(this.idx + d, autoplay); };
  P.nextTrack = function (autoplay) {
    if (this.list) this._goto(Math.min(this.list.length - 1, this.idx + 1), autoplay === undefined ? !this.audio.paused : autoplay);
  };
  P.prevTrack = function () { if (this.list) this._goto(Math.max(0, this.idx - 1), !this.audio.paused); };

  global.N2Player = N2Player;
})(window);
