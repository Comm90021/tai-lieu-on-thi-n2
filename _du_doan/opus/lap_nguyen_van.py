# Opus: tự dò câu lặp NGUYÊN VĂN (đọc m1–m8: câu đề + bộ phương án giống hệt; nghe: câu nói 問題4 giống hệt)
import json, glob, os, re, unicodedata, html
from collections import defaultdict

def load(p):
    t = open(p, encoding="utf-8").read()
    return json.loads(t[t.index("= {", re.search(r"N2(?:DATA|NGHE)\[", t).start()) + 2:].rstrip().rstrip(";"))

def chuan(x):
    x = html.unescape(re.sub(r"<[^>]+>", "", x or ""))
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", x))

sig = defaultdict(list)
for p in sorted(glob.glob(r"d:\N2\JLPT N2 - 32 đề web\data\n2-*.js")):
    d = load(p)
    for s in d["sections"]:
        for m in s["mondai"]:
            if m["n"] > 8:
                continue
            for q in m["qs"]:
                k = (m["n"], chuan(q["s"]), tuple(sorted(chuan(o["t"]) for o in q["o"])))
                sig[k].append(f"{d['label']} 問題{m['n']} câu {q['no']}")
dup = [(k, v) for k, v in sig.items() if len({x.split(' ')[0] for x in v}) > 1]
print("Đọc — trùng nguyên văn:", len(dup))
for k, v in dup:
    print("  ", " = ".join(v), "|", k[1][:40])
pm = defaultdict(list)
for p in sorted(glob.glob(r"d:\N2\JLPT N2 - 32 đề web\data\nghe\n2-*.js")):
    d = load(p)
    for m in d["mondai"]:
        if m["n"] == 4:
            for it in m["items"]:
                pm[chuan(it["question_ja"]).rstrip("。?？")].append(f"{d['label']} 問題4 câu {it['no']}")
dn = [(k, v) for k, v in pm.items() if len(v) > 1 and len(k) > 6]
print("Nghe 問題4 — câu mở đầu trùng:", len(dn))
for k, v in dn:
    print("  ", " = ".join(v), "|", k[:40])
