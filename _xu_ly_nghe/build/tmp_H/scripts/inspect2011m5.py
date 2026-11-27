import json
for fn in [r"d:\N2\_xu_ly_nghe\build\items\n2-2011-12.json", r"d:\N2\_xu_ly_nghe\build\items\n2-2026-07.json"]:
    ref = json.load(open(fn, encoding="utf-8-sig"))
    print("FILE", fn)
    for m in ref["mondai"]:
        if m.get("n") == 5:
            for it in m["items"]:
                if str(it["no"]).startswith(("2-", "3-")):
                    print("ID", it["id"], "NO", repr(it["no"]), "AUDIO", it["audio"], "DUR", it["dur"], "GAP", it["answer_gap"], "ANS", it["answer"])
                    print("  Q:", it["question_ja"])
                    print("  OPTS:", [(o["so"], o["text"], o["img"], o["vi"]) for o in it["options"]])
                    print("  SCRIPT:", [(s["sp"], s["ja"][:50], s["vi"][:10]) for s in it["script"]])
                    print("  EXPL:", repr(it.get("explain_vi"))[:80], "TRAPS:", repr(it.get("traps_vi"))[:80], "VOCAB:", len(it.get("vocab", [])))
                    print("  KEYS:", list(it.keys()))
