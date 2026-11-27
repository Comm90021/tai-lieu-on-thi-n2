"""Soi nhanh 2018-07: khoảng lặng quanh 1995-2012 s và độ dài script m5-3 (Opus 25/11)."""
import json
from pathlib import Path

B = Path(r"d:\N2\_xu_ly_nghe\build")
gaps = json.loads((B / "tmp_I" / "2018-07" / "silences.json").read_text(encoding="utf-8-sig"))["gaps"]
print("lặng 1990-2012:", [(round(a, 2), round(b, 2)) for a, b in gaps if b > 1990 and a < 2012])

root = json.loads((B / "items" / "n2-2018-07.json").read_text(encoding="utf-8-sig"))


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


for d in walk(root):
    i = str(d.get("id", ""))
    if i.endswith(("m5-3", "m5-3-1", "m5-3-2", "m5-2", "m4-10", "m4-11")):
        info = {k: (len(v) if isinstance(v, (str, list)) else v) for k, v in d.items()
                if k in ("script", "lines", "transcript", "text", "ja", "dur", "audio")}
        print(i, info)
        for k in ("script", "transcript", "ja", "text"):
            if isinstance(d.get(k), str):
                print("   ", k, d[k][:80].replace("\n", " "), "…", d[k][-60:].replace("\n", " "))
        if isinstance(d.get("lines"), list):
            print("    lines:", len(d["lines"]), "dòng; đầu:", str(d["lines"][:1])[:120], "cuối:", str(d["lines"][-1:])[:120])
