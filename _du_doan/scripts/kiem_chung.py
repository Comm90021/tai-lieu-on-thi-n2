from collections import Counter, defaultdict
from copy import copy
from functools import lru_cache
from math import exp, log, log1p, sqrt
from random import Random

from quy_tich import KINDS, overlap, root
from thong_ke_mau import SEED, period_bootstrap, ratio, tb, wilson

THAM_DINH = range(22, 27)
GIU_LAI = range(27, 32)
STRATEGIES = {
    "S0": "ngau_nhien", "S1": "tan_suat", "S2.h4": "gan_day", "S2.h8": "gan_day",
    "S2.h16": "gan_day", "S3.r1": "tranh_gan", "S3.r2": "tranh_gan",
    "S3.r3": "tranh_gan", "S4": "do_tre", "S5": "cung_mua",
    "S6": "nhieu_len_dap_an", "S7": "vong_van_ban", "S8": "ket_hop",
}
MULTIPLES = (1, 2, 4)
MIN_GAIN = .02
LOGISTIC_L2 = 1
LOGISTIC_STEPS = 48
LOGISTIC_RATE = .5


def strategies(kind):
    return [s for s in STRATEGIES if (s != "S6" or kind != "L4") and (s != "S7" or kind == "V")]


def logit_prob(x):
    return 1 / (1 + exp(-max(-35, min(35, x))))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def logistic(samples, target):
    if not samples:
        return {k: 0.0 for k in target}
    n = sum(weights for _, _, weights in samples)
    positives = sum(y for _, y, _ in samples)
    cols = list(zip(*(row for row, _, _ in samples)))
    weights = [w for _, _, w in samples]
    centers = [dot(col, weights) / n for col in cols]
    scales = [sqrt(sum(w*(x-c)**2 for x, w in zip(col, weights)) / n) or 1
              for col, c in zip(cols, centers)]
    def standardize(row):
        return tuple((x-m)/s for x, m, s in zip(row, centers, scales))
    batch = [(standardize(row), y, w) for row, y, w in samples]
    xs, ys, ws = zip(*batch)
    columns = list(zip(*xs))
    bias = log((positives + .5) / (n - positives + .5))
    beta = [0.0] * len(cols)
    rate = LOGISTIC_RATE/n
    for _ in range(LOGISTIC_STEPS):
        residual = [count * logit_prob(bias + dot(beta, x)) - y for x, y, count in zip(xs, ys, ws)]
        bias -= rate * sum(residual)
        beta = [b - rate * (dot(col, residual) + LOGISTIC_L2*b) for b, col in zip(beta, columns)]
    return {k: logit_prob(bias + dot(beta, standardize(x))) for k, x in target.items()}


class Ranker:
    def __init__(self, history):
        self.hist = history
        # Mỗi điểm overlap chỉ dùng khi cả hai kỳ nằm trước mốc dự đoán.
        self.matrices = {kind: overlap(exams) for kind, exams in history.keys.items()}

    @lru_cache(maxsize=None)
    def context(self, kind, t):
        seen = defaultdict(list)
        wrong = Counter()
        sums = [0]*t
        matrix = self.matrices[kind]
        for i in range(t):
            for key in sorted(self.hist.keys[kind][i]):
                seen[key].append(i)
            wrong.update(self.hist.wrong[kind][i])
            for j in range(i):
                sums[i-j] += matrix[i][j]
        avg = ratio(sum(sums), t*(t-1)//2) or 0
        means = [0] + [sums[l]/(t-l)/avg if avg else 0 for l in range(1, t)]
        lag = [0] + [tb(means[max(1, l-1):min(t, l+2)]) or 0 for l in range(1, t+1)]
        month = self.hist.months[t]
        mask = (1 << t) - 1
        features, base_scores = {}, {s: {} for s in strategies(kind) if s not in ("S0", "S8")}
        for key in sorted(seen.keys() | wrong.keys()):
            ts = seen.get(key, ())
            count = len(ts)
            recent = t-ts[-1] if count else t+1
            distractors = wrong[key]
            echo = (self.hist.echo(key) & mask).bit_count() if kind == "V" else 0
            decay = [sum(.5**((t-i)/h) for i in ts) for h in (4, 8, 16)]
            lag_score = sum(lag[t-i] for i in ts)
            same = sum(self.hist.months[i] == month for i in ts)
            if count:
                features[key] = (log1p(count), decay[1], int(recent <= 2), lag_score, same,
                                 distractors, echo, 1)
                base_scores["S1"][key] = count
                for h, value in zip((4, 8, 16), decay):
                    base_scores[f"S2.h{h}"][key] = value
                for r in (1, 2, 3):
                    # Trừ cùng mức để giữ thứ tự S1 trong nhóm bị đẩy.
                    base_scores[f"S3.r{r}"][key] = count - (t+1 if recent <= r else 0)
                base_scores["S4"][key] = lag_score
                base_scores["S5"][key] = count + same
            if kind != "L4":
                base_scores["S6"][key] = distractors + 2*count
            if kind == "V":
                base_scores["S7"][key] = echo + 2*count
        return seen, features, base_scores

    @lru_cache(maxsize=None)
    def training(self, kind, s):
        current = self.hist.keys[kind][s]
        combined = defaultdict(lambda: [0, 0])
        for k, x in self.context(kind, s)[1].items():
            combined[x][0] += k in current
            combined[x][1] += 1
        return [(x, y, n) for x, (y, n) in combined.items()]

    @lru_cache(maxsize=None)
    def scores(self, kind, t, strategy):
        _, features, scores = self.context(kind, t)
        if strategy == "S8":
            samples = [row for s in range(8, t) for row in self.training(kind, s)]
            return logistic(samples, features)
        if strategy == "S0":
            rng = Random(SEED + 100*KINDS.index(kind) + t)
            return {k: rng.random() for k in features}
        return scores[strategy]

    def ranked(self, kind, t, strategy):
        seen = self.context(kind, t)[0]
        scores = self.scores(kind, t, strategy)
        return sorted(scores, key=lambda k: (-scores[k], -seen.get(k, [-1])[-1], k))


def per_exam(ranker, kind, t, strategy):
    current = ranker.hist.keys[kind][t]
    ranking = ranker.ranked(kind, t, strategy)
    n = len(current)
    possible = len(current.intersection(ranking))
    by_k = {}
    for factor in MULTIPLES:
        k = min(len(ranking), n*factor)
        baseline = possible*k/len(ranking) if ranking else 0
        hits = baseline if strategy == "S0" else sum(x in current for x in ranking[:k])
        by_k[str(factor)] = dict(K=k, trung=hits, hit=ratio(hits, n),
                                 ngau_nhien=ratio(baseline, n), lift=ratio(hits, baseline))
    return dict(t=t, n=n, ung_vien=len(ranking), tran=ratio(possible, n), **{"hit_at": by_k})


def summary(rows, expected=False):
    result = {}
    for factor in map(str, MULTIPLES):
        hit = [r["hit_at"][factor] for r in rows if r["n"]]
        n = sum(r["n"] for r in rows)
        k = sum(r["trung"] for r in hit)
        interval = period_bootstrap(r["hit"] for r in hit) if expected else wilson(k, n)
        result[factor] = dict(hit=tb(r["hit"] for r in hit), ci95=interval, trung=k, tong=n,
                              ngau_nhien=tb(r["ngau_nhien"] for r in hit),
                              lift=tb(r["lift"] for r in hit if r["lift"] is not None))
    return dict(hit_at=result, tran=tb(r["tran"] for r in rows if r["tran"] is not None))


def analyze(ranker):
    result = {}
    chosen = {}
    for kind in KINDS:
        validations = {s: [per_exam(ranker, kind, t, s) for t in THAM_DINH] for s in strategies(kind)}
        comparisons = {s: summary(rows)["hit_at"]["4"]["hit"] for s, rows in validations.items()}
        eligible = [s for s in comparisons if comparisons[s] is not None]
        winner = max(eligible, key=comparisons.__getitem__) if eligible else "S1"
        gain = comparisons[winner] - comparisons["S1"] if comparisons[winner] is not None else None
        chosen[kind] = winner if gain is not None and gain >= MIN_GAIN else "S1"
        details = {}
        for s, validation in validations.items():
            holdout = [per_exam(ranker, kind, t, s) for t in GIU_LAI]
            details[s] = dict(ten=STRATEGIES[s], tham_dinh=summary(validation, s == "S0"),
                              giu_lai=summary(holdout, s == "S0"),
                              theo_ky=validation + holdout)
        result[kind] = dict(chien_luoc=chosen[kind], ten=STRATEGIES[chosen[kind]], thang_tham_dinh=winner,
                            hon_S1=gain, chua_co_nhan=kind == "L4" and not eligible, chien_luoc_chi_tiet=details)
    return result, chosen


def leakage_test(ranker):
    t = 27
    fake = "__KHOA_GIA_CHI_XUAT_HIEN_TAI_T__"
    alt = copy(ranker.hist)
    alt.keys = {k: xs[:t] + [xs[t] | {fake}] + xs[t+1:] for k, xs in alt.keys.items()}
    alt.wrong = {k: xs[:t] + [xs[t] + Counter({fake: 3})] + xs[t+1:] for k, xs in alt.wrong.items()}
    previous = ranker.context("V", t)[0]
    probe = next(k for k in previous if root(k) and root(k) not in alt.corpus[t])
    alt.corpus = list(alt.corpus)
    alt.corpus[t] += "\0" + fake + "\0" + root(probe)
    alt.echo_mask = {}
    assert alt.echo(probe) & (1 << t)
    other = Ranker(alt)
    n = 0
    for kind in KINDS:
        for s in strategies(kind):
            a = ranker.scores(kind, t, s)
            b = other.scores(kind, t, s)
            assert fake not in b and a == b, (kind, s)
            n += 1
    return dict(t=t, so_luot=n, dat=True)

