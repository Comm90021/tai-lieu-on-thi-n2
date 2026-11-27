from collections import Counter, defaultdict
from difflib import SequenceMatcher
from itertools import combinations
from math import sqrt

from nap import KANJI, chuan, script, text_clean
from thong_ke_mau import ranks, ratio, shuffled, tb


def format_report(data):
    result = {}
    for name, exams, last_m in (("doc", data.doc, 14), ("nghe", data.nghe, 5)):
        vectors = [[len(exam.get(m, ())) for m in range(1, last_m + 1)] for exam in exams]
        periods, changes = [], []
        for t, vec in enumerate(vectors):
            if t and vec == vectors[t - 1]:
                periods[-1]["den"] = t
                continue
            periods.append(dict(tu=t, den=t, so_cau=vec))
            if t:
                for m, (a, b) in enumerate(zip(vectors[t - 1], vec), 1):
                    if a != b:
                        isolated = t < 31 and vectors[t + 1][m - 1] == a
                        changes.append(dict(t=t, ky=data.exams[t]["ky"], mondai=m, tu=a, den=b,
                                            nghi_ban_phuc_dung_thieu_cau=isolated and b < a,
                                            sai_lech_mot_ky=isolated))
        result[name] = dict(so_cau=vectors, thoi_ky=periods, diem_doi=changes)
    result["nghe"]["m5"] = [[r.no for r in exam.get(5, ())] for exam in data.nghe]
    return result


def trends(data, tests):
    series = defaultdict(list)
    for d, n, blocks in zip(data.doc, data.nghe, data.blocks):
        for m in range(1, 15):
            rows = d.get(m, ())
            series[f"D{m}.phuong_an"].append(tb(len(text_clean(o["t"])) for r in rows for o in r.opts))
            if m in (7, 8):
                series[f"D{m}.cau_de"].append(tb(len(text_clean(r.raw["s"])) for r in rows))
            if m >= 9:
                passages = [text_clean("".join(b.raw["p"])) for b in blocks.get(m, ())]
                series[f"D{m}.bai_doc"].append(tb(map(len, passages)))
                series[f"D{m}.chu_han"].append(ratio(sum(len(KANJI.findall(p)) for p in passages),
                                                     sum(map(len, passages))))
        for m in range(1, 6):
            rows = n.get(m, ())
            lengths = [sum(len(text_clean(s)) for s in script(r)) for r in rows]
            series[f"N{m}.dur"].append(tb(r.raw["dur"] for r in rows))
            series[f"N{m}.script"].append(tb(lengths))
            series[f"N{m}.toc_do"].append(tb(k / (r.raw["dur"] - r.raw["answer_gap"])
                                              for k, r in zip(lengths, rows)
                                              if r.raw["dur"] > r.raw["answer_gap"]))
            series[f"N{m}.luot"].append(tb(len(script(r, True)) for r in rows))
            if m <= 2:
                series[f"N{m}.hinh"].append(tb(any(o.get("img") is not None for o in r.opts) for r in rows))
    result = {}
    descriptions = dict(phuong_an="độ dài phương án", cau_de="độ dài câu đề", bai_doc="độ dài bài đọc",
                        chu_han="tỉ lệ chữ Hán", dur="thời lượng audio", script="độ dài script",
                        toc_do="tốc độ ký tự/giây", luot="số lượt thoại", hinh="tỉ lệ item có phương án hình")
    for name, values in series.items():
        def evaluate(lo, hi):
            ys = ranks([v for v in values[lo:hi] if v is not None])
            xs = [i - (len(ys) - 1) / 2 for i in range(len(ys))]
            centered = [y - (len(ys) - 1) / 2 for y in ys]
            denom = sqrt(sum(x*x for x in xs) * sum(y*y for y in centered))
            def rho(seq):
                return sum(x*y for x, y in zip(xs, seq)) / denom
            return (rho(centered), lambda: rho(shuffled(centered, tests.rng))) if denom else (None, None)
        group, metric = name.split(".")
        tests.run("T." + name, f"{group} – xu hướng {descriptions[metric]}", "Spearman rho", evaluate, .30)
        result[name] = dict(theo_ky=values, tb_dau=tb(v for v in values[:16] if v is not None),
                            tb_cuoi=tb(v for v in values[20:] if v is not None), gia_thuyet="T." + name)
    return result


def grams(text, n):
    return {text[i:i+n] for i in range(len(text) - n + 1)}


def jaccard(a, b, threshold):
    if not a or not b or min(len(a), len(b)) < threshold * max(len(a), len(b)):
        return 0
    size = len(a & b)
    return size / (len(a) + len(b) - size)


def near_pairs(rows, n, threshold, sequence=False):
    indexed = [(info, s, grams(s, n)) for info, s in rows]
    for (a, s, x), (b, t, y) in combinations(indexed, 2):
        if a["t"] == b["t"]:
            continue
        if sequence and 2 * min(len(s), len(t)) < .9 * (len(s) + len(t)):
            continue
        jac = jaccard(x, y, threshold)
        if jac < threshold:
            continue
        score = SequenceMatcher(None, s, t, autojunk=False).ratio() if sequence else jac
        if score >= (.9 if sequence else threshold):
            yield dict(muc=[a, b], do_giong=score, jaccard=jac, do_tre=abs(a["t"] - b["t"]))


def duplicates(data):
    exact, groups, passage, listening = defaultdict(list), defaultdict(list), [], []
    def info(row, text, nos=None):
        return dict(t=row.t, ky=data.exams[row.t]["ky"], mondai=row.m,
                    no=row.no if nos is None else nos, id=row.id, text=text[:60])
    for exam in data.doc:
        for m in range(1, 9):
            for row in exam.get(m, ()):
                s = chuan(row.raw["s"])
                x = info(row, s)
                exact["doc", s, frozenset(chuan(o["t"]) for o in row.opts)].append(x)
                groups[m].append((x, s))
    for blocks in data.blocks:
        for bs in blocks.values():
            for b in bs:
                s = chuan("".join(b.raw["p"]))
                passage.append((info(b.rows[0], s, [r.no for r in b.rows]), s))
    for exam in data.nghe:
        for m, rows in exam.items():
            for row in rows:
                if m == 4:
                    opening = chuan(row.raw["question_ja"])
                    if opening:
                        exact["nghe_m4", opening].append(info(row, opening))
                    s = opening + "".join(chuan(o["text"]) for o in row.opts)
                else:
                    s = chuan("".join(script(row, True)))
                listening.append((info(row, s), s))
    def exact_groups(source):
        return [dict(muc=xs, do_giong=1.0,
                     do_tre=[b - a for a, b in zip(ts, ts[1:])])
                for key, xs in exact.items() if key[0] == source
                and len(ts := sorted({x["t"] for x in xs})) > 1]
    result = dict(doc_chinh_xac=exact_groups("doc"),
                  doc_gan=[pair for rows in groups.values() for pair in near_pairs(rows, 3, .6, True)],
                  bai_doc=list(near_pairs(passage, 5, .5)),
                  nghe=list(near_pairs(listening, 5, .5)),
                  nghe_m4_mo_dau=exact_groups("nghe_m4"))
    result["dem"] = {
        name: dict(so_nhom=len(xs),
                   theo_mondai=dict(Counter(m for group in xs for m in {r["mondai"] for r in group["muc"]})),
                   theo_do_tre=dict(Counter(l for group in xs
                                           for l in ([group["do_tre"]] if isinstance(group["do_tre"], int)
                                                     else group["do_tre"]))))
        for name, xs in result.items()}
    return result

