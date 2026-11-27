"""Mô phỏng thực tế mẹo "ô ít gặp": chỉ biết chắc một phần (f) các câu còn lại (Opus 25/11).

- Với mỗi câu q (coi là câu bí), mỗi câu khác cùng kỳ + cùng phạm vi được "biết chắc" với xác suất f.
- Đếm đáp án các câu biết chắc, khoanh vị trí ít nhất (hòa → điểm kỳ vọng).
- Lặp R lần, lấy trung bình. Phạm vi: mondai hoặc phần (moji / bunpou / dokkai / nghe).
- Thêm: tỷ lệ (kỳ, phần) có phân bố đáp án gần như đều tuyệt đối (max - min <= 1).
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import thong_ke as T  # noqa: E402

R = 100
FS = (0.5, 0.7, 0.9, 1.0)
rng = random.Random(2511)

questions, kinds, _, _ = T.load()
# đổi sang tuple: 0 nguon, 1 ky, 2 dang, 3 phan, 4 k, 5 opts, 6 ans
questions = [(q.nguon, q.ky, q.dang, q.phan, q.k, q.opts, q.ans) for q in questions]
by_section = defaultdict(list)
by_mondai = defaultdict(list)
for i, q in enumerate(questions):
    by_section[(q[0], q[1], q[3])].append(i)
    by_mondai[(q[0], q[1], q[2])].append(i)


def guess_score(q, others, f):
    total = 0.0
    reps = 1 if f >= 1.0 else R
    for _ in range(reps):
        cnt = Counter(questions[j][6] for j in others if rng.random() < f)
        vals = {p: cnt.get(p, 0) for p in range(1, q[4] + 1)}
        low = min(vals.values())
        tied = [p for p, v in vals.items() if v == low]
        total += (q[6] in tied) / len(tied)
    return total / reps


out = {"f": FS, "phan": {}, "dang": {}, "can_bang": {}}
for scope_name, groups in (("phan", by_section), ("mondai", by_mondai)):
    acc = defaultdict(lambda: defaultdict(list))  # nhóm -> f -> điểm
    for key, idx in groups.items():
        for i in idx:
            q = questions[i]
            others = [j for j in idx if j != i]
            for f in FS:
                s = guess_score(q, others, f) if f < 1.0 else guess_score(q, others, 1.0)
                acc[("phan", q[3])][f].append(s)
                acc[("dang", q[2])][f].append(s)
    for (kind, name), per_f in acc.items():
        out.setdefault(kind + "_" + scope_name, {})[name] = {
            str(f): round(sum(v) / len(v), 3) for f, v in per_f.items()} | {"n": len(per_f[1.0])}

# Phân bố đáp án theo (kỳ, phần)
bal = defaultdict(lambda: [0, 0])
examples = defaultdict(list)
for (src, ky, sec), idx in by_section.items():
    k = questions[idx[0]][4] if sec != "nghe" else 4
    cnt = Counter(questions[i][6] for i in idx if questions[i][4] == 4)
    vals = [cnt.get(p, 0) for p in range(1, 5)]
    bal[sec][1] += 1
    if max(vals) - min(vals) <= 1:
        bal[sec][0] += 1
    examples[sec].append((ky, vals))
out["can_bang"] = {sec: {"deu_tuyet_doi": a, "tong": b} for sec, (a, b) in bal.items()}
out["vi_du"] = {sec: sorted(v)[-6:] for sec, v in examples.items()}

Path(__file__).with_name("mo_phong.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "vi_du"}, ensure_ascii=False, indent=1))
print("Ví dụ phân bố (kỳ, [số đáp án 1,2,3,4]) 6 kỳ mới nhất:")
for sec, v in out["vi_du"].items():
    print(" ", sec, v)
