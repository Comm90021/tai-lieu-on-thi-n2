# Opus: bảng cụ thể — mỗi kỳ lấy lại bao nhiêu khóa của kỳ cách 1, 2, 3 lượt trước nó
import json, re, unicodedata, html
from collections import defaultdict
N = r"d:\N2\_du_doan\nhan"

def chuan(x):
    x = html.unescape(re.sub(r"<[^>]+>", "", x or "")).replace("～", "")
    x = re.sub(r"\s+", "", unicodedata.normalize("NFKC", x))
    return x.translate(str.maketrans("", "", "〜・"))

def keys(fname, field):
    d = json.load(open(f"{N}\\{fname}", encoding="utf-8"))
    out, show = defaultdict(set), {}
    for qid, v in d.items():
        k = chuan(v.get(field))
        if k:
            out[qid[:10]].add(k); show[k] = v[field]
    ids = sorted(out)
    return ids, [out[i] for i in ids], show

res = {}
for kind, f, field in (("L4", "nghe_m4.json", "bieu_hien"), ("V", "tu_vung.json", "lemma"), ("G", "ngu_phap.json", "diem_np")):
    ids, K, show = keys(f, field)
    assert len(ids) == 32, len(ids)
    rows, tong = [], [0, 0, 0, 0]
    for t in range(16, 32):
        lag = [len(K[t] & K[t - d]) for d in (1, 2, 3)]
        base = sum(len(K[t] & K[s]) for s in range(0, t - 3)) / (t - 3)
        tong = [a + b for a, b in zip(tong, lag + [base])]
        rows.append(dict(ky=ids[t][3:], n=len(K[t]), cach1=lag[0], cach2=lag[1], cach3=lag[2], tb_ky_xa=round(base, 2),
                         vd_cach3=[show[k] for k in sorted(K[t] & K[t - 3])]))
    res[kind] = dict(theo_ky=rows, tong16=dict(cach1=tong[0], cach2=tong[1], cach3=tong[2], tb_ky_xa=round(tong[3], 1)))
    print(kind, "16 kỳ 2018-07..2026-07: tổng chung với kỳ cách 1/2/3 =", tong[:3], "| một kỳ xa (≥4) trung bình:", round(tong[3], 1))
    if kind == "L4":
        for r in rows:
            print("  ", r["ky"], f"cách1={r['cach1']} cách2={r['cach2']} cách3={r['cach3']} (kỳ xa TB {r['tb_ky_xa']})", r["vd_cach3"])
json.dump(res, open(r"d:\N2\_du_doan\opus\nhip.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
