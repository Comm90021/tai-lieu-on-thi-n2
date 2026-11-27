import json, os, re, glob, sys

DATA = r"d:\N2\JLPT N2 - 32 đề web\data"
OUT = r"d:\N2\_du_doan\tmp\ngu_phap\items.txt"

def load_js(path):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    m = re.search(r'window\.N2DATA\["[^"]+"\]\s*=\s*', txt)
    j = txt.index("{", m.end())
    body = txt[j:].rstrip()
    if body.endswith(";"):
        body = body[:-1]
    return json.loads(body)

FW = str.maketrans("０１２３４５６７８９（）", "0123456789()")

def norm_nospace(s):
    s = re.sub(r"\s+", "", s or "")
    return s

def one_line(s):
    return re.sub(r"\s+", " ", s or "").strip()

files = sorted(glob.glob(os.path.join(DATA, "n2-*.js")))
files = [f for f in files if os.path.basename(f) != "index.js"
         and not os.path.basename(f).startswith("du-doan")
         and "du_doan" not in os.path.basename(f)]

lines = []
for fp in files:
    d = load_js(fp)
    passages = d.get("passages", {}) or {}
    for sec in d.get("sections", []):
        for md in sec.get("mondai", []):
            n = md.get("n")
            if n not in (7, 8, 9):
                continue
            for q in md.get("qs", []):
                qid = q.get("id")
                if n == 9:
                    pid = str(q.get("p", ""))
                    ptxt = "".join(passages.get(pid, {}).get("p", []))
                    ptxt = norm_nospace(ptxt).translate(FW)
                    ph = "(%s)" % q.get("no")
                    k = ptxt.find(ph)
                    if k >= 0:
                        a0 = max(0, k - 50)
                        a1 = min(len(ptxt), k + len(ph) + 50)
                        snippet = ptxt[a0:a1].replace(ph, "（%s）" % q.get("no"))
                    else:
                        snippet = "[KHONG TIM THAY O " + ph + "] " + ptxt[:100]
                    s_field = snippet
                else:
                    s_field = one_line(norm_nospace(q.get("s", "")))
                opts = q.get("o", [])
                o_field = " ".join("%d)%s" % (i + 1, norm_nospace(o.get("t", ""))) for i, o in enumerate(opts))
                gn = one_line(q.get("gn", ""))[:120]
                parts = [qid, "m%d" % n, "S: " + s_field, "O: " + o_field, "A: %s" % q.get("a")]
                if n == 8:
                    tt = q.get("tt")
                    tt_s = ",".join(str(x) for x in tt) if isinstance(tt, list) else str(tt or "")
                    parts.append("TT: " + tt_s)
                parts.append("GN: " + gn)
                lines.append(" | ".join(parts))

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")

print("files:", len(files))
print("total lines:", len(lines))
