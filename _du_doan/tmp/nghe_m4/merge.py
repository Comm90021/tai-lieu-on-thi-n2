import glob, json, os, re, collections

TMP = r"d:\N2\_du_doan\tmp\nghe_m4"
ITEMS = os.path.join(TMP, "items.txt")
OUT = r"d:\N2\_du_doan\nhan\nghe_m4.json"
DANH_MUC = os.path.join(TMP, "danh_muc.txt")

CHUC = {"nho_va", "xin_phep", "moi_ru_de_nghi", "xin_loi", "cam_on", "khen_ngoi",
        "phan_nan_trach", "thong_bao_ke", "hoi_y_kien", "than_tho_cam_than",
        "khuyen_canh_bao", "xa_giao", "hoi_xac_nhan", "khac"}
LOAI = {"ngu_phap", "thanh_ngu", "kinh_ngu", "tu_vung", "khong"}
BAY = {"lap_tu", "hieu_nguoc", "sai_vai", "sai_thoi_diem", "lac_de", "khac"}

# chi chuan hoa chinh ta (khac cach viet, khong khac nghia)
SPELL = {"〜ざるをえない": "〜ざるを得ない"}

ids = []
with open(ITEMS, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            ids.append(line.split(" | ")[0].strip())
idset = set(ids)
print("so id trong items.txt:", len(ids), "unique:", len(idset))

merged = {}
dup = []
for path in sorted(glob.glob(os.path.join(TMP, "part_*.json"))):
    with open(path, encoding="utf-8") as f:
        part = json.load(f)
    for k, v in part.items():
        if k in merged:
            dup.append(k)
        merged[k] = v
if dup:
    print("TRUNG ID giua cac part:", dup)

errors = []
out = {}
for k in ids:
    if k not in merged:
        errors.append("THIEU " + k)
        continue
    v = dict(merged[k])
    for key in ("chuc_nang", "bieu_hien", "loai_bh", "kinh_ngu", "bay", "nghia"):
        if key not in v:
            errors.append(f"{k} thieu truong {key}")
    if v.get("chuc_nang") not in CHUC:
        errors.append(f"{k} chuc_nang sai: {v.get('chuc_nang')}")
    if v.get("loai_bh") not in LOAI:
        errors.append(f"{k} loai_bh sai: {v.get('loai_bh')}")
    if v.get("bay") not in BAY:
        errors.append(f"{k} bay sai: {v.get('bay')}")
    if not isinstance(v.get("kinh_ngu"), bool):
        errors.append(f"{k} kinh_ngu khong phai bool")
    bh = v.get("bieu_hien", "")
    if bh == "" and v.get("loai_bh") != "khong":
        errors.append(f"{k} bieu_hien rong nhung loai_bh != khong")
    if bh != "" and v.get("loai_bh") == "khong":
        errors.append(f"{k} co bieu_hien nhung loai_bh = khong")
    v["bieu_hien"] = SPELL.get(bh, bh)
    out[k] = {kk: v[kk] for kk in ("chuc_nang", "bieu_hien", "loai_bh", "kinh_ngu", "bay", "nghia")}

for k in merged:
    if k not in idset:
        errors.append("ID LA " + k)

if errors:
    print("LOI:")
    for e in errors:
        print("  ", e)
else:
    print("kiem tra: khong loi")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("da ghi", OUT, len(out), "muc")

cc = collections.Counter(v["chuc_nang"] for v in out.values())
lc = collections.Counter(v["loai_bh"] for v in out.values())
bc = collections.Counter(v["bieu_hien"] for v in out.values() if v["bieu_hien"])
kc = sum(1 for v in out.values() if v["kinh_ngu"])
print("\nchuc_nang:")
for k, n in cc.most_common():
    print(f"  {k}: {n}")
print("loai_bh:")
for k, n in lc.most_common():
    print(f"  {k}: {n}")
print("kinh_ngu true:", kc, "/", len(out))
print("\ntop 20 bieu_hien:")
for k, n in bc.most_common(20):
    print(f"  {n}\t{k}")

with open(DANH_MUC, "w", encoding="utf-8") as f:
    f.write("# bieu_hien da dung (so lan | chuoi)\n")
    for k, n in bc.most_common():
        f.write(f"{n}\t{k}\n")
print("\nda ghi danh_muc:", DANH_MUC, len(bc), "bieu_hien khac nhau")
