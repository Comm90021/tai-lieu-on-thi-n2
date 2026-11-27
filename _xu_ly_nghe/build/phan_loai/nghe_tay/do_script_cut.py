"""Đo script có thể bị cụt trên DỮ LIỆU WEB: số chữ script / giây audio (Opus 25/11)."""
import json
import re
from pathlib import Path

D = Path(r"d:\N2\Luyen nghe N2\data")
rows, seen = [], set()
for f in sorted(D.glob("n2-*.js")):
    t = f.read_text(encoding="utf-8-sig")
    root = json.loads(t[t.index("= {") + 2:].rstrip().rstrip(";"))

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("script"), list) and "dur" in o:
                yield o
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)

    for it in walk(root):
        key = (it.get("audio"), json.dumps(it["script"], ensure_ascii=False))
        if key in seen:  # câu 2 câu hỏi dùng chung script → đếm 1 lần
            continue
        seen.add(key)
        text = "".join(str(s.get("ja", "")) for s in it["script"] if isinstance(s, dict))
        n = len(re.sub(r"\s", "", text))
        dur = float(it.get("dur") or 0)
        vi_empty = sum(1 for s in it["script"] if isinstance(s, dict) and not str(s.get("vi", "")).strip())
        rows.append((n / dur if dur else 0, it["id"], n, round(dur, 1), len(it["script"]), vi_empty))

rows.sort()
print("Tổng item (gộp câu dùng chung audio):", len(rows))
print("\n== 問題1/2/3/5 < 2.5 chữ/giây ==")
for r in rows:
    if "-m4-" not in r[1] and r[0] < 2.5:
        print(f"{r[0]:.2f}  {r[1]}  chữ={r[2]} dur={r[3]} dòng={r[4]} vi_trống={r[5]}")
print("\n== 問題4 < 1.2 chữ/giây ==")
for r in rows:
    if "-m4-" in r[1] and r[0] < 1.2:
        print(f"{r[0]:.2f}  {r[1]}  chữ={r[2]} dur={r[3]} dòng={r[4]} vi_trống={r[5]}")
vals = sorted(r[0] for r in rows if "-m4-" not in r[1])
print("\nTrung vị 問題1/2/3/5:", round(vals[len(vals) // 2], 2), "chữ/giây; dòng vi trống tổng:", sum(r[5] for r in rows))
