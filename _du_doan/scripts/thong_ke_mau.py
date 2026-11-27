import math
from itertools import product
from random import Random
from statistics import mean

SEED = 20261206


def tb(values):
    values = list(values)
    return mean(values) if values else None


def ratio(k, n):
    return k / n if n else None


def wilson(k, n):
    if not n:
        return None
    p = k / n
    z = 1.959963984540054
    scale = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / scale
    d = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / scale
    return [max(0, mid - d), min(1, mid + d)]


def period_bootstrap(values):
    values = tuple(values)
    if not values:
        return None
    draws = sorted(sum(sample)/len(values) for sample in product(values, repeat=len(values)))
    top = len(draws) - 1
    return [draws[int(.025*top)], draws[math.ceil(.975*top)]]


def shuffled(values, rng):
    values = list(values)
    rng.shuffle(values)
    return values


def bh(rows):
    valid = sorted((r for r in rows if r["p"] is not None), key=lambda r: r["p"])
    q = 1.0
    for i in range(len(valid), 0, -1):
        row = valid[i - 1]
        q = min(q, row["p"] * len(valid) / i)
        row["q"] = q
        effect = row["co_hieu_ung"]
        halves = [row[k]["co_hieu_ung"] for k in ("nua_dau", "nua_sau")]
        if q >= .10 or not effect or abs(effect) < row["nguong"] or any(
            h is None or h * effect <= 0 for h in halves
        ):
            continue
        wanted = row["huong_gia_thuyet"]
        row["ket_luan"] = "co_quy_luat" if wanted == 0 or wanted * effect > 0 else "nguoc_lai"
    return rows


class Tests:
    def __init__(self, n, seed=SEED):
        self.rows = []
        self.n = n
        self.rng = Random(seed)

    def add(self, code, description, statistic, observed, draws, threshold, direction=0, missing=False, expected=None):
        def summary(obs, simulation):
            simulation = [x for x in simulation if x is not None]
            center = sum(simulation) / len(simulation) if simulation else None
            return dict(quan_sat=obs, tb_null=center,
                        co_hieu_ung=obs - center if obs is not None and center is not None else None,
                        so_null=len(simulation))
        data = [summary(x, sims) for x, sims in zip(observed, draws)]
        sim = [x for x in draws[0] if x is not None]
        obs = data[0]["quan_sat"]
        p = None
        if sim and obs is not None:
            tol = 1e-12
            if direction:
                extreme = sum(direction * (x - obs) >= -tol for x in sim)
                # Giữ p một phía đã đăng ký. Không suy ra chiều ngược từ p này.
            else:
                # Tâm chung khiến phép xếp hạng đối xứng giữa số quan sát và số xáo.
                center = (sum(sim) + obs) / (len(sim) + 1)
                extreme = sum(abs(x - center) >= abs(obs - center) - tol for x in sim)
            p = (1 + extreme) / (1 + len(sim))
        row = dict(ma=code, mo_ta=description, thong_ke=statistic, **data[0],
                   p=p, q=None, nua_dau=data[1], nua_sau=data[2], nguong=threshold,
                   huong=direction, huong_gia_thuyet=direction if expected is None else expected,
                   ket_luan="khong_du_bang_chung")
        if missing:
            row["chua_co_nhan"] = True
        self.rows.append(row)

    def run(self, code, description, statistic, evaluate, threshold, direction=0, missing=False, expected=None):
        observed, draws = [], []
        for lo, hi in ((0, 32), (0, 16), (16, 32)):
            obs, sample = evaluate(lo, hi)
            observed.append(obs)
            draws.append([sample() for _ in range(self.n)] if obs is not None else [])
        self.add(code, description, statistic, observed, draws, threshold, direction, missing, expected)


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ans = [0] * len(order)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        for k in range(i, j):
            ans[order[k]] = (i + j - 1) / 2
        i = j
    return ans

