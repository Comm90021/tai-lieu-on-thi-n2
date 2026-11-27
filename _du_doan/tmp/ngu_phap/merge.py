import json, glob, os, re, collections

TMP = r"d:\N2\_du_doan\tmp\ngu_phap"
OUT = r"d:\N2\_du_doan\nhan\ngu_phap.json"
ITEMS = os.path.join(TMP, "items.txt")

LOAI = {"mau_cau", "kinh_ngu", "tro_tu", "lien_tu", "chi_thi", "pho_tu", "the_dong_tu", "tu_vung", "khac"}
NHOM = {"thoi_diem_trinh_tu", "nguyen_nhan_ly_do", "dieu_kien_gia_dinh", "nhuong_bo_doi_lap", "muc_dich",
        "so_sanh_muc_do", "gioi_han_pham_vi", "them_vao_lien_quan", "quan_diem_danh_gia", "ket_luan_ket_qua",
        "kha_nang", "nghia_vu_cam_doan_khuyen", "y_chi_du_dinh", "phong_doan_truyen_dat", "cam_xuc_nhan_manh",
        "kinh_ngu", "lien_ket_van_ban", "dinh_nghia_chu_de", "cach_thuc_phuong_tien", "khac"}
CAP = {"N1", "N2", "N3", "N4", "khac"}

# Bang gop cac bien the cung mot diem (chi gop cung nghia, khac cach viet)
GOP = {
    "〜ようならば": "〜ようであれば",
    "〜こともない": "〜ことはない",
    "〜せてもらう": "〜させてもらう",
    "ご〜申し上げる": "お〜申し上げる",
    "お越しいただく": "お越しくださる",
    "〜らしく": "〜らしい",
    "〜ならば": "〜なら",
    "〜もいれば": "〜もあれば",
    "〜する上で": "〜の上で",
    "〜ことを考えると": "〜を考えると",
    "〜ませんように": "〜ますように",
}

# 1. doc cac part
merged = {}
for fp in sorted(glob.glob(os.path.join(TMP, "part_*.json"))):
    with open(fp, encoding="utf-8") as f:
        d = json.load(f)
    for k, v in d.items():
        if k in merged:
            raise SystemExit("TRUNG ID: " + k + " trong " + fp)
        merged[k] = v

# 2. doi chieu voi items.txt
item_ids = []
item_m = {}
for line in open(ITEMS, encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    parts = line.split(" | ")
    item_ids.append(parts[0])
    item_m[parts[0]] = int(parts[1][1:])

missing = [i for i in item_ids if i not in merged]
extra = [i for i in merged if i not in item_m]
print("so items:", len(item_ids), " so muc da gan nhan:", len(merged))
print("thieu:", len(missing), missing[:20])
print("la:", len(extra), extra[:20])
if missing or extra:
    raise SystemExit("Loi: thieu hoac la id")

# 3. kiem enum, m, diem_np
errs = []
for i in item_ids:
    v = merged[i]
    if v.get("m") != item_m[i]:
        errs.append((i, "m khong khop", v.get("m"), item_m[i]))
    if v.get("loai") not in LOAI:
        errs.append((i, "loai", v.get("loai")))
    if v.get("nhom") not in NHOM:
        errs.append((i, "nhom", v.get("nhom")))
    if v.get("cap") not in CAP:
        errs.append((i, "cap", v.get("cap")))
    if not (v.get("diem_np") or "").strip():
        errs.append((i, "diem_np rong"))
if errs:
    for e in errs[:50]:
        print("LOI", e)
    raise SystemExit("Loi enum")

# 4. ap bang gop
before = collections.Counter(merged[i]["diem_np"] for i in item_ids)
applied = collections.Counter()
for i in item_ids:
    dn = merged[i]["diem_np"]
    if dn in GOP:
        merged[i]["diem_np"] = GOP[dn]
        applied[dn] += 1
after = collections.Counter(merged[i]["diem_np"] for i in item_ids)

with open(os.path.join(TMP, "gop.json"), "w", encoding="utf-8") as f:
    json.dump(GOP, f, ensure_ascii=False, indent=1)

# 5. ghi file nhan
os.makedirs(os.path.dirname(OUT), exist_ok=True)
out = {i: merged[i] for i in item_ids}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# 6. bao cao
print("diem_np khac nhau truoc gop:", len(before), " sau gop:", len(after))
print("ap gop (so muc bi doi):", sum(applied.values()))
print("\nTOP 30 diem_np:")
for dn, c in after.most_common(30):
    print(c, dn)
print("\nBANG m x loai:")
tbl = collections.Counter((item_m[i], merged[i]["loai"]) for i in item_ids)
loais = sorted(LOAI)
print("m\t" + "\t".join(loais))
for m in (7, 8, 9):
    print(str(m) + "\t" + "\t".join(str(tbl[(m, l)]) for l in loais))
print("\nSo lan 'khac' o nhom:", sum(1 for i in item_ids if merged[i]["nhom"] == "khac"))

with open(os.path.join(TMP, "danh_muc.txt"), "w", encoding="utf-8", newline="\n") as f:
    for dn, c in after.most_common():
        f.write("%d\t%s\n" % (c, dn))
