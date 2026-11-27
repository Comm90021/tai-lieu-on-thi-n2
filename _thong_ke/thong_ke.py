import json
import re
import shutil
from collections import Counter, defaultdict
from dataclasses import dataclass
from difflib import SequenceMatcher
from html import unescape
from math import erfc, exp, isclose, pi, sqrt
from pathlib import Path
from statistics import mean, stdev


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "Meo khoanh N2"
SOURCES = {"doc": "JLPT N2 - 32 đề web/data", "nghe": "JLPT N2 - 32 đề web/data/nghe"}
TOTAL = {"doc": "TẤT CẢ ĐỌC", "nghe": "TẤT CẢ NGHE"}
ABSOLUTE = re.compile(r"必ずしも|必ず|絶対|すべて|全て|全く|まったく|決して|いつも|常に|だけ|しか|一番|最も|一切|どんな[^。！？]*?も")


@dataclass
class Question:
    nguon: str
    ky: str
    dang: str
    phan: str
    k: int
    opts: list
    ans: int
    ngu_canh: str
    loi_mo: str
    nua: str
    co_chu: bool


def clean(value):
    return re.sub(r"\s+", "", re.sub(r"<[^>]*>", "", unescape(value or "")))


def load():
    questions, kinds, exam_counts = [], {}, {}
    missing_passages = Counter()
    for source, folder in SOURCES.items():
        files = sorted((ROOT / folder).glob("n2-*.js"))
        exam_counts[source] = len(files)
        assert len(files) == 32, (source, len(files))
        for path in files:
            data = json.loads(re.search(r"\]\s*=\s*(\{.*\})\s*;?\s*$",
                                        path.read_text(encoding="utf-8-sig"), re.S)[1])
            ky = path.stem.removeprefix("n2-")
            half = "dau" if ky <= "2017-12" else "sau"
            reading = source == "doc"
            sections = data["sections"] if reading else [{"key": "nghe", "mondai": data["mondai"]}]
            for section in sections:
                for group in section["mondai"]:
                    number = group["n"]
                    code = f"{'D' if reading else 'N'}{number}"
                    ja = group["ja"] if reading else group["kind"]
                    vi = group["kind"] if reading else group["kind_vi"]
                    kinds.setdefault(code, dict(nguon=source, ja=ja, vi=vi))
                    for item in group["qs" if reading else "items"]:
                        opening = ""
                        if reading:
                            options = [clean(o["t"]) for o in item["o"]]
                            ans = item["a"]
                            passage_id = item.get("p")
                            passage = data["passages"].get(passage_id, {})
                            if passage_id and not passage.get("p"):
                                missing_passages[code] += 1
                            context = clean((item.get("s") or "") + "".join(passage.get("p", [])))
                            has_text = all(options)
                        else:
                            options = [clean(o["text"]) for o in item["options"]]
                            ans = item["answer"]
                            lines = item["script"]
                            context = clean("".join(line["ja"] or "" for line in lines))
                            if number == 4:
                                opening = clean(next((line["ja"] for line in lines if line["sp"] != "ナ"), ""))
                            has_text = all(options) and all(o["img"] is None for o in item["options"])
                        k = 3 if code == "N4" else 4
                        assert len(options) == k and 1 <= ans <= k, item["id"]
                        questions.append(Question(source, ky, code, section["key"], k, options,
                                                  ans, context, opening, half, has_text))
    return questions, kinds, exam_counts, missing_passages


def best(values, candidates=None, *, lowest=False):
    candidates = list(values if candidates is None else candidates)
    target = (min if lowest else max)(values[i] for i in candidates)
    return [i for i in candidates if values[i] == target]


def least_other(counts, ans, candidates):
    # Trừ đúng một câu hiện tại trước khi xét các vị trí.
    return best({i: counts[i] - (i == ans) for i in candidates}, lowest=True)


def repeat_scores(options, context):
    grams = {context[i:i + 2] for i in range(len(context) - 1)}
    return {p: sum(option[i:i + 2] in grams for i in range(len(option) - 1))
            / max(1, len(option) - 1) for p, option in enumerate(options, 1)}


def choices(q, mondai, section, previous):
    positions = list(range(1, q.k + 1))
    result = {f"VI_TRI_{i}": [i] for i in positions}
    least = least_other(mondai, q.ans, positions)
    result["IT_NHAT_MONDAI"] = least
    result["IT_NHAT_PHAN"] = least_other(section, q.ans, positions)
    if previous is not None:
        result["KHAC_CAU_TRUOC"] = [i for i in positions if i != previous]
    if not q.co_chu:
        return result, []

    lengths = dict(zip(positions, map(len, q.opts)))
    result["DAI_NHAT"] = best(lengths)
    result["NGAN_NHAT"] = best(lengths, lowest=True)
    # Lấy trung bình theo cả hai chiều vì SequenceMatcher có thể bất đối xứng.
    similarity = {i: mean(SequenceMatcher(None, q.opts[a - 1], q.opts[b - 1]).ratio()
                          for j in positions if j != i for a, b in ((i, j), (j, i)))
                  for i in positions}
    result["TRUNG_TAM"] = best(similarity)
    result["KHAC_BIET"] = best(similarity, lowest=True)
    result["IT_NHAT_MONDAI+TRUNG_TAM"] = best(similarity, least)
    absolute = []
    if q.dang in {"D10", "D11", "D12", "D13", "D14", "N1", "N2", "N3", "N5"}:
        absolute = [i for i in positions if ABSOLUTE.search(q.opts[i - 1])]
        remaining = [i for i in positions if i not in absolute] or positions
        result["LOAI_TUYET_DOI"] = remaining
        result["LOAI_TUYET_DOI+IT_NHAT_MONDAI"] = least_other(mondai, q.ans, remaining)
    if q.ngu_canh and (q.dang == "D9" or "LOAI_TUYET_DOI" in result):
        repeats = repeat_scores(q.opts, q.ngu_canh)
        result["LAP_NHIEU"] = best(repeats)
        result["LAP_IT"] = best(repeats, lowest=True)
        result["LAP_IT+IT_NHAT_MONDAI"] = least_other(mondai, q.ans, result["LAP_IT"])
    if q.dang == "N4" and q.loi_mo:
        repeats = repeat_scores(q.opts, q.loi_mo)
        result["N4_IT_LAP_LOI_MO"] = best(repeats, lowest=True)
        result["N4_LAP_NHIEU_LOI_MO"] = best(repeats)
    return result, absolute


def summarize(rows):
    scores = [score for score, _, _ in rows]
    n = len(scores)
    correct = mean(scores)
    random = mean(base for _, base, _ in rows)
    margin = 1.96 * stdev(scores) / sqrt(n) if n > 1 else None
    ci = [max(0, correct - margin), min(1, correct + margin)] if margin is not None else None
    halves = {}
    for half in ("dau", "sau"):
        scores_half = [score for score, _, h in rows if h == half]
        halves[f"n_{half}"] = len(scores_half)
        halves[f"dung_{half}"] = mean(scores_half) if scores_half else None
    trusted = n >= 40 and ci[0] > random and all(
        halves[f"dung_{half}"] is not None and halves[f"dung_{half}"] > random + .03
        for half in ("dau", "sau"))
    return dict(n=n, dung=correct, ngau_nhien=random, hon=correct - random,
                ci95=ci, dang_tin=trusted, **halves)


def distribution(counts, k):
    values = [counts[i] for i in range(1, k + 1)]
    expected = sum(values) / k
    chi = sum((value - expected) ** 2 / expected for value in values)
    p = exp(-chi / 2)
    if k == 4:
        p = erfc(sqrt(chi / 2)) + sqrt(2 * chi / pi) * p
    return dict(dem=values, chi2=chi, df=k - 1, p=p)


def analyze(questions, kinds):
    mondai = defaultdict(Counter)
    sections = defaultdict(Counter)
    positions = defaultdict(Counter)
    for q in questions:
        mondai[q.nguon, q.ky, q.dang][q.ans] += 1
        sections[q.nguon, q.ky, q.phan][q.ans] += 1
        positions[q.dang][q.ans] += 1
    previous = {}
    scores = defaultdict(lambda: defaultdict(list))
    diagnostics = defaultdict(lambda: defaultdict(list))
    for q in questions:
        key = q.nguon, q.ky, q.dang
        prev = previous.get(key)
        tips, absolute = choices(q, mondai[key], sections[q.nguon, q.ky, q.phan], prev)
        base = 1 / q.k
        for group in (q.dang, TOTAL[q.nguon]):
            for tip, selected in tips.items():
                scores[group][tip].append((int(q.ans in selected) / len(selected), base, q.nua))
            if prev is not None:
                diagnostics[group]["trung_cau_truoc"].append((int(q.ans == prev), base, q.nua))
            diagnostics[group]["tuyet_doi_dung"].extend((int(q.ans == i), base, q.nua) for i in absolute)
        previous[key] = q.ans

    for code, meta in kinds.items():
        k = 3 if code == "N4" else 4
        pos_tips = [scores[code][f"VI_TRI_{i}"] for i in range(1, k + 1)]
        assert all(len(rows) == sum(positions[code].values()) for rows in pos_tips), code
        assert isclose(sum(mean(row[0] for row in rows) for rows in pos_tips), 1), code
        meta["phan_bo"] = distribution(positions[code], k)
    for source, title in TOTAL.items():
        kinds[title] = dict(nguon=source, ja="", vi=title)
    for code, meta in kinds.items():
        meta["meo"] = {tip: summarize(rows) for tip, rows in scores[code].items()}
        meta["bo_sung"] = {tip: summarize(rows) for tip, rows in diagnostics[code].items() if rows}
    return kinds


def main():
    # Đổi đáp án câu giả, giữ nguyên các câu khác: lựa chọn phải như nhau.
    others = Counter({1: 1, 2: 2, 3: 2, 4: 2})
    for ans in range(1, 5):
        assert least_other(others + Counter({ans: 1}), ans, range(1, 5)) == [1]

    questions, kinds, exam_counts, missing_passages = load()
    counts = Counter(q.nguon for q in questions)
    print(f"Đọc: {counts['doc']} | Nghe: {counts['nghe']}")
    if counts["doc"] != 2347 or not 986 <= counts["nghe"] <= 1016:
        print("CẢNH BÁO: số câu khác mức dự kiến.")
    data = dict(so_cau=dict(counts), so_ky=exam_counts,
                dang=analyze(questions, kinds),
                thieu_doan_van=dict(missing_passages),
                bo_qua_chu=dict(Counter(q.dang for q in questions if not q.co_chu)),
                n4_thieu_loi_mo=sum(q.dang == "N4" and not q.loi_mo for q in questions))
    output = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    target = Path(__file__).with_name("ket_qua.json")
    target.write_text(output + "\n", encoding="utf-8")
    (WEB / "assets").mkdir(parents=True, exist_ok=True)
    (WEB / "data.js").write_text("window.MEO = " + target.read_text(encoding="utf-8").rstrip() + ";\n",
                                encoding="utf-8")
    shutil.copyfile(ROOT / "_chung" / "base.css", WEB / "assets" / "base.css")
    print(f"N4 thiếu lời mở theo nhãn: {data['n4_thieu_loi_mo']} | Thiếu đoạn văn: {data['thieu_doan_van']}")
    print(f"{'Dạng':<14} {'Mẹo đáng tin':<32} {'Đúng / ngẫu nhiên':<20} Đầu / sau")
    for code, meta in kinds.items():
        trusted = sorted(((tip, row) for tip, row in meta["meo"].items() if row["dang_tin"]),
                         key=lambda pair: -pair[1]["hon"])
        if not trusted:
            print(f"{code:<14} Không có mẹo đáng tin")
        for tip, row in trusted:
            print(f"{code:<14} {tip:<32} {row['dung']:.1%} / {row['ngau_nhien']:.1%}         "
                  f"{row['dung_dau']:.1%} / {row['dung_sau']:.1%}")


if __name__ == "__main__":
    main()
