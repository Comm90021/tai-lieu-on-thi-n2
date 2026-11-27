// check_web.js — kiểm cú pháp + logic thuần. Chạy: node check_web.js
const fs = require("fs"), path = require("path"), vm = require("vm");
const SITE = "d:/N2/JLPT N2 - 32 đề web";
let fail = 0;
const bad = (m) => { console.log("LỖI:", m); fail++; };
const ok = (m) => console.log("ok  ", m);

// 1. cú pháp
for (const f of [path.join(SITE, "assets/nghe.js"), path.join(SITE, "assets/player.js"), "d:/N2/_chung/player.js"]) {
  try { new vm.Script(fs.readFileSync(f, "utf8"), { filename: f }); ok("parse " + path.basename(f)); } catch (e) { bad(f + ": " + e.message); }
}
// 2. data/*.js nạp được + kiểm tra
const ctx = { window: {} }; ctx.window.window = ctx.window; vm.createContext(ctx);
const dir = path.join(SITE, "data", "nghe");
for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".js"))) {
  try { vm.runInContext(fs.readFileSync(path.join(dir, f), "utf8"), ctx, { filename: f }); ok("data " + f); } catch (e) { bad(f + ": " + e.message); }
}
const D = ctx.window.N2NGHE || ctx.window.N2DATA || {};
const idx = D.__index;
if (!idx || !idx.exams.length) bad("index rỗng");
for (const e of idx.exams) {
  const d = D[e.id];
  if (!d) { bad("thiếu data " + e.id); continue; }
  let n = 0;
  for (const m of d.mondai) for (const it of m.items) {
    n++;
    if (!it.options.some((o) => o.so === it.answer)) bad(it.id + " answer không khớp");
  }
  const cnt = Object.values(e.counts).reduce((a, b) => a + b, 0);
  if (n !== cnt) bad(e.id + " counts lệch");
}
// 3. logic thuần
const P = require(path.join(SITE, "assets/nghe.js"));
const eq = (a, b, m) => (JSON.stringify(a) === JSON.stringify(b) ? ok(m) : bad(m + " → " + JSON.stringify(a)));
let r = P.applyAnswer(null, 2, false, 1);
eq([r.w, r.s, r.n], [true, 0, 1], "sai lần đầu vào danh sách sai");
r = P.applyAnswer(r, 3, true, 2); eq([r.w, r.s], [true, 1], "đúng 1 lần vẫn còn");
r = P.applyAnswer(r, 3, false, 3); eq([r.w, r.s], [true, 0], "sai lại reset chuỗi");
r = P.applyAnswer(r, 3, true, 4); r = P.applyAnswer(r, 3, true, 5); eq([r.w, r.n], [false, 5], "đúng 2 lần liên tiếp thì bỏ");
r = P.applyAnswer(null, 1, true, 1); eq(r.w, false, "đúng ngay lần đầu không vào danh sách");
eq(P.parseItemId("n2-2026-07-m5-3-1"), { ex: "n2-2026-07", n: 5, no: "3-1" }, "parseItemId");
eq(P.daysTo(new Date(2026, 10, 24)), 12, "đếm ngược");
const ex = D[idx.exams[0].id];
const picks = {}; ex.mondai.forEach((m) => m.items.forEach((it, i) => { picks[it.id] = i % 2 ? it.answer : (it.answer % it.options.length) + 1; }));
const s = P.scoreExam(ex, picks);
eq(s.total + s.wrong.length, s.max, "scoreExam tổng khớp");
console.log(fail ? "CÓ " + fail + " LỖI" : "TẤT CẢ ĐẠT");
process.exit(fail ? 1 : 0);
