import sys, json
sys.path.insert(0, r"d:\N2\_xu_ly_nghe\build\tmp_H\scripts")
p = r"d:\N2\_xu_ly_nghe\build\items\n2-2011-12.json"
d = json.load(open(p, encoding="utf-8-sig"))
m4 = [m for m in d["mondai"] if m.get("n") == 4][0]
for it in m4["items"]:
    q = "?" in json.dumps(it, ensure_ascii=False).replace("???", "")
    print(it["id"], it["no"], it["dur"], it["answer_gap"], it["answer"], [s["sp"] for s in it["script"]], [o["so"] for o in it["options"]])
print("bad_m4_6_text:", [o["text"] for o in m4["items"][5]["options"]])
print("m4-1 script:", [(s["sp"], s["ja"]) for s in m4["items"][0]["script"]])
print("m4-5 script:", [(s["sp"], s["ja"]) for s in m4["items"][4]["script"]])
print("m4-5 keys:", list(m4["items"][4].keys()))
# list all corrupted '?'-only strings in whole file
bad = []
def walk(o, path):
    if isinstance(o, dict):
        for k, v in o.items(): walk(v, path + "." + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, path + "[%d]" % i)
    elif isinstance(o, str) and "???" in o:
        bad.append(path)
walk(d, "")
print("corrupted strings count:", len(bad))
print(bad[:40])
