import json, glob, os, re
from collections import defaultdict, Counter

TMP = r"d:\N2\_du_doan\tmp\tu_vung"
ITEMS = os.path.join(TMP, "items.txt")
OUT = r"d:\N2\_du_doan\nhan\tu_vung.json"

TU_LOAI = {"danh_tu", "danh_tu_suru", "dong_tu", "tinh_tu_i", "tinh_tu_na", "pho_tu",
           "tu_tuong_thanh", "cum_tu", "tien_to", "hau_to", "khac"}
NGUON = {"kango", "wago", "gairaigo", "hon_hop"}
NHOM = {"cong_viec_kinh_doanh", "hoc_tap_giao_duc", "doi_song_sinh_hoat", "suc_khoe_co_the",
        "cam_xuc_tinh_cach", "giao_tiep_ngon_ngu", "xa_hoi_hanh_chinh", "tu_nhien_moi_truong",
        "khoa_hoc_ky_thuat", "van_hoa_giai_tri", "giao_thong_dia_diem", "hanh_dong_thao_tac",
        "trang_thai_tinh_chat", "muc_do_so_luong_thoi_gian", "truu_tuong_logic", "khac"}
KIEU = {"on", "kun", "hon_hop", "dac_biet"}
REQ = ["m", "lemma", "doc", "tu_loai", "nguon_goc", "nhom", "kieu_doc", "nghia", "phu"]

# ids in items.txt
item_ids = {}
with open(ITEMS, encoding="utf-8") as f:
    for line in f:
        line = line.rstrip("\n")
        if not line.strip():
            continue
        parts = line.split(" | ")
        iid = parts[0].strip()
        m = int(parts[1].strip()[1:])
        item_ids[iid] = m

# load parts
merged = {}
src_of = {}
errors = []
for fp in sorted(glob.glob(os.path.join(TMP, "part_*.json"))):
    with open(fp, encoding="utf-8") as f:
        d = json.load(f)
    for k, v in d.items():
        if k in merged:
            errors.append(f"DUP id {k} in {os.path.basename(fp)} and {src_of[k]}")
            continue
        merged[k] = v
        src_of[k] = os.path.basename(fp)

# checks
missing = [i for i in item_ids if i not in merged]
extra = [i for i in merged if i not in item_ids]
if missing:
    errors.append(f"MISSING {len(missing)}: {missing[:20]}")
if extra:
    errors.append(f"EXTRA {len(extra)}: {extra[:20]}")

for k, v in merged.items():
    if k not in item_ids:
        continue
    for r in REQ:
        if r not in v:
            errors.append(f"{k}: thieu truong {r}")
    if any(r not in v for r in REQ):
        continue
    m = item_ids[k]
    if v["m"] != m:
        errors.append(f"{k}: m={v['m']} != {m}")
    if not str(v["lemma"]).strip():
        errors.append(f"{k}: lemma rong")
    if not str(v["doc"]).strip():
        errors.append(f"{k}: doc rong")
    if v["tu_loai"] not in TU_LOAI:
        errors.append(f"{k}: tu_loai '{v['tu_loai']}' khong hop le")
    if v["nguon_goc"] not in NGUON:
        errors.append(f"{k}: nguon_goc '{v['nguon_goc']}' khong hop le")
    if v["nhom"] not in NHOM:
        errors.append(f"{k}: nhom '{v['nhom']}' khong hop le")
    if m in (1, 2):
        if v["kieu_doc"] not in KIEU:
            errors.append(f"{k}: kieu_doc '{v['kieu_doc']}' phai thuoc enum (m{m})")
    else:
        if v["kieu_doc"] != "":
            errors.append(f"{k}: kieu_doc phai rong (m{m})")
    if m == 5 and v["phu"] == "":
        pass  # phu m5 nen co, kiem tra mem
    if m not in (3, 5) and v["phu"] != "" and m != 3:
        errors.append(f"{k}: phu phai rong (m{m})")

# consistency: same lemma -> same tu_loai / nhom
by_lemma = defaultdict(list)
for k, v in merged.items():
    if k in item_ids and "lemma" in v:
        by_lemma[v["lemma"]].append((k, v))
conflicts = []
for lem, lst in by_lemma.items():
    tl = {v["tu_loai"] for _, v in lst if "tu_loai" in v}
    nh = {v["nhom"] for _, v in lst if "nhom" in v}
    if len(tl) > 1 or len(nh) > 1:
        conflicts.append((lem, sorted(tl), sorted(nh), [k for k, _ in lst]))

print("TOTAL items:", len(item_ids), "parts entries:", len(merged))
print("ERRORS:", len(errors))
for e in errors[:80]:
    print("  ", e)
print("CONFLICTS (same lemma):", len(conflicts))
for lem, tl, nh, ids in conflicts[:80]:
    print("  ", lem, tl, nh, ids[:4])

if not errors and not conflicts:
    out = {k: merged[k] for k in sorted(item_ids, key=lambda x: (x))}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("WROTE", OUT)

# stats
cnt = Counter()
for k, v in merged.items():
    if k in item_ids:
        cnt[(v.get("m"), v.get("tu_loai"))] += 1
print("STATS m x tu_loai:")
for (m, t), c in sorted(cnt.items(), key=lambda x: (x[0][0] or 0, str(x[0][1]))):
    print(f"  m{m} {t}: {c}")
khac = sum(1 for k, v in merged.items() if k in item_ids and v.get("nhom") == "khac")
print("nhom=khac:", khac)
