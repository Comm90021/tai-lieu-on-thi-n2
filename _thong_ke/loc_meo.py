"""In các mẹo đáng tin / gần đáng tin theo dạng từ ket_qua.json (Opus 25/11)."""
import json
from pathlib import Path

d = json.loads(Path(__file__).with_name("ket_qua.json").read_text(encoding="utf-8"))
CAN_BIET = ("IT_NHAT", "KHAC_CAU_TRUOC")
for code, info in d["dang"].items():
    rows = []
    for name, m in info["meo"].items():
        if m.get("n", 0) < 30 or any(x in name for x in CAN_BIET):
            continue
        if m["hon"] >= 0.04 or m["hon"] <= -0.06:
            rows.append((m["hon"], name, m))
    rows.sort(reverse=True)
    pb = info.get("phan_bo", {})
    print(f"\n{code} {info.get('ja')} | phân bố {pb.get('dem')} p={pb.get('p', 0):.3f}")
    for hon, name, m in rows:
        flag = "★" if m["dang_tin"] else " "
        print(f"  {flag} {name:28s} n={m['n']:4d} đúng={m['dung']:.3f} vs {m['ngau_nhien']:.3f}"
              f"  đầu={m['dung_dau']:.3f} sau={m['dung_sau']:.3f}")
