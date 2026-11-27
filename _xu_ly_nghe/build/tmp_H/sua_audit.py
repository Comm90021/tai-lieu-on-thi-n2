# Cập nhật số câu trong audit.json sau khi thợ H thêm 2011-12 m4-7 và tách 2018-12 m5-3 (25/11/2026).
import json
for ky, m, c in (("2011-12", "4", 11), ("2018-12", "5", 4)):
    p = rf"d:\N2\_xu_ly_nghe\build\{ky}\audit.json"
    a = json.load(open(p, encoding="utf-8"))
    print(ky, "m" + m, a["counts"].get(m), "->", c)
    a["counts"][m] = c
    json.dump(a, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
