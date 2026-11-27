"""Tạm: nhân bản du-doan-thu thành du-doan-chot để thử khu trang chủ. Phải xóa sau khi test."""
import json

SRC = r"d:\N2\_xu_ly_nghe\build\items\du-doan-thu.json"
DST = r"d:\N2\_xu_ly_nghe\build\items\du-doan-chot.json"

d = json.load(open(SRC, encoding="utf-8"))
d["id"] = "du-doan-chot"
d["label"] = "Đề chốt"
for m in d["mondai"]:
    for it in m["items"]:
        it["id"] = it["id"].replace("du-doan-thu", "du-doan-chot")
json.dump(d, open(DST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", DST)
