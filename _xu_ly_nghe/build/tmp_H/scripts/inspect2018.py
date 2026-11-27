import sys, json
def load(p):
    return json.load(open(p, encoding="utf-8-sig"))
ref = load(r"d:\N2\_xu_ly_nghe\build\items\n2-2026-07.json")
m5 = [m for m in ref["mondai"] if m.get("n") == 5][0]
print("REF m5 keys:", [k for k in m5.keys() if k != "items"])
for it in m5["items"]:
    if str(it["no"]).startswith("3"):
        print("REF", it["id"], it["no"], it["audio"], it["dur"], it["answer_gap"], it["answer"])
        print("   q:", it["question_ja"])
        print("   opts:", [(o["so"], o["text"]) for o in it["options"]])
        print("   script n:", len(it["script"]), "first:", it["script"][0]["ja"][:40] if it["script"] else None)
        print("   keys:", list(it.keys()))
d = load(r"d:\N2\_xu_ly_nghe\build\items\n2-2018-12.json")
m5b = [m for m in d["mondai"] if m.get("n") == 5][0]
print("2018 m5 keys:", [k for k in m5b.keys() if k != "items"])
for i, it in enumerate(m5b["items"]):
    print("2018", i, it["id"], it["no"], it["audio"], it["dur"], it["answer_gap"], it["answer"], len(it["script"]))
it = [x for x in m5b["items"] if x["no"] == "3"][0]
print("2018 item3 q:", it["question_ja"])
print("2018 item3 opts:", [(o["so"], o["text"]) for o in it["options"]])
print("2018 item3 script:", [(s["sp"], s["ja"][:50]) for s in it["script"]])
print("2018 item3 keys:", list(it.keys()))
