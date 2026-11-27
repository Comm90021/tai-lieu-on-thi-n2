import json, glob, collections, re, os
C = collections.Counter()
keys = collections.Counter()
qkeys = collections.Counter()
pk = collections.Counter()
tot = 0
samples = {}
for f in sorted(glob.glob(r"d:\N2\_xu_ly_v2\build\final\*.json")):
    d = json.load(open(f, encoding="utf-8-sig"))
    for k in d: keys[k] += 1
    for s in d["sections"]:
        for mo in s["mondai"]:
            C[(s["key"], mo["n"], mo["ja"], mo["kind"])] += 1
            for q in mo["qs"]:
                tot += 1
                for k in q: qkeys[k] += 1
                samples.setdefault(("k", tuple(sorted(q.keys()))), (f, q["no"]))
    for pid, p in d.get("passages", {}).items():
        if isinstance(p, dict):
            for k in p: pk[k] += 1
        else:
            pk["__str"] += 1
print(tot)
print(keys); print(qkeys); print(pk)
for k, v in sorted(C.items()): print(k, v)
