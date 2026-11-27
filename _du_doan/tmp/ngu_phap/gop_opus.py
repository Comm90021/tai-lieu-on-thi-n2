# Opus: gộp thêm biến thể CHỈ khác cách chia/viết (luật đặt trước), ghi đè nhan\ngu_phap.json, giữ bản cũ .truoc_gop_opus.json
import json, shutil, collections
P = r"d:\N2\_du_doan\nhan\ngu_phap.json"
GOP = {
    "〜おかげだ": "〜おかげで",
    "〜次第だ": "〜次第で",
    "〜による": "〜によって",
    "〜ており": "〜ている",
    "〜らしいので": "〜らしい",
    "〜のです": "〜のだ",
    "〜のである": "〜のだ",
    "〜こととなる": "〜ことになる",
    "〜とすると": "〜としたら",
}
shutil.copyfile(P, P.replace(".json", ".truoc_gop_opus.json"))
d = json.load(open(P, encoding="utf-8"))
n = 0
for k, v in d.items():
    if v.get("diem_np") in GOP:
        print(k, v["diem_np"], "->", GOP[v["diem_np"]])
        v["diem_np"] = GOP[v["diem_np"]]
        n += 1
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
c = collections.Counter(v["diem_np"] for v in d.values())
print("doi", n, "muc; so diem_np khac nhau:", len(c), "; tong", sum(c.values()))
print("phan bo so lan:", sorted(collections.Counter(c.values()).items()))
