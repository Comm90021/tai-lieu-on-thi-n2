"""Tạo dữ liệu giả đề dự đoán cho trang nghe. Chỉ để thử, phải xóa sau khi test."""
import json, os, copy

SRC = r"d:\N2\_xu_ly_nghe\build\items\n2-2026-07.json"
DST = r"d:\N2\_xu_ly_nghe\build\items\du-doan-thu.json"

d = json.load(open(SRC, encoding="utf-8"))
out = {
    "id": "du-doan-thu",
    "ky": "2026-12",
    "label": "Thử",
    "status": dict(d["status"]),
    "du_doan": True,
    "ghi_chu": "Đề thử nghiệm tự động (dữ liệu giả).",
    "mondai": [],
}
for m in d["mondai"]:
    if m["n"] not in (1, 4):
        continue
    nm = copy.deepcopy(m)
    nm["items"] = nm["items"][:3]
    for i, it in enumerate(nm["items"]):
        it["id"] = "du-doan-thu-m%d-%s" % (nm["n"], it["no"])
        it["src"] = {"id": "n2-2026-07-m%d-%s" % (nm["n"], it["no"]), "ky": "2026-07",
                     "label": "7/2026", "n": nm["n"], "no": it["no"]}
        it["ly_do"] = "Mô phỏng: câu này được chọn làm câu thử (dữ liệu giả)."
    out["mondai"].append(nm)

json.dump(out, open(DST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", DST, [len(m["items"]) for m in out["mondai"]])
