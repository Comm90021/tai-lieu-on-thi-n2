import glob, json, os, re

DATA = r"d:\N2\JLPT N2 - 32 đề web\data"
OUT = r"d:\N2\_du_doan\tmp\bai_doc\items.txt"


def load(path):
    t = open(path, encoding="utf-8").read()
    i = t.index('window.N2DATA["')
    j = t.index("= {", i) + 2
    end = t.rindex("};")
    return json.loads(t[j:end + 1])


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s or "")


files = sorted(
    f for f in glob.glob(os.path.join(DATA, "n2-*.js"))
    if os.path.basename(f) not in ("index.js",) and "du-doan" not in f and "du_doan" not in f
)

lines = []
n_bai = 0
n_cau = 0
for f in files:
    d = load(f)
    exam = d["id"]
    passages = d.get("passages", {})
    # group questions by passage id and mondai
    groups = {}  # pid -> {"m": n, "qs": [...]}
    for sec in d["sections"]:
        for md in sec["mondai"]:
            for q in md["qs"]:
                pid = q.get("p")
                if pid is None:
                    continue
                key = str(pid)
                g = groups.setdefault(key, {"m": md["n"], "qs": []})
                g["qs"].append((md["n"], q))
    for pid in sorted(groups, key=lambda x: int(x) if x.isdigit() else 0):
        g = groups[pid]
        pobj = passages.get(pid, {})
        ja = "".join(p.strip() for p in pobj.get("p", []))
        ja = re.sub(r"\s+", "", strip_tags(ja))[:220]
        parts = [f"P {exam}:p{pid} | m{g['m']} | T: {ja}"]
        if g["m"] >= 10:
            qparts = []
            for m, q in g["qs"]:
                qparts.append(f"{q['id']}: {re.sub(r'\s+', '', strip_tags(q.get('s', '')))[:70]}")
                n_cau += 1
            parts.append("Q: " + " ; ".join(qparts))
        lines.append(" | ".join(parts))
        n_bai += 1

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines) + "\n")

print("files:", len(files))
print("bai tong:", n_bai)
print("cau mondai 10-14 tong:", n_cau)
