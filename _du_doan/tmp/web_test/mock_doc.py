"""Tạo dữ liệu giả đề dự đoán cho trang đọc (du-doan-thu + du_doan.js). Chỉ để thử, phải xóa sau khi test."""
import json, os

DATA = r"d:\N2\JLPT N2 - 32 đề web\data"
SRC = os.path.join(DATA, "n2-2026-07.js")
OUT_EXAM = os.path.join(DATA, "du-doan-thu.js")
OUT_IDX = os.path.join(DATA, "du_doan.js")
PREFIX = 'window.N2DATA["n2-2026-07"] = '

raw = open(SRC, encoding="utf-8").read()
d = json.loads(raw[raw.index(PREFIX) + len(PREFIX):].rstrip().rstrip(";"))

d["id"] = "du-doan-thu"
d["label"] = "Thử"
d["y"], d["m"] = 2026, 12
d["du_doan"] = True
d["ghi_chu"] = "Đề thử nghiệm tự động (dữ liệu giả, sẽ xóa)."

counts = {"moji": 0, "bunpou": 0, "dokkai": 0}
mondai_counts = {}
no = 0
for sec in d["sections"]:
    for mo in sec["mondai"]:
        keep = mo["qs"][:2]  # giữ 2 câu đầu mỗi mondai để nhẹ
        mo["qs"] = keep
        for q in keep:
            no += 1
            q["no"] = no
            q["id"] = "du-doan-thu-%d" % no
            if sec["key"] != "bunpou" or no % 2:
                q["src"] = {"de": "n2-2019-07", "label": "7/2019", "no": 12}
                q["ly_do"] = "Mô phỏng: câu thử, đã ra nhiều lần (dữ liệu giả)."
        counts[sec["key"]] += len(keep)
        mondai_counts[str(mo["n"])] = mondai_counts.get(str(mo["n"]), 0) + len(keep)

d["total"] = no
open(OUT_EXAM, "w", encoding="utf-8").write(
    'window.N2DATA = window.N2DATA || {};\nwindow.N2DATA["du-doan-thu"] = ' +
    json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")

idx = {"exams": [{"id": "du-doan-thu", "label": "Thử", "y": 2026, "m": 12, "total": no,
                  "counts": counts, "mondai": mondai_counts, "ghi_chu": d["ghi_chu"], "du_doan": True}]}
open(OUT_IDX, "w", encoding="utf-8").write(
    'window.N2DATA = window.N2DATA || {};\nwindow.N2DATA.__dudoan = ' + json.dumps(idx, ensure_ascii=False) + ";\n")
print("ok", no, counts)
