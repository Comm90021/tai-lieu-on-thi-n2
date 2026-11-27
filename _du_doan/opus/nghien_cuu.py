# Opus — nghiên cứu độc lập quy luật ra đề N2 (không dùng số của Codex; chỉ dùng dữ liệu gốc + nhãn)
import json, glob, os, re, random, unicodedata, html, math
from collections import Counter, defaultdict
from itertools import combinations

R = r"d:\N2\JLPT N2 - 32 đề web\data"
L = r"d:\N2\JLPT N2 - 32 đề web\data\nghe"
N = r"d:\N2\_du_doan\nhan"
OUT = r"d:\N2\_du_doan\opus\ket_qua.json"
rng = random.Random(20261125)
PERM = 5000


def load(p):
    t = open(p, encoding="utf-8").read()
    return json.loads(t[t.index("= {", re.search(r"N2(?:DATA|NGHE)\[", t).start()) + 2:].rstrip().rstrip(";"))


def chuan(x):
    x = html.unescape(re.sub(r"<[^>]+>", "", x or "")).replace("～", "")
    x = re.sub(r"\s+", "", unicodedata.normalize("NFKC", x))
    return x.translate(str.maketrans("", "", "〜・"))


doc = [load(p) for p in sorted(glob.glob(os.path.join(R, "n2-*.js")))]
nghe = [load(p) for p in sorted(glob.glob(os.path.join(L, "n2-*.js")))]
assert [d["id"] for d in doc] == [d["id"] for d in nghe] and len(doc) == 32
IDS = [d["id"] for d in doc]
LAB = [d["label"] for d in doc]
MON = [int(i[-2:]) for i in IDS]
T = 32
tv = json.load(open(os.path.join(N, "tu_vung.json"), encoding="utf-8"))
np_ = json.load(open(os.path.join(N, "ngu_phap.json"), encoding="utf-8"))
m4 = json.load(open(os.path.join(N, "nghe_m4.json"), encoding="utf-8"))

# ---------- khóa theo kỳ ----------
KEYS = {"V": [set() for _ in range(T)], "G": [set() for _ in range(T)], "L4": [set() for _ in range(T)]}
SHOW = {}  # khóa chuẩn hóa -> dạng hiển thị
WHERE = defaultdict(list)  # (kind,key) -> [(t, mondai)]
QS = []  # (t, mondai, q)
for t, d in enumerate(doc):
    for s in d["sections"]:
        for m in s["mondai"]:
            for i, q in enumerate(m["qs"]):
                QS.append((t, m["n"], i, q))
                if m["n"] <= 6 and q["id"] in tv:
                    k = chuan(tv[q["id"]]["lemma"])
                    if k:
                        KEYS["V"][t].add(k); SHOW.setdefault(("V", k), tv[q["id"]]["lemma"]); WHERE["V", k].append((t, m["n"]))
                elif 7 <= m["n"] <= 9 and q["id"] in np_:
                    k = chuan(np_[q["id"]]["diem_np"])
                    if k:
                        KEYS["G"][t].add(k); SHOW.setdefault(("G", k), np_[q["id"]]["diem_np"]); WHERE["G", k].append((t, m["n"]))
for t, d in enumerate(nghe):
    for m in d["mondai"]:
        if m["n"] == 4:
            for it in m["items"]:
                v = m4.get(it["id"]) or {}
                k = chuan(v.get("bieu_hien"))
                if k:
                    KEYS["L4"][t].add(k); SHOW.setdefault(("L4", k), v["bieu_hien"]); WHERE["L4", k].append((t, 4))

res = {"de": [{"t": t, "id": IDS[t], "label": LAB[t]} for t in range(T)]}


def shared(kind):
    K = KEYS[kind]
    return [[len(K[i] & K[j]) for j in range(T)] for i in range(T)]


def lag_tot(S, order, Lmax, pairs_ok=None):
    # tổng số khóa chung của các cặp cách nhau đúng L vị trí (theo thứ tự order)
    out = []
    for l in range(1, Lmax + 1):
        s = n = 0
        for a in range(len(order) - l):
            i, j = order[a], order[a + l]
            if pairs_ok and not pairs_ok(a, a + l):
                continue
            s += S[i][j]; n += 1
        out.append((s, n))
    return out


def perm_band(S, positions, Lmax, pairs_ok=None, n=PERM):
    obs = lag_tot(S, positions, Lmax, pairs_ok)
    sims = [[] for _ in range(Lmax)]
    for _ in range(n):
        p = positions[:]; rng.shuffle(p)
        for l, (s, _) in enumerate(lag_tot(S, p, Lmax, pairs_ok)):
            sims[l].append(s)
    rows = []
    for l in range(Lmax):
        xs = sorted(sims[l]); mean = sum(xs) / n
        lo, hi = xs[int(.025 * n)], xs[int(.975 * n) - 1]
        o = obs[l][0]
        p_lo = (sum(x <= o for x in xs) + 1) / (n + 1)
        p_hi = (sum(x >= o for x in xs) + 1) / (n + 1)
        rows.append(dict(L=l + 1, cap=obs[l][1], quan_sat=o, ky_vong=round(mean, 2), ci95=[lo, hi],
                         p_thap=round(p_lo, 5), p_cao=round(p_hi, 5)))
    return rows, sims, obs


def pairs_examples(kind, lag, limit=40):
    out = []
    for i in range(T - lag):
        j = i + lag
        com = sorted(KEYS[kind][i] & KEYS[kind][j])
        if com:
            out.append(dict(a=LAB[i], b=LAB[j], chung=[SHOW[kind, k] for k in com]))
    return out[:limit]


# ---------- 1. Hồ sơ độ trễ + tránh lặp gần ----------
lag = {}
for kind in ("V", "G", "L4"):
    S = shared(kind)
    rows, sims, obs = perm_band(S, list(range(T)), 15)
    # gộp L1–3
    o13 = sum(obs[l][0] for l in range(3))
    s13 = [sum(sims[l][k] for l in range(3)) for k in range(PERM)]
    m13 = sum(s13) / PERM
    p13 = (sum(x <= o13 for x in s13) + 1) / (PERM + 1)
    # hai nửa
    halves = {}
    for name, lo, hi in (("dau", 0, 16), ("sau", 16, 32)):
        Sh = S
        pos = list(range(lo, hi))
        r2, _, _ = perm_band(Sh, pos, 11, n=2000)
        halves[name] = r2
    lag[kind] = dict(theo_do_tre=rows, L1_3=dict(quan_sat=o13, ky_vong=round(m13, 2), p=round(p13, 6)),
                     hai_nua=halves, vi_du_L1_3=[x for l in (1, 2, 3) for x in pairs_examples(kind, l)],
                     vi_du_L3=pairs_examples(kind, 3), vi_du_L11=pairs_examples(kind, 11))
    print(f"[{kind}] L1-3: quan sát {o13} vs kỳ vọng {m13:.1f} (p={p13:.5f})")
    for r in rows[:12]:
        print(f"   L{r['L']:>2}: {r['quan_sat']:>3} (kỳ vọng {r['ky_vong']:>5}, 95% {r['ci95']}) p_thap={r['p_thap']} p_cao={r['p_cao']}")

# kiểm L11 của V khi bỏ đợt dùng lại 12/2020–12/2021 (t=20,21,22)
S = shared("V")
keep = [t for t in range(T) if t not in (20, 21, 22)]
def lag_by_time(S, assign, L):
    # assign: vị trí thời gian -> kỳ dữ liệu; chỉ cặp vị trí thời gian cách đúng L, cả hai trong keep
    s = n = 0
    for a in keep:
        b = a + L
        if b in assign and a in assign:
            s += S[assign[a]][assign[b]]; n += 1
    return s, n
base = {t: t for t in keep}
o11, n11 = lag_by_time(S, base, 11)
sims = []
for _ in range(PERM):
    perm = keep[:]; rng.shuffle(perm)
    sims.append(lag_by_time(S, dict(zip(keep, perm)), 11)[0])
m = sum(sims) / PERM
p = (sum(x >= o11 for x in sims) + 1) / (PERM + 1)
lag["V"]["L11_bo_2021"] = dict(quan_sat=o11, cap=n11, ky_vong=round(m, 2), p_cao=round(p, 5))
print(f"[V] L11 bỏ 12/2020–12/2021: {o11} trên {n11} cặp vs kỳ vọng {m:.1f}, p={p:.4f}")
res["do_tre"] = lag

# ---------- 2. Cùng mùa (đối chứng độ trễ) ----------
season = {}
for kind in ("V", "G", "L4"):
    S = shared(kind)
    lagm = {}
    for l in range(1, T):
        v = [S[i][i + l] for i in range(T - l)]
        lagm[l] = sum(v) / len(v)
    def stat(mon):
        same = [S[i][j] - lagm[j - i] for i, j in combinations(range(T), 2) if mon[i] == mon[j]]
        diff = [S[i][j] - lagm[j - i] for i, j in combinations(range(T), 2) if mon[i] != mon[j]]
        return sum(same) / len(same) - sum(diff) / len(diff)
    o = stat(MON)
    xs = []
    for _ in range(2000):
        mm = MON[:]; rng.shuffle(mm); xs.append(stat(mm))
    p = (sum(abs(x) >= abs(o) for x in xs) + 1) / 2001
    season[kind] = dict(chenh=round(o, 3), p=round(p, 4))
    print(f"[{kind}] cùng mùa: chênh {o:+.3f} khóa/cặp, p={p:.3f}")
res["mua"] = season

# ---------- 3. Ôn cái cũ phủ bao nhiêu ----------
cover = {}
for kind in ("V", "G", "L4"):
    seen = set(); rows = []
    for t in range(T):
        K = KEYS[kind][t]
        hit = K & seen
        if t >= 16:
            rows.append(dict(t=t, label=LAB[t], cu=len(hit), tong=len(K), ti_le=round(len(hit) / len(K), 3) if K else None))
        seen |= K
    vd = sorted(SHOW[kind, k] for k in (KEYS[kind][31] & set().union(*KEYS[kind][:31])))
    avg = sum(r["ti_le"] for r in rows[-10:]) / 10
    cover[kind] = dict(theo_ky=rows, tb_10_ky=round(avg, 3), vi_du_7_2026=vd)
    print(f"[{kind}] phủ (10 kỳ gần): {avg:.1%}; 7/2026 cũ: {len(vd)}/{len(KEYS[kind][31])}")
res["phu"] = cover

# ---------- 4. Quỹ tích đáp án (xác suất chính xác) ----------
def binom_tail(n, k, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))

def surj(n, k):
    return sum((-1) ** j * math.comb(k, j) * (k - j) ** n for j in range(k + 1))

ans = {}
by_m = defaultdict(list)  # (nguon, mondai) -> [(t, [a...], k)]
for t, d in enumerate(doc):
    for s in d["sections"]:
        for m in s["mondai"]:
            if m["qs"]:
                by_m["D", m["n"]].append((t, [q["a"] for q in m["qs"]], len(m["qs"][0]["o"])))
for t, d in enumerate(nghe):
    for m in d["mondai"]:
        if m["items"]:
            by_m["N", m["n"]].append((t, [it["answer"] for it in m["items"]], len(m["items"][0]["options"]) or 4))
for (src, mn), lst in sorted(by_m.items()):
    row = dict(mondai=f"{src}{mn}")
    full = [(a, k) for _, a, k in lst if len(a) >= k]
    if full:
        n_q = Counter(len(a) for a, k in full).most_common(1)[0][0]
        k = full[0][1]
        cases = [(a, kk) for a, kk in full if len(a) == n_q and kk == k]
        obs = sum(len(set(a)) == k for a, _ in cases)
        p0 = surj(n_q, k) / k ** n_q
        row.update(du_o=dict(so_cau=n_q, so_ky=len(cases), du=obs, p_ngau_nhien=round(p0, 4),
                             p_value=binom_tail(len(cases), obs, p0)))
    # trùng câu liền trước: kỳ vọng chính xác khi xáo đáp án trong mondai
    same = exp = pairs = 0
    for _, a, k in lst:
        n = len(a)
        if n < 2:
            continue
        c = Counter(a)
        same += sum(x == y for x, y in zip(a, a[1:]))
        exp += (n - 1) * sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
        pairs += n - 1
    row.update(lien_truoc=dict(quan_sat=same, ky_vong=round(exp, 1), so_cap=pairs))
    ans[row["mondai"]] = row
# 問題7: phân bố bộ đếm (12 câu)
cnt7 = Counter(tuple(sorted(Counter(a).values(), reverse=True) + [0] * (4 - len(set(a)))) for _, a, _ in by_m["D", 7])
def p_vec(vec, n=12, k=4):
    # xác suất bộ đếm (đã sắp) dưới đáp án ngẫu nhiên đều
    from itertools import permutations
    perms = set(permutations(vec))
    one = math.factorial(n) / math.prod(math.factorial(x) for x in vec) / k ** n
    return one * len(perms)
ans["D7_bo_dem"] = [dict(bo=list(v), so_ky=c, p_ngau_nhien=round(p_vec(v), 4)) for v, c in cnt7.most_common()]
for k in ("D1", "D2", "D5", "D6", "D7", "D8", "N2", "N4", "N5"):
    print("[đáp án]", k, json.dumps(ans.get(k), ensure_ascii=False)[:220])
print("[D7 bộ đếm]", ans["D7_bo_dem"][:6])
res["dap_an"] = ans

# ---------- 5. Hạn ngạch loại từ (phương sai thực vs nhị thức) ----------
quota = {}
for mn in (1, 2, 4, 5, 6):
    per = []
    for t in range(T):
        c = Counter(tv[q["id"]]["tu_loai"] for tt, m_, i, q in QS if tt == t and m_ == mn and q["id"] in tv)
        per.append(c)
    n_per = [sum(c.values()) for c in per]
    tot = Counter(); [tot.update(c) for c in per]
    allq = sum(n_per)
    out = {}
    for tl in ("danh_tu", "danh_tu_suru", "dong_tu", "tinh_tu_i", "tinh_tu_na", "pho_tu", "tu_tuong_thanh"):
        p = tot[tl] / allq
        if p == 0:
            continue
        xs = [c[tl] for c in per]
        mean = sum(xs) / T
        var = sum((x - mean) ** 2 for x in xs) / (T - 1)
        varb = sum(n * p * (1 - p) for n in n_per) / T
        sims = []
        for _ in range(3000):
            ys = [sum(rng.random() < p for _ in range(n)) for n in n_per]
            my = sum(ys) / T
            sims.append(sum((y - my) ** 2 for y in ys) / (T - 1))
        pv = (sum(s <= var for s in sims) + 1) / 3001
        out[tl] = dict(tb=round(mean, 2), phuong_sai=round(var, 2), phuong_sai_ngau_nhien=round(varb, 2),
                       phan_bo=dict(sorted(Counter(xs).items())), p_thap=round(pv, 4))
    quota[f"D{mn}"] = out
    print(f"[hạn ngạch D{mn}]", {k: (v['tb'], v['phuong_sai'], v['phuong_sai_ngau_nhien'], v['p_thap']) for k, v in out.items()})
res["han_ngach"] = quota

# ---------- 6. Kiểm chứng ngược cụ thể (liệt kê câu trúng) ----------
def rank(kind, t, tranh=0):
    cnt, last = Counter(), {}
    for s in range(t):
        for k in KEYS[kind][s]:
            cnt[k] += 1; last[k] = s
    keys = sorted(cnt)  # phá hòa cố định theo chuỗi
    keys.sort(key=lambda k: (bool(tranh) and last[k] >= t - tranh, -cnt[k], -last[k]))
    return keys, cnt
bt = {}
for kind, tranh in (("V", 3), ("G", 0), ("L4", 0)):
    rows = []
    for t in range(22, 32):
        keys, cnt = rank(kind, t, tranh)
        K = KEYS[kind][t]; n = len(K)
        top = keys[:4 * n]
        hits = [k for k in top if k in K]
        ceil = len(K & set(keys))
        rand = ceil * min(1, 4 * n / len(keys)) / n
        rows.append(dict(t=t, label=LAB[t], n=n, K=4 * n, trung=len(hits), ti_le=round(len(hits) / n, 3),
                         ngau_nhien=round(rand, 3), tran=round(ceil / n, 3),
                         cau_trung=[SHOW[kind, k] for k in hits]))
    val = rows[:5]; test = rows[5:]
    agg = lambda rs: (sum(r["trung"] for r in rs), sum(r["n"] for r in rs), sum(r["ngau_nhien"] * r["n"] for r in rs))
    a, b, c = agg(test)
    bt[kind] = dict(cach="tần suất" + (", đẩy xuống khóa ra trong 3 kỳ gần" if tranh else ""), theo_ky=rows,
                    giu_lai=dict(trung=a, tong=b, ti_le=round(a / b, 3), ngau_nhien=round(c / b, 3)),
                    tham_dinh=dict(zip(("trung", "tong", "nn"), agg(val))))
    print(f"[kiểm chứng {kind}] giữ lại: {a}/{b} = {a/b:.1%} (ngẫu nhiên {c/b:.1%})")
    for r in test:
        print("   ", r["label"], f"{r['trung']}/{r['n']}", r["cau_trung"][:8])
res["kiem_chung"] = bt

# ---------- 7. Danh sách cho 12/2026 ----------
pred = {}
for kind, tranh, top in (("L4", 0, 44), ("G", 0, 40), ("V", 3, 60)):
    keys, cnt = rank(kind, 32, tranh)
    lastt = {k: max(t for t, _ in WHERE[kind, k]) for k in keys}
    pred[kind] = [dict(khoa=SHOW[kind, k], so_lan=cnt[k], gan_nhat=LAB[lastt[k]]) for k in keys[:top]]
res["du_doan_12_2026"] = pred
res["l4_7_2025"] = sorted(SHOW["L4", k] for k in KEYS["L4"][29])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print("ghi", OUT)
