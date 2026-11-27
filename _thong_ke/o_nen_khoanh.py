"""Bảng "bí thì khoanh ô nào": tỷ lệ từng ô theo dạng, nửa đầu / nửa sau / 6 kỳ gần nhất (Opus 25/11)."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import thong_ke as T  # noqa: E402

GAN = ("2023-12", "2024-07", "2024-12", "2025-07", "2025-12", "2026-07")
qs, kinds, _, _ = T.load()
cnt = defaultdict(lambda: {"dau": Counter(), "sau": Counter(), "gan": Counter(), "all": Counter()})
for q in qs:
    c = cnt[q.dang]
    c["all"][q.ans] += 1
    c[q.nua][q.ans] += 1
    if q.ky in GAN:
        c["gan"][q.ans] += 1


def pct(counter, k):
    n = sum(counter.values())
    return [round(100 * counter.get(p, 0) / n) if n else 0 for p in range(1, k + 1)], n


def order(code):
    return (code[0] != "D", int(code[1:]))


rows = []
for code in sorted(cnt, key=order):
    k = 3 if code == "N4" else 4
    c = cnt[code]
    p_dau, n_dau = pct(c["dau"], k)
    p_sau, n_sau = pct(c["sau"], k)
    p_gan, n_gan = pct(c["gan"], k)
    p_all, n_all = pct(c["all"], k)
    base = 100 / k
    # ô khuyên: tốt nhất theo tổng (nửa đầu + nửa sau); phá hòa bằng 6 kỳ gần nhất
    best = max(range(k), key=lambda i: (p_all[i], p_gan[i])) + 1
    i = best - 1
    if p_dau[i] >= base + 4 and p_sau[i] >= base + 4:
        muc = "rõ"          # hơn ngẫu nhiên ở cả hai nửa
    elif p_dau[i] >= base + 1 and p_sau[i] >= base + 1:
        muc = "nhẹ"         # nhỉnh hơn chút ở cả hai nửa
    else:
        muc = "ngang"       # coi như ngẫu nhiên
    # ô nên tránh: thấp nhất cả hai nửa
    worst = [p + 1 for p in range(k) if p_dau[p] <= base - 5 and p_sau[p] <= base - 5]
    rows.append(dict(dang=code, ja=kinds[code]["ja"], vi=kinds[code]["vi"], k=k, o=best, muc=muc, tranh=worst,
                     dau=p_dau, sau=p_sau, gan=p_gan, tong=p_all, n=[n_dau, n_sau, n_gan, n_all]))

Path(__file__).with_name("o_nen_khoanh.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
for r in rows:
    print(f"{r['dang']:4s} {r['ja']:12s} → ô {r['o']} [{r['muc']:5s}] tránh {r['tranh']} | "
          f"đầu {r['dau']} sau {r['sau']} gần {r['gan']} | n {r['n']}")
