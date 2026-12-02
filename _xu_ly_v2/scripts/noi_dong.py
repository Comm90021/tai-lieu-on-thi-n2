"""Nối dòng bài đọc bị ngắt giữa câu (02/12/2026).
  py noi_dong.py ungvien  -> build/noi_dong/ung_vien/<eid>.json : [{"k": "<pid>|<i>", "truoc": ..., "sau": ...}]
  py noi_dong.py apply    -> đọc build/noi_dong/quyet_dinh/<eid>.json {"<pid>|<i>": "noi"|"giu"}, nối vào data/*.js
Quyết định lưu theo cặp văn bản (truoc,sau) nên chạy lại không hỏng; render_web.py gọi noi_theo_quyet_dinh()."""
import glob, json, os, re, sys
WEB = r"d:\N2\JLPT N2 - 32 đề web\data"
ND = r"d:\N2\_xu_ly_v2\build\noi_dong"
END = re.compile(r"[。」』）\)？！?!：:]$")

def load_js(f):
    t = open(f, encoding="utf-8").read(); i = t.index("= {") + 2
    return t[:i], json.loads(t[i:].rstrip().rstrip(";"))

def pairs_noi(eid):
    """tập (truoc, sau) cần nối, từ file quyết định + ứng viên"""
    qf, uf = os.path.join(ND, "quyet_dinh", eid + ".json"), os.path.join(ND, "ung_vien", eid + ".json")
    if not (os.path.exists(qf) and os.path.exists(uf)): return set()
    q = json.load(open(qf, encoding="utf-8")); u = json.load(open(uf, encoding="utf-8"))
    return {(c["truoc"], c["sau"]) for c in u if q.get(c["k"]) == "noi"}

def noi_theo_quyet_dinh(eid, ps):
    S = pairs_noi(eid)
    if not S: return ps
    out = [ps[0]] if ps else []
    orig_prev = ps[0] if ps else None
    for b in ps[1:]:
        if (orig_prev, b) in S: out[-1] = out[-1] + b
        else: out.append(b)
        orig_prev = b
    return out

def main(mode):
    files = sorted(glob.glob(os.path.join(WEB, "n2-*.js"))) + [os.path.join(WEB, "du-doan-chot.js")]
    tot = 0
    for f in files:
        head, d = load_js(f); eid = d["id"]
        if mode == "ungvien":
            c = []
            for pid, p in d.get("passages", {}).items():
                ps = p["p"]
                for i in range(1, len(ps)):
                    a = ps[i - 1].strip()
                    if END.search(a) or re.fullmatch(r"[（(]?\d+[)）]?", a): continue
                    c.append({"k": "%s|%d" % (pid, i), "truoc": ps[i - 1], "sau": ps[i]})
            json.dump(c, open(os.path.join(ND, "ung_vien", eid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            tot += len(c)
        else:
            n0 = sum(len(p["p"]) for p in d.get("passages", {}).values())
            for p in d.get("passages", {}).values(): p["p"] = noi_theo_quyet_dinh(eid, p["p"])
            n1 = sum(len(p["p"]) for p in d.get("passages", {}).values())
            if n1 != n0:
                open(f, "w", encoding="utf-8").write(head + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")
            tot += n0 - n1
    print(mode, tot)

if __name__ == "__main__": main(sys.argv[1])
