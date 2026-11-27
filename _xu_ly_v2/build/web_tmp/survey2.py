import json, glob, re
d = json.load(open(r"d:\N2\_xu_ly_v2\build\final\n2-2026-07.json", encoding="utf-8-sig"))
def show(q):
    q = dict(q); q["phuong_an"] = [{k: (v if k != "ly_do" else v[:30]) for k, v in o.items()} for o in q["phuong_an"]]
    print(json.dumps(q, ensure_ascii=False)[:1500])
for s in d["sections"]:
    for mo in s["mondai"]:
        if mo["n"] in (3, 8, 9, 10, 12, 14):
            print("==", mo["n"], mo["ja"], mo["instr"][:100]); show(mo["qs"][0])
print(list(d["passages"].items())[0])
print(json.dumps(list(d["passages"].values())[1], ensure_ascii=False)[:1800])
# all passages with key/v
for f in sorted(glob.glob(r"d:\N2\_xu_ly_v2\build\final\*.json")):
    x = json.load(open(f, encoding="utf-8-sig"))
    for pid, p in x["passages"].items():
        if "key" in p:
            print(f[-15:], pid, json.dumps({k: p[k] for k in ("key", "v")}, ensure_ascii=False)[:300]); break
    for s in x["sections"]:
        for mo in s["mondai"]:
            if mo["n"] == 14 and len([m for m in s["mondai"] if m["n"] == 14]) > 1: print("dup14", f)
    for s in x["sections"]:
        for mo in s["mondai"]:
            for q in mo["qs"]:
                if "vi_nguon" in q: print("vi_nguon", f[-15:], q["no"], q["vi_nguon"])
# other fields
import collections
c = collections.Counter()
for f in glob.glob(r"d:\N2\_xu_ly_v2\build\final\*.json"):
    x = json.load(open(f, encoding="utf-8-sig"))
    for s in x["sections"]:
        for mo in s["mondai"]:
            for q in mo["qs"]:
                c[("thu_tu", type(q.get("thu_tu")).__name__)] += 1
                c[("no", type(q["no"]).__name__)] += 1
                c[("passage", type(q.get("passage")).__name__)] += 1
                c[("npa", len(q["phuong_an"]))] += 1
                c[("dap", type(q["dap_an"]).__name__)] += 1
                for o in q["phuong_an"]:
                    c[("dung_vs", bool(o.get("dung")) == (o["so"] == q["dap_an"]))] += 1
                    c[("nghia_empty", not o.get("nghia"))] += 1
                    c[("text_empty", not o.get("text"))] += 1
print(c)
