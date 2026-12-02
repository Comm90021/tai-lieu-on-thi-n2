"""Xuất văn bản lựa chọn của mọi câu nghe từng gắn ảnh (02/12/2026) -> _xu_ly_nghe/anh_nghe_van_ban.md"""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from build_web import PICTURE
D = r"d:\N2\JLPT N2 - 32 đề web\data\nghe"
SRC = r"d:\N2\_xu_ly_nghe\build\items"
out = ["# Văn bản các câu nghe có ảnh (rà 02/12/2026)", "",
       "Loại **chữ** = ảnh chỉ là chụp chữ → đã bỏ ảnh, hiện lựa chọn bằng chữ. Loại **hình** = lựa chọn là hình vẽ → giữ ảnh (đã cắt gọn) + nút chọn.", ""]
n_t = n_h = 0
for f in sorted(glob.glob(SRC + r"\n2-*.json")):
    if os.path.basename(f).count(".") != 1: continue
    src = json.load(open(f, encoding="utf8"))
    t = open(os.path.join(D, os.path.basename(f)[:-5] + ".js"), encoding="utf8").read()
    web = json.loads(t[t.index("= {") + 2:].rstrip().rstrip(";"))
    wi = {it["id"]: it for m in web["mondai"] for it in m["items"]}
    for m in src["mondai"]:
        for it in m["items"]:
            if not any(o.get("img") for o in it.get("options") or []): continue
            w = wi[it["id"]]; pic = (src["id"], m["n"], str(it["no"])) in PICTURE
            n_h += pic; n_t += not pic
            out.append(f"## {src['label']} · 問題{m['n']} · {it['no']}番 — {'hình' if pic else 'chữ'} · đáp án {w['answer']}")
            if w.get("question_ja"): out.append(f"Câu hỏi: {w['question_ja']}")
            for o in w["options"]:
                out.append(f"{o['so']}. {o['text']}" + (f" — {o['vi']}" if o.get("vi") else ""))
            if pic: out.append(f"Ảnh: `{w['options'][0]['img']}`")
            out.append("")
out.insert(4, f"Tổng: {n_t + n_h} câu · chữ {n_t} · hình {n_h}.\n")
open(r"d:\N2\_xu_ly_nghe\anh_nghe_van_ban.md", "w", encoding="utf8").write("\n".join(out))
print(n_t, n_h)
