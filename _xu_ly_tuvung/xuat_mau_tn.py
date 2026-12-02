"""Xuất mẫu câu trắc nghiệm ra markdown để soát. py xuat_mau_tn.py <số/loại> <seed> <tiền tố>"""
import json, random, sys
from pathlib import Path
S = Path(r"d:\N2\Tu vung N2\data")
def js(f):
    t = (S / f).read_text(encoding="utf-8"); return json.loads(t[t.index("{"):t.rindex("}") + 1])
TV, TN = js("tuvung.js"), js("tracnghiem.js")
W = TV["words"]; n, seed, pre = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
def show(kind, o):
    if isinstance(o, int):
        w = W[o]; return (w[3] if kind == "nghia" else f"{w[0]}（{w[1]}）: {w[3]}")
    return o
for kind in ("doc", "nghia", "dong", "trai"):
    rng = random.Random(seed); items = rng.sample(TN[kind], n); out = []
    for q in items:
        w = W[q[0]]
        out.append(f"## {kind}|{w[0]}|{w[1]}\nTừ hỏi: {w[0]}（{w[1]}） — {w[3]}" + (f" · đồng nghĩa nguồn: {w[4]}" if kind == "dong" else "") + (f" · trái nghĩa nguồn: {w[5]}" if kind == "trai" else ""))
        out.append(f"- ĐÁP ÁN: {show(kind, q[1])}")
        for d in q[2]: out.append(f"- nhiễu: {show(kind, d)}")
        out.append("")
    Path(rf"d:\N2\_xu_ly_tuvung\soat\{pre}_{kind}.md").write_text("\n".join(out), encoding="utf-8")
print("ok")
