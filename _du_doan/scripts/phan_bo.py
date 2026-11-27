import re
import unicodedata
from bisect import bisect_left
from collections import Counter, defaultdict
from math import comb
from statistics import pvariance

from nap import ENUM, KANJI, NHAN, UNDERLINE, chuan
from thong_ke_mau import ratio, shuffled


def distributions(data):
    tables = {}
    def category(value):
        return str(value).lower() if isinstance(value, bool) else str(value)
    for name, groups in (
        (NHAN[0], [(f"D{m}", [exam.get(m, ()) for exam in data.doc]) for m in range(1, 7)]),
        (NHAN[1], [(f"D{m}", [exam.get(m, ()) for exam in data.doc]) for m in range(7, 10)]),
        (NHAN[2], [("N4", [exam.get(4, ()) for exam in data.nghe])]),
        (NHAN[3], [(f"N{m}", [exam.get(m, ()) for exam in data.nghe]) for m in (1, 2, 3, 5)]),
        (NHAN[4], [(f"D{m}", [exam.get(m, ()) for exam in data.blocks]) for m in range(9, 15)]),
        (NHAN[5], [(f"D{m}", [exam.get(m, ()) for exam in data.doc]) for m in range(10, 15)]),
    ):
        for prefix, exams in groups:
            for field, enum in ENUM[name].items():
                # kieu_doc chỉ áp dụng cho m1–2.
                if field == "kieu_doc" and prefix not in ("D1", "D2"):
                    continue
                cats = [category(v) for v in (enum.split() if isinstance(enum, str) else enum)]
                if "khac" not in cats:
                    cats.append("khac")
                values = [[(i, category(row.label[field])) for i, row in enumerate(rows, 1)
                           if row.label.get(field) not in (None, "")] for rows in exams]
                tables[f"{prefix}.{field}"] = (values, cats, sum(map(len, exams)))
    return tables


def chi_table(counts):
    row_totals = [sum(row) for row in counts]
    col_totals = [sum(col) for col in zip(*counts)]
    n = sum(row_totals)
    if not n:
        return None
    return sum(v*v*n/(a*b) for row, a in zip(counts, row_totals) if a
               for v, b in zip(row, col_totals) if b) - n


def signature(counts):
    return tuple(sorted(counts.items()))


def binomial_tables(sizes, p):
    tables = {}
    for size in sizes:
        cdf = []
        total = 0
        for j in range(size+1):
            total += comb(size, j) * p**j * (1-p)**(size-j)
            cdf.append(total)
        cdf[-1] = 1.0
        tables[size] = cdf
    return tables


def p1(name, exams, cats, tests, missing):
    counts = [Counter(v for _, v in row) for row in exams if row]
    common = Counter(signature(c) for c in counts).most_common(1)
    for cat in cats:
        def evaluate(lo, hi):
            observed = [Counter(v for _, v in row) for row in exams[lo:hi] if row]
            ns = [sum(c.values()) for c in observed]
            ncat = sum(c[cat] for c in observed)
            if len(ns) < 2 or ncat == 0:
                return None, None
            cdfs = binomial_tables(set(ns), ncat/sum(ns))
            cdf_rows = [cdfs[n] for n in ns]
            def sample():
                draws = [bisect_left(cdf, tests.rng.random()) for cdf in cdf_rows]
                return (sum(x*x for x in draws) - sum(draws)**2/len(draws)) / len(draws)
            return pvariance([c[cat] for c in observed]), sample
        tests.run(f"P1.{name}.{cat}", f"{name} – hạn ngạch {cat}",
                  "Phương sai số câu mỗi kỳ", evaluate, .20, -1, missing)
    return dict(bo_thanh_phan=dict(common[0][0]) if common else {},
                so_ky_khop=common[0][1] if common else 0, so_ky=len(counts),
                ti_le_khop=common[0][1]/len(counts) if common else None)


def p2(name, exams, cats, tests, missing):
    cat_index = {c: j for j, c in enumerate(cats)}
    ng = len(cats)
    def evaluate(lo, hi):
        rows = [row for row in exams[lo:hi] if row]
        positions = max((i for row in rows for i, _ in row), default=0)
        prepared = [([i-1 for i, _ in row], [cat_index[c] for _, c in row]) for row in rows]
        if positions < 2 or len({c for _, cs in prepared for c in cs}) < 2:
            return None, None
        def score(permute):
            counts = [[0]*ng for _ in range(positions)]
            for ps, cs in prepared:
                for i, c in zip(ps, shuffled(cs, tests.rng) if permute else cs):
                    counts[i][c] += 1
            return chi_table(counts)
        return score(False), lambda: score(True)
    tests.run(f"P2.{name}", f"{name} – hiệu ứng vị trí", "Chi bình phương", evaluate, 3.84, 1, missing)


def p3(name, exams, cats, tests, missing):
    cat_index = {c: j for j, c in enumerate(cats)}
    ng = len(cats)
    def evaluate(lo, hi):
        width = hi-lo
        indices = list(range(lo, lo+width//2)) + list(range(lo+5*width//8, hi))
        group_a = sum(bool(exams[i]) for i in indices if i < lo+width//2)
        prepared = []
        for i in indices:
            if exams[i]:
                counts = Counter(cat_index[c] for _, c in exams[i])
                prepared.append(tuple(counts.items()))
        if not (0 < group_a < len(prepared)):
            return None, None
        total = [0]*ng
        for row in prepared:
            for c, n in row:
                total[c] += n
        if sum(v > 0 for v in total) < 2:
            return None, None
        def score(first):
            a = [0]*ng
            for row in first:
                for c, n in row:
                    a[c] += n
            return chi_table([a, [x-y for x, y in zip(total, a)]])
        return score(prepared[:group_a]), lambda: score(tests.rng.sample(prepared, group_a))
    tests.run(f"P3.{name}", f"{name} – thay đổi giữa giai đoạn đầu và cuối",
              "Chi bình phương", evaluate, 3.84, 1, missing)


SMALL = str.maketrans("ぁぃぅぇぉゃゅょゎ", "あいうえおやゆよわ")
AFFIX_BLANK = re.compile(r"[(（\[［【]\s*[)）\]］】]")
STEM_CHAR = re.compile(r"[\u3400-\u9fffァ-ヺーA-Za-z0-9]")


def hira(value):
    return "".join(chr(ord(c)-96) if "ァ" <= c <= "ヶ" else c for c in chuan(value))


def reduce_kana(s, mask):
    if mask & 1:
        s = "".join(c for c in unicodedata.normalize("NFD", s) if c not in "\u3099\u309a")
    if mask & 2:
        vowels = {}
        for vowel, chars in zip("あいうえお", (
            "あかがさざただなはばぱまやらわぁゃ", "いきぎしじちぢにひびぴみりぃ",
            "うくぐすずつづぬふぶぷむゆるぅゅゔ", "えけげせぜてでねへべぺめれぇ",
            "おこごそぞとどのほぼぽもよろをぉょ",
        )):
            vowels.update(dict.fromkeys(chars, vowel))
        s = re.sub(r"(.)([ーあいうえお])", lambda m: m[1] if (
            m[2] in ("ー", vowels.get(m[1])) or (vowels.get(m[1]), m[2]) in (("え", "い"), ("お", "う"))
        ) else m[0], s)
    if mask & 4:
        s = s.replace("っ", "")
    if mask & 8:
        s = s.translate(SMALL)
    return s


def trap(a, b):
    a, b = hira(a), hira(b)
    if not a or not b:
        return "khong_do"
    if a == b:
        return "cung_am"
    for mask, name in ((1, "duc_trong"), (2, "truong_am"), (4, "am_ngat"), (8, "am_ghep")):
        if reduce_kana(a, mask) == reduce_kana(b, mask):
            return name
    return "ket_hop" if reduce_kana(a, 15) == reduce_kana(b, 15) else "khac_am"


def vocab_details(data):
    kana, affixes = Counter(), defaultdict(Counter)
    same = total = 0
    unknown = 0
    for exam in data.doc:
        for r in exam.get(1, ()):
            for i, o in enumerate(r.opts, 1):
                if i != r.answer:
                    kana[trap(r.correct["t"], o["t"])] += 1
        for r in exam.get(2, ()):
            chars = set(KANJI.findall(chuan(r.correct["t"])))
            for i, o in enumerate(r.opts, 1):
                if i != r.answer:
                    same += bool(chars & set(KANJI.findall(chuan(o["t"]))))
                    total += 1
        for r in exam.get(3, ()):
            kind = r.label.get("tu_loai")
            if kind not in ("tien_to", "hau_to"):
                target = UNDERLINE.search(r.raw["s"])
                if target:
                    text = chuan(target[1])
                    before = chuan(r.raw["s"][:target.start()])
                    after = chuan(r.raw["s"][target.end():])
                    if text == r.key and (after and not before):
                        kind = "tien_to"
                    elif text == r.key and (before and not after):
                        kind = "hau_to"
                elif blank := AFFIX_BLANK.search(r.raw["s"]):
                    before = chuan(r.raw["s"][:blank.start()])
                    after = chuan(r.raw["s"][blank.end():])
                    left = bool(before and STEM_CHAR.fullmatch(before[-1]))
                    right = bool(after and STEM_CHAR.fullmatch(after[0]))
                    if left != right:
                        kind = "hau_to" if left else "tien_to"
                unknown += kind not in ("tien_to", "hau_to")
            affixes[kind if kind in ("tien_to", "hau_to") else "khac"][r.key] += 1
    return dict(kanji_yomi=dict(kana), hyoki=dict(chung_han=same, tong=total, ti_le=ratio(same, total)),
                gokeisei=dict(phu_to={k: dict(v.most_common()) for k, v in affixes.items()},
                              chua_phan_loai=unknown))


def analyze(data, tests):
    result = {}
    p1_names = {f"D{m}.tu_loai" for m in range(1, 7)} | {f"N{m}.boi_canh" for m in (1, 2, 3, 5)}
    p2_names = {f"D{m}.tu_loai" for m in (1, 2, 4, 5, 6)} | {
        "D7.loai", "N1.boi_canh", "N2.boi_canh", "N4.chuc_nang"}
    for name, (exams, cats, eligible) in distributions(data).items():
        counts = [Counter(c for _, c in row) for row in exams]
        overall = sum(counts, Counter())
        missing = overall.total() < eligible
        row = dict(dem=dict(overall), theo_ky=list(map(dict, counts)), co_nhan=overall.total(), tong=eligible,
                   chua_co_nhan=missing, gia_thuyet=[f"P3.{name}"])
        if name in p1_names:
            row["thanh_phan"] = p1(name, exams, cats, tests, missing)
            row["gia_thuyet"].extend(f"P1.{name}.{c}" for c in cats)
        if name in p2_names:
            p2(name, exams, cats, tests, missing)
            row["gia_thuyet"].append(f"P2.{name}")
        p3(name, exams, cats, tests, missing)
        result[name] = row
    return dict(bang=result, mo_ta_tu_vung=vocab_details(data))

