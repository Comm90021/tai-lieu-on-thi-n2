import re
from collections import Counter, defaultdict
from itertools import groupby
from math import sqrt

from nap import KANJI, chuan, script
from thong_ke_mau import SEED, Tests, bh, ratio, shuffled, tb

KINDS = ("V", "G", "L4")
KANA_END = re.compile(r"[\u3041-\u309f\u30a1-\u30ff]$")


def root(key):
    if KANA_END.search(key) and (len(key) >= 3 or (len(key) == 2 and KANJI.match(key))):
        key = key[:-1]
    return key if len(key) >= 2 else ""


class History:
    def __init__(self, data):
        self.rows = {kind: data.rows(kind) for kind in KINDS}
        self.keys = {kind: [{r.key for r in rows if r.key} for rows in exams]
                     for kind, exams in self.rows.items()}
        self.wrong = {kind: [] for kind in KINDS}
        self.wrong_meaning = {}
        for t, doc in enumerate(data.doc):
            for kind, m in (("V", 4), ("G", 7)):
                wrong = Counter()
                for row in doc.get(m, ()):
                    for i, o in enumerate(row.opts, 1):
                        if i != row.answer and (key := chuan(o["t"])):
                            wrong[key] += 1
                            if o.get("m"):
                                self.wrong_meaning[kind, key] = o["m"]
                self.wrong[kind].append(wrong)
            self.wrong["L4"].append(Counter())
        self.corpus, self.other = [], []
        for doc, nghe, blocks in zip(data.doc, data.nghe, data.blocks):
            passages = [chuan(p) for group in blocks.values() for b in group for p in b.raw["p"]]
            audio = [chuan("".join(script(r))) for group in nghe.values() for r in group]
            reading = [chuan(v) for group in doc.values() for r in group
                       for v in (r.raw["s"], *(o["t"] for o in r.opts))]
            self.other.append("\0".join(passages + audio))
            self.corpus.append("\0".join(passages + audio + reading))
        self.echo_mask = {}
        self.months = tuple(data.month(t) for t in range(33))

    def echo(self, key):
        if key not in self.echo_mask:
            r = root(key)
            self.echo_mask[key] = sum(1 << t for t, text in enumerate(self.corpus) if r and r in text)
        return self.echo_mask[key]


def overlap(exams):
    return [[len(a & b) for b in exams] for a in exams]


def histories(exams):
    found = defaultdict(list)
    for t, keys in enumerate(exams):
        for k in sorted(keys):
            found[k].append(t)
    return found


def stock(exams):
    freqs = Counter(map(len, histories(exams).values()))
    size = sum(freqs.values())
    n = sum(k*v for k, v in freqs.items())
    f1, f2 = freqs[1], freqs[2]
    return dict(f_j=dict(sorted(freqs.items())), S_obs=size, N=n,
                Chao1=size + f1*f1/(2*f2) if f2 else None,
                C=1 - f1/n if n else None)


def stock_report(exams):
    seen, results = set(), []
    for t, keys in enumerate(exams):
        hits = len(keys & seen)
        row = dict(t=t, trung=hits, tong=len(keys), r_t=ratio(hits, len(keys)))
        if t >= 22:
            row["C_du_bao"] = stock(exams[:t])["C"]
            if row["C_du_bao"] is not None and row["r_t"] is not None:
                row["sai_so"] = row["r_t"] - row["C_du_bao"]
        results.append(row)
        seen.update(keys)
    return dict(**stock(exams), theo_ky=results)


def q7(exams, wrong):
    keys_seen, wrong_seen, results = set(), set(), []
    for t, (keys, distractors) in enumerate(zip(exams, wrong)):
        if t >= 10:
            old_wrong = wrong_seen - keys_seen
            a, b = len(keys & old_wrong), len(keys & keys_seen)
            results.append(dict(t=t, nhieu_trung=a, nhieu_tong=len(old_wrong), nhieu_ti_le=ratio(a, len(old_wrong)),
                                khoa_trung=b, khoa_tong=len(keys_seen), khoa_ti_le=ratio(b, len(keys_seen))))
        keys_seen.update(keys)
        wrong_seen.update(distractors)
    return results


def q6(exams):
    matrix = [[0] * 6 for _ in range(6)]
    n = 0
    found = defaultdict(list)
    for rows in exams:
        for r in rows:
            if r.key:
                found[r.key].append(r)
    for rows in found.values():
        by_exam = [sorted({r.m for r in group}) for _, group in groupby(rows, key=lambda r: r.t)]
        for a, b in zip(by_exam, by_exam[1:]):
            n += 1
            weight = 1 / (len(a)*len(b))
            for x in a:
                for y in b:
                    matrix[x-1][y-1] += weight
    return dict(ma_tran=matrix, so_luot=n, ti_le_doi=ratio(n - sum(matrix[i][i] for i in range(6)), n))


def lag_means(matrix, order, limit):
    return [sum(matrix[a][b] for a, b in zip(order, order[l:])) / (len(order) - l)
            for l in range(1, limit + 1)]


def regularity(repeats, order):
    inv = [0] * len(order)
    for i, x in enumerate(order):
        inv[x] = i
    close, total, cvs = 0, 0, []
    for ts in repeats:
        new = sorted(inv[t] for t in ts)
        gaps = [b-a for a, b in zip(new, new[1:])]
        count = len(gaps)
        close += sum(g <= 2 for g in gaps)
        total += count
        if count >= 2:
            span = new[-1] - new[0]
            cvs.append(sqrt(max(0, count * sum(g*g for g in gaps) / (span*span) - 1)))
    return ratio(close, total), ratio(sum(cvs), len(cvs))


def q_tests(exams, months, kind, tests, missing=False):
    names = ("Q2", *(f"Q3.L{j:02d}" for j in range(1, 21)), "Q4", "Q5")
    observed = {key: [] for key in names}
    draws = {key: [] for key in names}
    full_matrix = overlap(exams)
    for lo, hi in ((0, 32), (0, 16), (16, 32)):
        order = list(range(hi-lo))
        matrix = [row[lo:hi] for row in full_matrix[lo:hi]]
        repeats = [tuple(ts) for ts in histories(exams[lo:hi]).values() if len(ts) >= 2]
        lags = lag_means(matrix, order, len(order)-1)
        limit = 20 if lo == 0 and hi == 32 else 10
        residuals = [(i, j, matrix[i][j] - lags[j-i-1])
                     for i in order for j in range(i+1, len(order)) if matrix[i][j] != lags[j-i-1]]
        ms = months[lo:hi]
        same_count = sum(n*(n-1)//2 for n in Counter(ms).values())
        diff_count = len(order)*(len(order)-1)//2 - same_count
        def season(labels):
            if not same_count or not diff_count or not any(exams[lo:hi]):
                return None
            same = sum(v for i, j, v in residuals if labels[i] == labels[j])
            return same * (1/same_count + 1/diff_count)
        close, cv = regularity(repeats, order)
        season_value = season(ms)
        obs = [close, *(lags[j] if j < limit and any(exams[lo:hi]) else None for j in range(20)),
               season_value, cv]
        batch = [[] for _ in names]
        if any(exams[lo:hi]):
            for _ in range(tests.n):
                perm = shuffled(order, tests.rng)
                a, b = regularity(repeats, perm)
                simulated_lags = lag_means(matrix, perm, limit)
                vals = [a, *simulated_lags, *([None]*(20-limit)), season(shuffled(ms, tests.rng)), b]
                for col, x in zip(batch, vals):
                    col.append(x)
        for key, x, col in zip(names, obs, batch):
            observed[key].append(x)
            draws[key].append(col)

    for key in names:
        if key == "Q2":
            desc, stat, threshold, side = "Tránh lặp gần", "Tỉ lệ khoảng cách ≤ 2 kỳ", .05, -1
        elif key == "Q4":
            desc, stat, threshold, side = "Cùng mùa", "Chênh lệch trung bình phần dư S", .20, 0
        elif key == "Q5":
            desc, stat, threshold, side = "Chu kỳ đều", "CV trung bình của khoảng cách", .10, -1
        else:
            desc, stat, threshold, side = f"Độ trễ {int(key[-2:])} kỳ", "TB số khóa chung", .25, 0
        tests.add(f"{key}.{kind}", f"{kind} – {desc}", stat, observed[key], draws[key],
                  threshold, side, missing, expected=side or 1)
    return full_matrix


def echo_tests(data, hist, tests):
    result = {}
    for same in (False, True):
        code = "Q9.V" if same else "Q8.V"
        def match(key, t):
            return (root(key) in hist.other[t]) if same else bool(hist.echo(key) & ((1 << t) - 1))
        per_t, prompts = [], []
        for t, rows in enumerate(hist.rows["V"]):
            all_keys = {r.key for r in rows if root(r.key)}
            hits = sum(match(key, t) for key in all_keys)
            counts = Counter()
            for row in data.doc[t].get(4, ()):
                options = [chuan(o["t"]) for o in row.opts]
                correct = options[row.answer - 1]
                if not root(correct):
                    continue
                wrong = [k for i, k in enumerate(options, 1) if i != row.answer and root(k)]
                if not wrong:
                    continue
                outcomes = tuple(int(match(k, t)) for k in [correct, *wrong])
                prompts.append((t, outcomes))
                counts.update(dict(dap_an_trung=outcomes[0], dap_an_tong=1,
                                   nhieu_trung=sum(outcomes[1:]), nhieu_tong=len(wrong)))
            per_t.append(dict(t=t, V_trung=hits, V_tong=len(all_keys), V_ti_le=ratio(hits, len(all_keys)),
                              **{key: counts[key] for key in ("dap_an_trung", "dap_an_tong", "nhieu_trung", "nhieu_tong")}))
        def evaluate(lo, hi):
            rows = [v for t, v in prompts if lo <= t < hi]
            n = len(rows)
            wrong_n = sum(len(v) - 1 for v in rows)
            total = sum(map(sum, rows))
            def stat(right):
                return right/n - (total - right)/wrong_n
            if not n:
                return None, None
            return stat(sum(v[0] for v in rows)), lambda: stat(sum(tests.rng.choice(v) for v in rows))
        tests.run(code, "V – Tiếng vọng cùng đề" if same else "V – Tiếng vọng từ đề cũ",
                  "Chênh lệch tỉ lệ phương án đúng và nhiễu m4", evaluate, .05, expected=1)
        result[code] = per_t
    return result


def analyze(data, hist, tests):
    result = {}
    echo = echo_tests(data, hist, tests)
    for kind in KINDS:
        exams = hist.keys[kind]
        name = {"V": "tu_vung", "G": "ngu_phap", "L4": "nghe_m4"}[kind]
        missing = data.coverage[name]["chua_co_nhan"]
        matrix = q_tests(exams, hist.months[:32], kind, tests, kind == "L4" and missing)
        top = sorted(((matrix[i][j], i, j) for i in range(32) for j in range(i+1, 32)),
                     key=lambda p: (-p[0], p[1], p[2]))[:15]
        result[kind] = dict(Q1=stock_report(exams), S=matrix, chua_co_nhan=missing,
                            Q3=dict(theo_do_tre=lag_means(matrix, list(range(32)), 20),
                                    cap_giong_nhat=[dict(i=i, j=j, so_khoa=s, do_tre=j-i) for s, i, j in top]))
        if kind in ("V", "G"):
            result[kind]["Q7"] = q7(exams, hist.wrong[kind])
            result[kind]["theo_mondai"] = {
                m: stock_report([{r.key for r in rows if r.m == m and r.key} for rows in hist.rows[kind]])
                for m in (range(1, 7) if kind == "V" else (7,))}
        if kind == "V":
            result[kind].update(Q6=q6(hist.rows[kind]), Q8=echo["Q8.V"], Q9=echo["Q9.V"])
    return result


def calibration(hist, tests):
    rng = tests.rng
    # Toàn bộ mỗi họ Q2–Q5 áp dụng trên cùng một lịch xáo cho V/G/L4.
    results = []
    for rep in range(20):
        order = shuffled(range(32), rng)
        fake = Tests(tests.n, SEED + rep + 1)
        for kind in KINDS:
            q_tests([hist.keys[kind][i] for i in order], hist.months[:32], kind, fake)
        rows = bh(fake.rows)
        calls = [r["ma"] for r in rows if r["ket_luan"] == "co_quy_luat"]
        results.append(dict(lan=rep+1, so_p=sum(r["p"] is not None for r in rows),
                            co_quy_luat=calls,
                            nguoc_lai=[r["ma"] for r in rows if r["ket_luan"] == "nguoc_lai"]))
    n = sum(r["so_p"] for r in results)
    k = sum(len(r["co_quy_luat"]) for r in results)
    return dict(so_bo=20, so_hoan_vi_moi_bo=tests.n, so_p=n, so_co_quy_luat=k, ti_le=ratio(k, n),
                so_bo_co_quy_luat=sum(bool(r["co_quy_luat"]) for r in results), tung_bo=results)

