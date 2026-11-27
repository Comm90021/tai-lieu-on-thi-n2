import glob, json, os, re
from collections import Counter, defaultdict

TMP = r"d:\N2\_du_doan\tmp\nghe_chu_de"
ITEMS = os.path.join(TMP, "items.txt")
OUT = r"d:\N2\_du_doan\nhan\nghe_chu_de.json"

ENUM = {
    "boi_canh": "cong_ty truong_hoc cua_hang_dich_vu nha dien_thoai truyen_thong co_quan_cong su_kien_ngoai_troi giao_thong khac".split(),
    "quan_he": "dong_nghiep cap_tren_cap_duoi thay_tro ban_be gia_dinh khach_nhan_vien nguoi_la mot_nguoi_noi khac".split(),
    "chu_de": "cong_viec hoc_tap_nghien_cuu su_kien_chuan_bi mua_sam_dich_vu suc_khoe_the_thao nha_o_sinh_hoat du_lich_giai_tri cong_nghe_san_pham xa_hoi_moi_truong kinh_doanh_tiep_thi van_hoa_nghe_thuat thu_tuc_quy_dinh quan_he_giao_tiep khac".split(),
    "loai_cau_hoi": "lam_gi_truoc lam_gi_sau chon_mua_gi ly_do van_de_kho_khan dieu_quan_trong y_kien_cam_nghi chu_de_noi_dung so_luong_thoi_gian khac".split(),
}

# ids and mondai from items.txt
ids = {}
for line in open(ITEMS, encoding="utf-8"):
    parts = [p.strip() for p in line.split(" | ")]
    if len(parts) < 2:
        continue
    ids[parts[0]] = parts[1]  # e.g. 'm1'

merged = {}
dup = []
for f in sorted(glob.glob(os.path.join(TMP, "part_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for k, v in d.items():
        if k in merged:
            dup.append(k)
        merged[k] = v

problems = []
missing = [k for k in ids if k not in merged]
unknown = [k for k in merged if k not in ids]
if dup:
    problems.append(("duplicate", dup))
if missing:
    problems.append(("missing", missing))
if unknown:
    problems.append(("unknown", unknown))
for k, v in merged.items():
    for field, allowed in ENUM.items():
        if v.get(field) not in allowed:
            problems.append(("enum", k, field, v.get(field)))
    if v.get("so_nguoi") not in (1, 2, 3):
        problems.append(("so_nguoi", k, v.get("so_nguoi")))
    extra = set(v) - set(ENUM) - {"so_nguoi"}
    if extra:
        problems.append(("extra_keys", k, sorted(extra)))

print("total items:", len(ids), "labeled:", len(merged))
print("problems:", len(problems))
for p in problems[:60]:
    print(" ", p)

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({k: merged[k] for k in ids if k in merged}, fh, ensure_ascii=False, indent=1)
print("wrote", OUT)

# stats per mondai
stats = defaultdict(lambda: defaultdict(Counter))
for k, v in merged.items():
    m = ids.get(k, "?")
    for field in ("boi_canh", "quan_he", "chu_de", "loai_cau_hoi"):
        stats[m][field][v[field]] += 1
for m in sorted(stats):
    n = sum(stats[m]["boi_canh"].values())
    print(f"\n== {m} (n={n})")
    for field in ("boi_canh", "loai_cau_hoi", "quan_he", "chu_de"):
        top = stats[m][field].most_common(4)
        print(f"  {field}: " + ", ".join(f"{a}={b}" for a, b in top))
