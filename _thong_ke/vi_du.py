"""Lấy ví dụ thật cho 3 mẹo: đếm ô, phương án trung tâm (đọc hiểu), bẫy lặp từ (nghe 問題4). Opus 25/11."""
import difflib
import json
import re
from pathlib import Path

ROOT = Path(r"d:\N2")


def load(folder, ky):
    t = (ROOT / folder / f"n2-{ky}.js").read_text(encoding="utf-8-sig")
    return json.loads(re.search(r"\]\s*=\s*(\{.*\})\s*;?\s*$", t, re.S)[1])


def clean(s):
    return re.sub(r"<[^>]+>|\s", "", s or "")


# 1) Đáp án từng mondai phần 文字・語彙 + 文法 của 2 kỳ gần nhất
for ky in ("2026-07", "2025-12"):
    d = load("JLPT N2 - 32 đề web/data", ky)
    print(f"\n== {ky} đáp án ==")
    for sec in d["sections"]:
        for m in sec["mondai"]:
            if m["n"] <= 9:
                print(f"  問題{m['n']:<2} {m['ja']:<10} {[q['a'] for q in m['qs']]}")

# 2) Đọc hiểu: ví dụ phương án trung tâm đúng, lạc loài sai
print("\n== Ví dụ phương án trung tâm (đọc hiểu) ==")
shown = 0
for ky in ("2024-07", "2023-07", "2022-12", "2019-07"):
    d = load("JLPT N2 - 32 đề web/data", ky)
    for sec in d["sections"]:
        for m in sec["mondai"]:
            if m["n"] not in (10, 11):
                continue
            for q in m["qs"]:
                opts = [clean(o["t"]) for o in q["o"]]
                sim = [sum(difflib.SequenceMatcher(None, a, b).ratio() for j, b in enumerate(opts) if j != i) / 3
                       for i, a in enumerate(opts)]
                hi, lo = max(range(4), key=sim.__getitem__), min(range(4), key=sim.__getitem__)
                if hi + 1 == q["a"] and max(sim) - min(sim) > 0.12 and shown < 3:
                    shown += 1
                    print(f"\n  {ky} 問題{m['n']} câu {q['no']} | đáp án {q['a']} | câu hỏi: {clean(q['s'])}")
                    for i, o in enumerate(q["o"]):
                        tag = "TRUNG TÂM" if i == hi else ("LẠC LOÀI" if i == lo else "")
                        print(f"    {i + 1}. {clean(o['t'])}  [giống={sim[i]:.2f}] {tag}  — {o.get('m', '')}")

# 3) Nghe 問題4: bẫy lặp từ
print("\n== Ví dụ nghe 問題4 (bẫy lặp từ) ==")
shown = 0
for ky in ("2024-12", "2023-12", "2022-07", "2021-12", "2020-12"):
    d = load("JLPT N2 - 32 đề web/data/nghe", ky)
    for m in d["mondai"]:
        if m["n"] != 4:
            continue
        for it in m["items"]:
            lines = [l for l in it["script"] if l["sp"] != "ナ"]
            if not lines or shown >= 3:
                continue
            say = clean(lines[0]["ja"])
            grams = {say[i:i + 2] for i in range(len(say) - 1)}
            opts = [clean(o["text"]) for o in it["options"]]
            lap = [sum(o[i:i + 2] in grams for i in range(len(o) - 1)) / max(1, len(o) - 1) for o in opts]
            hi = max(range(3), key=lap.__getitem__)
            lo = min(range(3), key=lap.__getitem__)
            if lo + 1 == it["answer"] and lap[hi] >= 0.3:
                shown += 1
                print(f"\n  {ky} 問題4 {it['no']} | đáp án {it['answer']} | câu nói: {say}")
                for i, o in enumerate(it["options"]):
                    tag = "LẶP NHIỀU (bẫy)" if i == hi else ("ÍT LẶP" if i == lo else "")
                    print(f"    {i + 1}. {clean(o['text'])} [lặp={lap[i]:.2f}] {tag} — {o.get('vi', '')}")
