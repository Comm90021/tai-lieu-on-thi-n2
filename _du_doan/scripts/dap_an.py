from collections import Counter
from itertools import groupby

from thong_ke_mau import ratio, shuffled, tb


def balance(seq, expected):
    counts = Counter(seq)
    d = sum((counts[i] - e)**2 for i, e in enumerate(expected, 1))
    complete = len(counts) == len(expected) if len(seq) >= len(expected) else None
    return d, complete


def sequence_stats(parts):
    repeats, longest = 0, 0
    for seq in parts:
        repeats += sum(a == b for a, b in zip(seq, seq[1:]))
        longest = max(longest, max(sum(1 for _ in items) for _, items in groupby(seq)))
    return repeats, longest


def analyze(data, tests):
    result = {}
    groups = {**{f"D{m}": [exam.get(m, ()) for exam in data.doc] for m in range(1, 15)},
              **{f"N{m}": [exam.get(m, ()) for exam in data.nghe] for m in range(1, 6)},
              **{sec: [[r for rows in exam.values() for r in rows if r.section == sec] for exam in data.doc]
                 for sec in ("moji", "bunpou", "dokkai")},
              "nghe": [[r for rows in exam.values() for r in rows] for exam in data.nghe]}
    rng = tests.rng
    for group, exams in groups.items():
        records = []
        for t, rows in enumerate(exams):
            if not rows:
                continue
            k = [len(r.opts) for r in rows]
            seq = [r.answer for r in rows]
            parts = [[r.answer for r in part] for _, part in groupby(rows, key=lambda r: r.m)]
            expected = [sum(1/x for x in k if i <= x) for i in range(1, max(k)+1)]
            d, complete = balance(seq, expected)
            repeats, longest = sequence_stats(parts)
            records.append(dict(t=t, day=seq, so_phuong_an=k, dem=dict(Counter(seq)),
                                D=d, du_o=complete, cap_trung=repeats, chuoi_dai_nhat=longest, parts=parts))
        observed = [[] for _ in range(4)]
        draws = [[] for _ in range(4)]
        for lo, hi in ((0, 32), (0, 16), (16, 32)):
            batch = [r for r in records if lo <= r["t"] < hi]
            sims = [[] for _ in range(4)]
            transitions = sum(len(r["day"])-len(r["parts"]) for r in batch)
            complete_n = sum(r["du_o"] is not None for r in batch)
            if batch:
                obs = (tb(r["D"] for r in batch),
                       ratio(sum(r["du_o"] is True for r in batch), complete_n),
                       ratio(sum(r["cap_trung"] for r in batch), transitions),
                       tb(r["chuoi_dai_nhat"] for r in batch))
                prepared = [(r["so_phuong_an"], r["parts"], [
                    sum(1/x for x in r["so_phuong_an"] if i <= x)
                    for i in range(1, max(r["so_phuong_an"])+1)]) for r in batch]
                for _ in range(tests.n):
                    total_d = total_complete = total_adjacent = total_long = 0
                    for ks, parts, expected in prepared:
                        uniform = [int(rng.random()*k) + 1 for k in ks]
                        d, complete = balance(uniform, expected)
                        total_d += d
                        total_complete += complete is True
                        adjacent, longest = sequence_stats([shuffled(part, rng) for part in parts])
                        total_adjacent += adjacent
                        total_long += longest
                    for col, v in zip(sims, (total_d/len(batch), ratio(total_complete, complete_n),
                                             ratio(total_adjacent, transitions), total_long/len(batch))):
                        col.append(v)
            else:
                obs = (None,)*4
            for i in range(4):
                observed[i].append(obs[i])
                draws[i].append(sims[i])
        names = []
        for i, (desc, stat, delta, side) in enumerate((
            ("Cân bằng đáp án", "TB D", .50, -1), ("Đủ mọi ô", "Tỉ lệ kỳ đủ ô", .10, 1),
            ("Tránh trùng đáp án liền trước", "Tỉ lệ cặp liền kề trùng", .05, -1),
            ("Chuỗi đáp án dài nhất", "TB độ dài chuỗi dài nhất", .25, 0),
        )):
            code = f"A{i+1}.{group}"
            tests.add(code, f"{group} – {desc}", stat, observed[i], draws[i], delta, side)
            names.append(code)
        for row in records:
            row["so_cap_lien_ke"] = len(row["day"])-len(row.pop("parts"))
        result[group] = dict(gia_thuyet=names, theo_ky=records)
    return result

