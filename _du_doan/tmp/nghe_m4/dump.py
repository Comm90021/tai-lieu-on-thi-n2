import glob, json, os, re

DATA = r"d:\N2\Luyen nghe N2\data"
OUT = r"d:\N2\_du_doan\tmp\nghe_m4\items.txt"

rows = []
files = sorted(glob.glob(os.path.join(DATA, "n2-*.js")))
for path in files:
    name = os.path.basename(path)
    if name.startswith("du-doan") or name == "index.js":
        continue
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"window\.N2DATA\[\"([^\"]+)\"\]\s*=\s*", text)
    if not m:
        print("NO MATCH", name)
        continue
    body = text[m.end():].strip()
    if body.endswith(";"):
        body = body[:-1]
    data = json.loads(body[body.index("{"):])
    for md in data.get("mondai", []):
        if md.get("n") != 4:
            continue
        for it in md.get("items", []):
            opts = it.get("options", [])
            o = " ".join(f"{op.get('so')}){op.get('text', '')}" for op in opts)
            ex = (it.get("explain_vi") or "").replace("\n", " ").replace("\r", " ")[:160]
            voc = ";".join(v.get("w", "") for v in it.get("vocab", []))
            q = (it.get("question_ja") or "").replace("\n", " ")
            rows.append(f"{it.get('id')} | P: {q} | O: {o} | A: {it.get('answer')} | EX: {ex} | VOC: {voc}")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(rows) + "\n")
print("TOTAL", len(rows))
