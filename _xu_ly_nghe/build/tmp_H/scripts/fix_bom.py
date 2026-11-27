import json
p = r"d:\N2\_xu_ly_nghe\build\2011-12\segments.json"
s = json.load(open(p, encoding="utf-8-sig"))
with open(p, "w", encoding="utf-8", newline="\n") as f:
    json.dump(s, f, ensure_ascii=False, indent=2)
print("rewritten, discarded:", s.get("discarded"))
