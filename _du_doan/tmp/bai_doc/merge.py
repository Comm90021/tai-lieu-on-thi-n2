import glob, json, os, re
from collections import Counter, defaultdict

BASE = r"d:\N2\_du_doan\tmp\bai_doc"
ITEMS = os.path.join(BASE, "items.txt")
OUT = r"d:\N2\_du_doan\nhan\bai_doc.json"

THE_LOAI = {"tieu_luan", "giai_thich", "nghi_luan", "thu_email", "thong_bao_huong_dan",
            "hoi_dap_tu_van", "tu_su", "khac"}
CHU_DE = {"giao_duc_hoc_tap", "cong_viec_kinh_doanh", "ngon_ngu_giao_tiep", "tam_ly_cam_xuc",
          "xa_hoi_van_hoa", "khoa_hoc_cong_nghe", "moi_truong_tu_nhien", "suc_khoe_doi_song",
          "nghe_thuat_sang_tao", "kinh_te_tieu_dung", "quan_he_con_nguoi", "khac"}
DANG_HOI = {"y_kien_tac_gia", "ly_do", "giai_thich_gach_chan", "chi_thi", "noi_dung_khop",
            "so_sanh_AB", "tim_thong_tin", "muc_dich_van_ban", "khac"}

# ---- expected keys from items.txt ----
exp_bai = {}   # key -> m
exp_cau = {}   # qid -> m
with open(ITEMS, encoding="utf-8") as fh:
    for line in fh:
        line = line.rstrip("\n")
        if not line.startswith("P "):
            continue
        key = line[2:line.index(" |")].strip()
        m = int(re.search(r"\| m(\d+) \|", line).group(1))
        exp_bai[key] = m
        if "| Q: " in line:
            qpart = line[line.index("| Q: ") + 4:]
            for qid in re.findall(r"(n2-\d{4}-\d{2}-\d+):", qpart):
                exp_cau[qid] = m

# ---- merge parts ----
bai = {}
cau = {}
parts = sorted(glob.glob(os.path.join(BASE, "part_*.json")))
for p in parts:
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh)
    for k, v in d.get("bai", {}).items():
        if k in bai:
            print("TRUNG bai:", k, p)
        bai[k] = v
    for k, v in d.get("cau", {}).items():
        if k in cau:
            print("TRUNG cau:", k, p)
        cau[k] = v

errors = []
# coverage
for k in exp_bai:
    if k not in bai:
        errors.append(f"thieu bai {k}")
for k in exp_cau:
    if k not in cau:
        errors.append(f"thieu cau {k}")
# unknown keys
for k in bai:
    if k not in exp_bai:
        errors.append(f"khoa bai la {k}")
for k in cau:
    if k not in exp_cau:
        errors.append(f"khoa cau la {k}")
# enums and mondai consistency
for k, v in bai.items():
    if k not in exp_bai:
        continue
    if v.get("the_loai") not in THE_LOAI:
        errors.append(f"the_loai sai {k}: {v.get('the_loai')}")
    if v.get("chu_de") not in CHU_DE:
        errors.append(f"chu_de sai {k}: {v.get('chu_de')}")
    if v.get("m") != exp_bai[k]:
        errors.append(f"m sai {k}: {v.get('m')} != {exp_bai[k]}")
for k, v in cau.items():
    if k not in exp_cau:
        continue
    if v.get("dang_hoi") not in DANG_HOI:
        errors.append(f"dang_hoi sai {k}: {v.get('dang_hoi')}")

print("so bai:", len(bai), "/", len(exp_bai))
print("so cau:", len(cau), "/", len(exp_cau))
if errors:
    print("LOI", len(errors))
    for e in errors[:60]:
        print(" -", e)
    raise SystemExit(1)

# ---- write ----
os.makedirs(os.path.dirname(OUT), exist_ok=True)
out = {"bai": {k: bai[k] for k in sorted(bai)}, "cau": {k: cau[k] for k in sorted(cau)}}
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("da ghi:", OUT)

# ---- stats ----
for m in range(9, 15):
    tl = Counter(v["the_loai"] for k, v in bai.items() if exp_bai[k] == m)
    cd = Counter(v["chu_de"] for k, v in bai.items() if exp_bai[k] == m)
    dh = Counter(v["dang_hoi"] for k, v in cau.items() if exp_cau[k] == m)
    nb = sum(1 for k in exp_bai if exp_bai[k] == m)
    nc = sum(1 for k in exp_cau if exp_cau[k] == m)
    print(f"\nMondai {m}: {nb} bai, {nc} cau")
    if tl:
        print("  the_loai:", tl.most_common(3))
        print("  chu_de:", cd.most_common(3))
    if dh:
        print("  dang_hoi:", dh.most_common(4))
