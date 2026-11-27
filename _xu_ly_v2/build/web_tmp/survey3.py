import json, glob, re, collections
rows = [l.split("\t") for l in open(r"d:\N2\_xu_ly_v2\build\gemini\star_mismatch.tsv", encoding="utf-8").read().split("\n") if l.strip()]
for r in rows[:3]:
    d = json.load(open(r"d:\N2\_xu_ly_v2\build\final\%s.json" % r[0], encoding="utf-8-sig"))
    for s in d["sections"]:
        for mo in s["mondai"]:
            for q in mo["qs"]:
                if str(q["no"]) == r[1]:
                    print(r, json.dumps({k: v for k, v in q.items() if k not in ("phuong_an",)}, ensure_ascii=False))
                    print([(o["so"], o["text"], o["dung"]) for o in q["phuong_an"]])
# star qs: check cau_hoi star slot vs thu_tu
bad = 0
for f in glob.glob(r"d:\N2\_xu_ly_v2\build\final\*.json"):
    d = json.load(open(f, encoding="utf-8-sig"))
    for s in d["sections"]:
        for mo in s["mondai"]:
            if mo["n"] != 8: continue
            for q in mo["qs"]:
                ch = q["cau_hoi"]
                if "thu_tu" not in q: print("no thu_tu", f[-15:], q["no"])
                lines = ch.split("\n")
                last = lines[-1]
                toks = re.findall(r"＿|★", last)
                if len(toks) != 4: bad += 1; print("tok", f[-15:], q["no"], repr(ch))
print(bad)
# oddities in text
c = collections.Counter()
pat = {"パンコン": "パンコン", "人れ": "人れ"}
for f in glob.glob(r"d:\N2\_xu_ly_v2\build\final\*.json"):
    t = open(f, encoding="utf-8-sig").read()
    for k in pat:
        for m in re.finditer(k, t):
            print(f[-15:], k, repr(t[max(0, m.start()-25):m.end()+25]))
