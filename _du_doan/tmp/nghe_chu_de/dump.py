import glob, json, os, re, sys

DATA = r"d:\N2\Luyen nghe N2\data"
OUT = r"d:\N2\_du_doan\tmp\nghe_chu_de\items.txt"

def cut(s, n):
    s = (s or "").replace("\r", " ").replace("\n", " ").strip()
    return s[:n]

def load(path):
    txt = open(path, encoding="utf-8").read()
    m = re.search(r'window\.N2DATA\["([^"]+)"\]\s*=\s*', txt)
    obj, _ = json.JSONDecoder().raw_decode(txt, m.end())
    return {m.group(1): obj}

files = sorted(f for f in glob.glob(os.path.join(DATA, "n2-*.js"))
               if not os.path.basename(f).startswith("du-doan") and os.path.basename(f) != "index.js")

lines = []
for f in files:
    data = load(f)
    for key, exam in data.items():
        for md in exam.get("mondai", []):
            n = md.get("n")
            if n not in (1, 2, 3, 5):
                continue
            for it in md.get("items", []):
                script = it.get("script", []) or []
                first = script[0].get("ja", "") if script else ""
                opts = []
                for o in it.get("options", []):
                    if o.get("img") is not None:
                        opts.append("[hình]")
                    else:
                        opts.append(o.get("text", ""))
                # L: next 2 non-ナ lines
                rest = [s for s in script[1:] if s.get("sp") != "ナ"][:2]
                lparts = [f"{s.get('sp','')}:{s.get('ja','')}" for s in rest]
                L = cut(" / ".join(lparts), 140)
                line = (f"{it.get('id')} | m{n} | N: {cut(first,90)} | Q: {cut(it.get('question_ja',''),60)}"
                        f" | O: {cut(' / '.join(opts),200)} | L: {L}")
                lines.append(line)

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
print("total", len(lines))
