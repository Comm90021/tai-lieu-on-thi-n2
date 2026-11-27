# Opus: kiểm chứng ngược luật nhịp 問題4 (đẩy xuống khóa ra ở t-1, t-2; cộng điểm khóa ra ở t-3) so với tần suất thuần
import json, re, unicodedata, html
from collections import defaultdict, Counter

def chuan(x):
    x = html.unescape(re.sub(r"<[^>]+>", "", x or "")).replace("～", "")
    x = re.sub(r"\s+", "", unicodedata.normalize("NFKC", x))
    return x.translate(str.maketrans("", "", "〜・"))

d = json.load(open(r"d:\N2\_du_doan\nhan\nghe_m4.json", encoding="utf-8"))
by = defaultdict(set); show = {}
for k, v in d.items():
    c = chuan(v["bieu_hien"])
    if c:
        by[k[:10]].add(c); show[c] = v["bieu_hien"]
ids = sorted(by); K = [by[i] for i in ids]

def rank(t, bonus3=0, nhip=False):
    cnt, last, seen = Counter(), {}, defaultdict(set)
    for s in range(t):
        for k in K[s]:
            cnt[k] += 1; last[k] = s; seen[k].add(s)
    def sc(k):
        x = cnt[k]
        if nhip:
            if seen[k] & {t - 1, t - 2}:
                x -= 100
            elif t - 3 in seen[k]:
                x += bonus3
        return (-x, -last[k], k)
    return sorted(cnt, key=sc)

for name, kw in (("tần suất (S1)", {}), ("S1 + đẩy xuống t-1,t-2", dict(nhip=True)),
                 ("S1 + nhịp, +3 cho t-3", dict(nhip=True, bonus3=3))):
    for lo, hi, ten in ((22, 27, "thẩm định 12/2021–12/2023"), (27, 32, "giữ lại 7/2024–7/2026")):
        hit = tot = 0
        for t in range(lo, hi):
            top = rank(t, **kw)[:44]
            hit += len(set(top) & K[t]); tot += len(K[t])
        print(f"{name:28s} {ten}: {hit}/{tot} = {hit/tot:.1%}")
top = rank(32, nhip=True, bonus3=3)[:44]
print("12/2026 top 20 (nhịp):", [show[k] for k in top[:20]])
