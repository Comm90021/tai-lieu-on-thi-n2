import json
ref = json.load(open(r"d:\N2\_xu_ly_nghe\build\items\n2-2026-07.json", encoding="utf-8-sig"))
for m in ref["mondai"]:
    if m.get("n") == 5:
        print("items:", [(it["id"], it["no"]) for it in m["items"]])
        for it in m["items"]:
            if "3" in str(it["no"]):
                print("ID", it["id"], "NO", repr(it["no"]), "AUDIO", it["audio"], "DUR", it["dur"], "GAP", it["answer_gap"], "ANS", it["answer"])
                print("  Q:", it["question_ja"])
                print("  OPTS:", [(o["so"], o["text"], o["img"]) for o in it["options"]])
                print("  SCRIPT:", [(s["sp"], s["ja"][:60]) for s in it["script"]])
                print("  KEYS:", list(it.keys()))
