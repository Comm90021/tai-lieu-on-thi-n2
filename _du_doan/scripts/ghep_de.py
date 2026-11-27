import re
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass
from math import sqrt

from kiem_chung import GIU_LAI, STRATEGIES
from nap import NGHE
from thong_ke_mau import period_bootstrap, ratio, tb, wilson

READ = (5, 5, 3, 7, 5, 5, 12, 5, 4, 5, 8, 2, 3, 2)
LISTEN = (5, 6, 5, 11, 3)
BLOCK_SIZE = {9: 4, 10: 1, 11: 2, 12: 2, 13: 3, 14: 2}
IDS = ("du-doan-chot", "du-doan-1", "du-doan-2", "du-doan-3")
LABELS = ("Đề chốt", "Dự đoán 1", "Dự đoán 2", "Dự đoán 3")
BLANK = re.compile(r"([（(])\s*([0-9０-９]+)\s*([）)])")


@dataclass
class Candidate:
    t: int
    m: int
    rows: tuple
    keys: tuple
    group: str | None
    score: float
    reason: str
    block: object = None
    tie_t: int | None = None


def quota(per_exam, size):
    complete = [Counter(xs) for xs in per_exam if len(xs) == size and all(xs)]
    modes = Counter(tuple(sorted(x.items())) for x in complete)
    if modes:
        signature, n = modes.most_common(1)[0]
        if n / len(per_exam) >= .40:
            return dict(signature)
    counts = Counter()
    known = 0
    for xs in per_exam:
        xs = [x for x in xs if x]
        if xs:
            counts.update({c: n/len(xs)*size for c, n in Counter(xs).items()})
            known += 1
    if not known:
        return {}
    weights = {c: x/known for c, x in counts.items()}
    result = {c: int(v) for c, v in weights.items()}
    for c in sorted(weights, key=lambda c: (-(weights[c]-result[c]), c))[:size-sum(result.values())]:
        result[c] += 1
    return result


def vector(data, block):
    result = {}
    for key in ("the_loai", "chu_de"):
        if value := block.label.get(key):
            result[key, value] = 1
    qs = [data.question_labels.get(r.id, {}).get("dang_hoi") for r in block.rows]
    counts = Counter(q for q in qs if q)
    for q, n in counts.items():
        result["dang_hoi", q] = n/len(qs)
    return result


def cosine(a, b):
    scale = sqrt(sum(x*x for x in a.values()) * sum(x*x for x in b.values()))
    return sum(v*b.get(k, 0) for k, v in a.items())/scale if scale else 0


_NHAN_GOC = None


def _nhan_goc(key):
    # Opus 25/11: hiện lại dạng gốc có "〜" (vd お〜申し上げる) thay cho khóa đã chuẩn hóa
    global _NHAN_GOC
    if _NHAN_GOC is None:
        import json, os
        from pathlib import Path
        from nap import chuan
        _NHAN_GOC = {}
        thu_muc = Path(os.environ.get("DUDOAN_NHAN", Path(__file__).resolve().parent.parent / "nhan"))
        for ten, truong in (("ngu_phap.json", "diem_np"), ("nghe_m4.json", "bieu_hien")):
            try:
                for v in json.load(open(thu_muc / ten, encoding="utf-8")).values():
                    goc = (v or {}).get(truong) or ""
                    if goc:
                        _NHAN_GOC.setdefault(chuan(goc), goc)
            except Exception:
                pass
    return _NHAN_GOC.get(key, key)


def reason_key(data, seen, key, score):
    ts = seen.get(key, ())
    labels = ", ".join(data.exams[t]["label"] for t in ts)
    return f"{_nhan_goc(key)} · ra {len(ts)} lần ({labels}) · điểm {score:.3f}"


class Plan:
    def __init__(self, data, ranker, t, chosen, listening=True):
        self.data = data
        self.t = t
        self.read = {}
        self.listen = {}
        self.exceptions = {}
        self.quotas = {}
        self.n = {m: v for m, v in enumerate(READ, 1)}
        self.n.update({m: self.n[m]//size for m, size in BLOCK_SIZE.items()})
        self.scores = {k: ranker.scores(k, t, s) for k, s in chosen.items()}
        self.seen = {k: ranker.context(k, t)[0] for k in chosen}
        self.build_read()
        if listening:
            self.build_listen()

    def build_read(self):
        data, t = self.data, self.t
        for m in range(1, 9):
            kind = "V" if m <= 6 else "G"
            latest, unkeyed = {}, []
            for exam in data.doc[:t]:
                for r in exam.get(m, ()):
                    if r.key:
                        latest[r.key] = r
                    else:
                        unkeyed.append(r)
            rows = list(latest.values()) + (unkeyed if m == 8 else [])
            self.read[m] = [
                Candidate(r.t, m, (r,), (r.key,) if r.key else (), r.label.get("tu_loai"),
                          score, reason_key(data, self.seen[kind], r.key, score) if r.key
                          else "Câu xếp thứ tự · ô ★ · chưa có khóa ngữ pháp",
                          tie_t=self.seen[kind].get(r.key, [r.t])[-1])
                for r in rows for score in [self.scores[kind].get(r.key, 0)]]
            if m in (1, 2, 4, 5, 6):
                self.quotas["doc", m] = quota(
                    [[r.label.get("tu_loai") for r in exam.get(m, ())] for exam in data.doc[max(0,t-12):t]],
                    self.n[m])
        for m, size in BLOCK_SIZE.items():
            groups = [[b for b in ex.get(m, ()) if len(b.rows) == size and b.raw.get("p")
                       and (m != 9 or {r.no for r in b.rows} <= blank_numbers(b.raw))]
                      for ex in data.blocks[:t]]
            recent = [vector(data, b) for bs in groups[-12:] for b in bs]
            reference = sum_vectors(recent)
            self.read[m] = []
            for bs in groups:
                for b in bs:
                    keys = tuple(r.key for r in b.rows if r.key)
                    if len(set(keys)) != len(keys):
                        continue
                    typical = cosine(vector(data, b), reference)
                    grammar = tb(self.scores["G"].get(k, 0) for k in keys) or 0
                    genre = b.label.get("the_loai")
                    details = " · ".join(x for x in (genre, b.label.get("chu_de")) if x)
                    reason = f"Bài điển hình 問題{m} · {details} ({typical:.3f})" if details else (
                        f"Bộ {size} câu 問題{m} · chưa có nhãn bài đọc")
                    if m == 9:
                        reason += f" · điểm ngữ pháp TB {grammar:.3f}"
                    self.read[m].append(Candidate(b.t, m, tuple(b.rows), keys, genre,
                                                  typical + grammar, reason, b))
            if m in (10, 11):
                self.quotas["doc", m] = quota([[b.label.get("the_loai") for b in bs] for bs in groups[-12:]],
                                               self.n[m])

    def build_listen(self):
        data, t = self.data, self.t
        fields = ("boi_canh", "quan_he", "chu_de", "loai_cau_hoi")
        for m in range(1, 6):
            exams = [exam.get(m, ()) for exam in data.nghe[:t]]
            ms = fields if m <= 3 else ("chuc_nang",) if m == 4 else ("chu_de",)
            counts = {f: Counter(r.label[f] for ex in exams[-12:] for r in ex if r.label.get(f)) for f in ms}
            totals = {f: sum(counts[f].values()) for f in ms}
            def typical(row):
                return sum(counts[f][row.label.get(f)]/totals[f] if totals[f] else 0 for f in ms)/len(ms)
            self.listen[m] = []
            if m <= 3:
                self.quotas["nghe", m] = quota([[r.label.get("boi_canh") for r in ex] for ex in exams[-12:]],
                                                LISTEN[m-1])
            for ex in exams:
                if m == 5:
                    entries = m5_blocks(ex)
                else:
                    entries = [(r,) for r in ex]
                for rs in entries:
                    r = rs[0]
                    group = r.label.get("chuc_nang" if m == 4 else "boi_canh")
                    keys = (r.key,) if r.key else ()
                    score = tb(typical(row) for row in rs) or 0
                    labels = " · ".join(str(r.label[f]) for f in ms if r.label.get(f))
                    reason = f"Nghe điển hình 問題{m} · {labels} ({score:.3f})" if labels else (
                        f"Nghe 問題{m} · chọn theo kỳ nguồn khi thiếu nhãn")
                    if m == 4:
                        score = self.scores["L4"].get(r.key, 0) + .5*score
                        # Opus 25/11 (nghiên cứu nhịp 問題4): biểu hiện ra ở 1–2 kỳ trước gần như không ra lại → đẩy xuống.
                        # Kiểm chứng ngược top 44: thẩm định 34,5% → 36,4%, giữ lại 40,0% → 43,6%. Cộng điểm cho kỳ cách 3
                        # không hơn ở thẩm định (hòa) → không dùng (chọn cách đơn giản).
                        ts = set(self.seen["L4"].get(r.key, ())) if r.key else set()
                        nhip = " · ra ở kỳ cách 3 lượt (nhịp 3 kỳ)" if (t - 3) in ts else ""
                        if ts & {t - 1, t - 2}:
                            score -= 100
                            nhip = ""
                        if r.key:
                            reason = reason_key(data, self.seen["L4"], r.key, score) + nhip
                            if group:
                                reason += f" · {group}"
                    self.listen[m].append(Candidate(r.t, m, rs, keys, group, score, reason))


def sum_vectors(vectors):
    result = defaultdict(float)
    for x in vectors:
        for key, value in x.items():
            result[key] += value
    return result


def m5_blocks(rows):
    single, pairs = [], defaultdict(dict)
    for r in rows:
        if "-" not in r.no:
            single.append((r,))
        else:
            stem, order = r.no.rsplit("-", 1)
            pairs[stem, r.raw["audio"]][order] = r
    return single + [(p["1"], p["2"]) for p in pairs.values() if set(p) == {"1", "2"}]


def snake(size):
    yield from (0 for _ in range(size))
    for i in range(size):
        yield from ((1, 2, 3) if i % 2 == 0 else (3, 2, 1))


def feasible_sources(supply, sources, needs):
    # Điều kiện Hall cho mọi tập con của 4 đề, mỗi đề dùng một bộ/kỳ.
    active = [j for j, n in enumerate(needs) if n]
    if not active:
        return True
    availability = {t: sum(1 << j for j in active if not sources[j][t])
                    for t, n in supply.items() if n}
    for group in range(1, 1 << len(needs)):
        selected = [j for j in active if group & (1 << j)]
        if len(selected) != group.bit_count():
            continue
        if sum(needs[j] for j in selected) > sum(
            min(supply[t], (group & mask).bit_count()) for t, mask in availability.items()
        ):
            return False
    return True


def allocate(candidates, size, quota_map, source_limit, used, rng, *, soft_source=False, functions=False,
             lookahead=False, spare=None):
    ranked = (sorted(candidates, key=lambda _: rng.random()) if rng else
              sorted(candidates, key=lambda c: (-c.score, -(c.t if c.tie_t is None else c.tie_t), c.rows[0].id)))
    if spare is not None:
        ranked.append(spare)
    keyed_first = bool(ranked and ranked[0].m == 8)
    key_pool = [c for c in ranked if c.keys] if keyed_first else ranked
    fallback = [c for c in ranked if not c.keys] if keyed_first else []
    result = [[] for _ in range(4)]
    sources = [Counter() for _ in range(4)]
    categories = [Counter() for _ in range(4)]
    local = set()
    supply = Counter(c.t for c in ranked) if lookahead else None
    needs = [size] * 4
    for j in snake(size):
        needed = {k for k, n in quota_map.items() if categories[j][k] < n}
        def valid(c):
            return (id(c) not in local and not any(k in used for k in c.keys)
                    and (not functions or not c.group or categories[j][c.group] < 3))
        def room(c):
            if sources[j][c.t] >= source_limit:
                return False
            if not lookahead:
                return True
            supply[c.t] -= 1
            sources[j][c.t] += 1
            needs[j] -= 1
            fits = feasible_sources(supply, sources, needs)
            supply[c.t] += 1
            sources[j][c.t] -= 1
            needs[j] += 1
            return fits
        row = next((c for c in key_pool if valid(c) and (not needed or c.group in needed) and room(c)), None)
        if row is None and needed:
            # Hạn ngạch nhãn có thể thiếu nhóm. Giữ giới hạn nguồn nếu còn ứng viên.
            row = next((c for c in key_pool if valid(c) and room(c)), None)
        if row is None and soft_source:
            row = next((c for c in key_pool if valid(c)), None)
        if row is None and fallback:
            row = next((c for c in fallback if valid(c) and room(c)), None)
            if row is None:
                row = next((c for c in fallback if valid(c)), None)
        if row is None:
            raise ValueError(f"Không đủ ứng viên m{ranked[0].m if ranked else '?'} để ghép đề {j}")
        used.update(row.keys)
        local.add(id(row))
        result[j].append(row)
        sources[j][row.t] += 1
        categories[j][row.group] += 1
        if lookahead:
            supply[row.t] -= 1
            needs[j] -= 1
    return result


def ghep_de(plan, rng=None):
    reading, listening = [dict() for _ in range(4)], [dict() for _ in range(4)]
    used = set()
    # Giữ nguyên các bộ m9 và ưu tiên nguồn ít lựa chọn ở m8 trước khi lấy câu rời.
    for m in (9, 8, *range(1, 8), *range(10, 15)):
        candidates = plan.read[m]
        spare = None
        if m == 11 and len(candidates) == 4*plan.n[m]-1 and plan.t in GIU_LAI:
            supply = Counter(c.t for c in candidates)
            eligible = [c for c in candidates if supply[c.t] < 4]
            extra = rng.choice(eligible) if rng else max(eligible, key=lambda c: (c.score, c.t))
            spare = Candidate(**vars(extra))
            plan.exceptions[m] = "Thiếu 1/16 bộ khác nhau trong kho quá khứ. Dùng lại 1 bộ giữa hai đề."
        portions = allocate(candidates, plan.n[m], plan.quotas.get(("doc", m), {}),
                            2 if m <= 8 else 1, used, rng, soft_source=m <= 8,
                            lookahead=m == 11 and len(candidates) < 26, spare=spare)
        for j, portion in enumerate(portions):
            reading[j][m] = portion
    if not plan.listen:
        return reading, listening
    used = set()
    for m in range(1, 6):
        candidates = plan.listen[m]
        if m == 5:
            a, b = (allocate([c for c in candidates if len(c.rows) == size], 1, {}, 1, used, rng)
                    for size in (1, 2))
            portions = [x+y for x, y in zip(a, b)]
        else:
            portions = allocate(candidates, LISTEN[m-1], plan.quotas.get(("nghe", m), {}),
                                1, used, rng, functions=m == 4)
        for j, portion in enumerate(portions):
            listening[j][m] = portion
    return reading, listening


def coverage(exams, targets):
    slots = [[], []]
    for index, exam in enumerate(exams):
        keys = defaultdict(set)
        for choices in exam.values():
            for c in choices:
                for r in c.rows:
                    if r.key:
                        keys[r.kind].add(r.key)
        if not index:
            slots[0] = keys
            slots[1] = defaultdict(set)
        for kind in targets:
            slots[1][kind].update(keys[kind])
    return {(scope, kind): len(slot[kind] & current) for scope, slot in zip(("chot", "ca_4"), slots)
            for kind, current in targets.items()}


def simulate(data, hist, ranker, chosen, rng):
    results = []
    base = dict.fromkeys(chosen, "S1")
    for t in GIU_LAI:
        targets = {k: hist.keys[k][t] for k in ("V", "G")}
        plan = Plan(data, ranker, t, chosen, listening=False)
        selected = coverage(ghep_de(plan)[0], targets)
        s1 = coverage(ghep_de(Plan(data, ranker, t, base, listening=False))[0], targets)
        random_sum = Counter()
        for _ in range(200):
            random_sum.update(coverage(ghep_de(plan, rng)[0], targets))
        modes = {"chon": selected, "S1": s1, "ngau_nhien": {k: v/200 for k, v in random_sum.items()}}
        results.append(dict(t=t, ky=data.exams[t]["ky"], ngoai_le_ghep=plan.exceptions, **{
            mode: {scope: {kind: dict(trung=hits[scope, kind], tong=len(targets[kind]),
                                    ti_le=ratio(hits[scope, kind], len(targets[kind])))
                           for kind in targets} for scope in ("chot", "ca_4")}
            for mode, hits in modes.items()}))
    summary = {}
    for mode in ("chon", "S1", "ngau_nhien"):
        summary[mode] = {}
        for scope in ("chot", "ca_4"):
            summary[mode][scope] = {}
            for kind in ("V", "G"):
                rows = [r[mode][scope][kind] for r in results]
                n, hits = sum(r["tong"] for r in rows), sum(r["trung"] for r in rows)
                rates = [r["ti_le"] for r in rows if r["ti_le"] is not None]
                interval = period_bootstrap(rates) if mode == "ngau_nhien" else wilson(hits, n)
                summary[mode][scope][kind] = dict(ti_le=tb(rates), trung=hits, tong=n, ci95=interval)
    return dict(so_lan_ngau_nhien=200, theo_ky=results, tong_hop=summary)


def replace_blanks(obj, mapping):
    if isinstance(obj, str):
        def replace(match):
            n = int(match[2])
            return f"{match[1]}{mapping[n]}{match[3]}" if n in mapping else match[0]
        return BLANK.sub(replace, obj)
    if isinstance(obj, list):
        return [replace_blanks(v, mapping) for v in obj]
    if isinstance(obj, dict):
        return {k: replace_blanks(v, mapping) for k, v in obj.items()}
    return obj


def blank_numbers(passage):
    return {int(match[2]) for p in passage["p"] for match in BLANK.finditer(p)}


def make_outputs(data, reading, listening, chosen, simulation, backtest):
    docs, audios, metadata, summaries = [], [], [], []
    for j, (exam_id, label) in enumerate(zip(IDS, LABELS)):
        result = simulation["tong_hop"]["chon"]["chot" if j == 0 else "ca_4"]
        scope = "Đề chốt" if j == 0 else "cả 4 đề"
        # Opus 25/11: ghi chú bằng lời dễ hiểu (số liệu giữ nguyên từ mô phỏng)
        ten = {"tan_suat": "ra nhiều lần nhất", "tranh_gan": "hay ra nhưng không ra trong 3 kỳ gần nhất",
               "gan_day": "ra gần đây", "do_tre": "theo nhịp lặp lại", "cung_mua": "cùng mùa thi",
               "nhieu_len_dap_an": "từng là phương án nhiễu", "vong_van_ban": "từng xuất hiện trong bài",
               "ket_hop": "kết hợp nhiều dấu hiệu"}
        cach = (f"từ vựng: {ten.get(STRATEGIES[chosen['V']], STRATEGIES[chosen['V']])}; "
                f"ngữ pháp: {ten.get(STRATEGIES[chosen['G']], STRATEGIES[chosen['G']])}")
        r4 = simulation["tong_hop"]["chon"]["ca_4"]
        rn = simulation["tong_hop"].get("ngau_nhien", {}).get("ca_4")
        so_nn = f" (ghép ngẫu nhiên: {rn['V']['ti_le']:.0%} và {rn['G']['ti_le']:.0%})" if rn else ""
        if j == 0:
            note = (f"Câu có điểm dự đoán cao nhất ({cach}); đọc hiểu chọn bài điển hình nhất. "
                    f"Kiểm chứng ngược 5 kỳ gần nhất: riêng đề này chứa {result['V']['ti_le']:.0%} từ vựng và "
                    f"{result['G']['ti_le']:.0%} ngữ pháp của đề thật; cả 4 đề cộng lại: "
                    f"{r4['V']['ti_le']:.0%} và {r4['G']['ti_le']:.0%}{so_nn}.")
        else:
            note = (f"Câu có điểm dự đoán xếp tiếp theo ({cach}), chia đều cho 3 đề. Cả 4 đề cộng lại chứa "
                    f"{r4['V']['ti_le']:.0%} từ vựng và {r4['G']['ti_le']:.0%} ngữ pháp của một đề thật "
                    f"(kiểm chứng ngược 5 kỳ gần nhất){so_nn}.")
        l4 = backtest["L4"]["chien_luoc_chi_tiet"][chosen["L4"]]["giu_lai"]["hit_at"]["4"]["hit"]
        ln = ((("Câu điểm cao nhất. " if j == 0 else "Câu xếp tiếp theo, chia đều cho 3 đề. ")
               + f"問題4: biểu hiện hay ra lại nhất (kiểm chứng ngược 5 kỳ gần nhất: danh sách đứng đầu trúng "
               f"{l4:.0%} biểu hiện của đề thật). 問題1–3, 5: tình huống điển hình của 12 kỳ gần nhất.")
              if l4 is not None else
              "Chọn bài nghe theo cấu trúc và nhãn sẵn có. Chưa đo được tỉ lệ trúng 問題4.")
        common = dict(id=exam_id, label=label, du_doan=True)
        doc = dict(**common, y=2026, m=12, ghi_chu=note, passages={}, sections=[])
        audio = dict(**common, ky="2026-12", ghi_chu=ln,
                     status=dict.fromkeys(("audio", "script", "answers", "vi"), True), mondai=[])
        summary = dict(**common, doc=[], nghe=[])
        no = 0
        sec_counts = {}
        for section in data.raw_doc[-1]["sections"]:
            out_section = dict(section, mondai=[])
            doc["sections"].append(out_section)
            before = no
            for group in section["mondai"]:
                m = group["n"]
                if not group["qs"]:
                    continue
                out_group = dict(group, qs=[])
                out_section["mondai"].append(out_group)
                for c in reading[j][m]:
                    pid = None
                    mapping = {r.no: no+i for i, r in enumerate(c.rows, 1)}
                    if c.block:
                        pid = str(len(doc["passages"]) + 1)
                        block = deepcopy(c.block.raw)
                        if m == 9:
                            block = replace_blanks(block, mapping)
                        doc["passages"][pid] = block
                    for r in c.rows:
                        no += 1
                        question = deepcopy(r.raw)
                        if pid:
                            question["p"] = pid
                        src = dict(de=data.exams[r.t]["id"], label=data.exams[r.t]["label"], no=r.no)
                        question.update(id=f"{exam_id}-{no}", no=no, src=src, ly_do=c.reason)
                        out_group["qs"].append(question)
                        summary["doc"].append(dict(id=question["id"], no=no, mondai=m, khoa=r.key,
                                                   loai=r.kind, diem=c.score, src=src, ly_do=c.reason))
            sec_counts[section["key"]] = no-before
        for group in data.raw_nghe[-1]["mondai"]:
            m = group["n"]
            out_group = dict(group, items=[])
            audio["mondai"].append(out_group)
            for c in listening[j][m]:
                for r in c.rows:
                    item = deepcopy(r.raw)
                    new_no = ("1", "2-1", "2-2")[len(out_group["items"])] if m == 5 else str(len(out_group["items"])+1)
                    src = dict(id=r.id, ky=data.exams[r.t]["ky"], label=data.exams[r.t]["label"], n=m, no=r.no)
                    item.update(id=f"{exam_id}-m{m}-{new_no}", no=new_no, src=src, ly_do=c.reason)
                    out_group["items"].append(item)
                    summary["nghe"].append(dict(id=item["id"], no=new_no, mondai=m, khoa=r.key,
                                                loai=r.kind, diem=c.score, src=src, ly_do=c.reason))
        docs.append(doc)
        audios.append(audio)
        summaries.append(summary)
        metadata.append(dict(**common, y=2026, m=12, total=no, counts=sec_counts,
                             mondai=dict(enumerate(READ, 1)), ghi_chu=note))
    return docs, audios, {"exams": metadata}, summaries


def validate(docs, audios, summaries):
    used = {"doc": set(), "nghe": set()}
    unknown = Counter()
    ids = set()
    blocks = set()
    for doc, audio, summary in zip(docs, audios, summaries):
        groups = [g for sec in doc["sections"] for g in sec["mondai"]]
        assert tuple(len(g["qs"]) for g in groups) == READ
        assert [q["no"] for g in groups for q in g["qs"]] == list(range(1, 72))
        assert tuple(len(g["items"]) for g in audio["mondai"]) == LISTEN
        for g in groups:
            if g["n"] in (10, 11):
                by_passage = {q["p"]: q["src"]["de"] for q in g["qs"]}
                assert len(by_passage) == len(set(by_passage.values()))
            for q in g["qs"]:
                assert q["src"] and q["ly_do"] and q["id"] not in ids
                ids.add(q["id"])
                if q.get("p"):
                    assert q["p"] in doc["passages"]
                    original = (q["src"]["de"], q["src"]["no"])
                    assert original not in blocks
                    blocks.add(original)
            if g["n"] == 9:
                pid = g["qs"][0]["p"]
                shown = blank_numbers(doc["passages"][pid])
                required = {q["no"] for q in g["qs"]}
                old = {q["src"]["no"] for q in g["qs"]}
                assert required <= shown and not (shown & (old-required)), (doc["id"], old, required, shown)
        for g in audio["mondai"]:
            assert (NGHE / g["intro_audio"]).is_file()
            if g["n"] <= 4:
                assert len(g["items"]) == len({r["src"]["ky"] for r in g["items"]})
            for r in g["items"]:
                assert r["src"] and r["ly_do"] and r["id"] not in ids
                ids.add(r["id"])
                assert (NGHE / r["audio"]).is_file(), r["audio"]
                assert r["answer"] in {o["so"] for o in r["options"]}
            if g["n"] == 5:
                a, b, c = g["items"]
                assert [a["no"], b["no"], c["no"]] == ["1", "2-1", "2-2"]
                assert b["audio"] == c["audio"] != a["audio"]
        for name in used:
            for row in summary[name]:
                if not row["khoa"]:
                    if row["loai"]:
                        unknown[name, row["mondai"]] += 1
                    continue
                assert row["khoa"] not in used[name], row
                used[name].add(row["khoa"])
    return dict(dat=True, so_doc=len(docs), so_nghe=len(audios),
                khong_co_khoa={f"{a}.{m}": n for (a, m), n in unknown.items()})

