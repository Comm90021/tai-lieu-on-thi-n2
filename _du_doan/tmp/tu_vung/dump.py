import json, glob, os, re

SRC = r"d:\N2\JLPT N2 - 32 đề web\data"
OUT = r"d:\N2\_du_doan\tmp\tu_vung\items.txt"

CJK = r"\u3000-\u9fff\uff00-\uffef"
RE_GAP = re.compile(r"(?<=[" + CJK + r"])\s+(?=[" + CJK + r"])")


def clean(x):
    if x is None:
        return ""
    x = str(x).replace("\r", " ").replace("\n", " ")
    x = re.sub(r"\s+", " ", x).strip()
    prev = None
    while prev != x:
        prev = x
        x = RE_GAP.sub("", x)
    return x


def load(path):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    k = txt.index('window.N2DATA["')
    i = txt.index("{", txt.index("=", k))
    body = txt[i:].strip()
    if body.endswith(";"):
        body = body[:-1]
    return json.loads(body)


files = sorted(glob.glob(os.path.join(SRC, "n2-*.js")))
files = [f for f in files if os.path.basename(f) != "index.js"
         and "du-doan" not in os.path.basename(f) and "du_doan" not in os.path.basename(f)]

lines = []
for fp in files:
    d = load(fp)
    for sec in d.get("sections", []):
        for md in sec.get("mondai", []):
            n = md.get("n")
            if n not in (1, 2, 3, 4, 5, 6):
                continue
            for q in md.get("qs", []):
                s = clean(q.get("s", "")).replace("<u>", "【").replace("</u>", "】")
                opts = q.get("o", []) or []
                a = q.get("a")
                if n == 6:
                    idx = (a or 1) - 1
                    t = clean(opts[idx].get("t", ""))[:50] if 0 <= idx < len(opts) else ""
                    O = "O: " + str(a) + ")" + t
                else:
                    O = "O: " + " ".join(str(i + 1) + ")" + clean(o.get("t", "")) for i, o in enumerate(opts))
                gn = clean(q.get("gn", ""))[:100]
                lines.append(f"{q['id']} | m{n} | S: {s} | {O} | A: {a} | GN: {gn}")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
print("TOTAL", len(lines))
