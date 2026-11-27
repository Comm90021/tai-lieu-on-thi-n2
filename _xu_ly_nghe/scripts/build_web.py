"""build_web.py [--mock] — dựng data\\nghe\\*.js trong trang gộp từ build\\items hoặc build\\mock."""
import glob, json, os, shutil, sys

ROOT = r"d:\N2"
SITE = os.path.join(ROOT, "JLPT N2 - 32 đề web")
DATA = os.path.join(SITE, "data", "nghe")
BUILD = os.path.join(ROOT, "_xu_ly_nghe", "build")
CHUNG = os.path.join(ROOT, "_chung")
MOCK = "--mock" in sys.argv
SRC = os.path.join(BUILD, "mock" if MOCK else "items")
GEM = os.path.join(BUILD, "gemini")
warn_n = 0


def warn(msg):
    global warn_n
    warn_n += 1
    print("CẢNH BÁO:", msg)


def merge_gemini(d):
    p = os.path.join(GEM, d["id"] + ".vi.json")
    if MOCK or not os.path.exists(p):
        return 0
    try:
        g = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        warn(f"{p}: không đọc được ({e})")
        return 0
    n = 0
    for m in d["mondai"]:
        for it in m["items"]:
            x = g.get(it["id"])
            if not x:
                continue
            n += 1
            for i, v in enumerate(x.get("script_vi") or []):
                if i < len(it["script"]):
                    it["script"][i]["vi"] = v
            for i, v in enumerate(x.get("options_vi") or []):
                if i < len(it["options"]):
                    it["options"][i]["vi"] = v
            for k in ("explain_vi", "traps_vi"):
                if x.get(k):
                    it[k] = x[k]
            if x.get("vocab"):
                it["vocab"] = x["vocab"]
    items = [it for m in d["mondai"] for it in m["items"]]
    if items and all(it.get("explain_vi") for it in items):
        d["status"]["vi"] = True
    return n


def check(d, fn):
    for k in ("id", "ky", "label", "status", "mondai"):
        if k not in d:
            warn(f"{fn}: thiếu trường bắt buộc '{k}'")
    st = d.setdefault("status", {})
    for k in ("audio", "script", "answers", "vi"):
        st.setdefault(k, False)
    seen = set()
    for m in d.get("mondai", []):
        for k in ("n", "kind", "items"):
            if k not in m:
                warn(f"{fn}: mondai thiếu '{k}'")
        m.setdefault("kind_vi", ""); m.setdefault("intro_audio", ""); m.setdefault("instr_ja", "")
        if m.get("intro_audio") and not os.path.exists(os.path.join(SITE, m["intro_audio"])):
            warn(f"{fn} m{m.get('n')}: thiếu file intro_audio {m['intro_audio']}")
        for it in m.get("items", []):
            iid = it.get("id", "?")
            for k in ("id", "no", "audio", "answer"):
                if k not in it or it[k] in (None,) :
                    warn(f"{fn} {iid}: thiếu trường bắt buộc '{k}'")
            if iid in seen:
                warn(f"{fn}: id trùng {iid}")
            seen.add(iid)
            it.setdefault("question_ja", ""); it.setdefault("options", []); it.setdefault("script", [])
            it.setdefault("explain_vi", ""); it.setdefault("traps_vi", ""); it.setdefault("vocab", [])
            it.setdefault("dur", 0); it.setdefault("answer_gap", 0)
            it["no"] = str(it.get("no", ""))
            a = it.get("answer")
            if a is not None and it["options"] and a not in [o.get("so") for o in it["options"]]:
                warn(f"{fn} {iid}: answer={a} không khớp options")
            if not it["options"]:
                warn(f"{fn} {iid}: options rỗng")
            if not it["script"]:
                warn(f"{fn} {iid}: script rỗng (tùy chọn)")
            if it.get("audio") and not os.path.exists(os.path.join(SITE, it["audio"])):
                warn(f"{fn} {iid}: thiếu file audio {it['audio']}")
            elif not it.get("audio") and st.get("audio"):
                warn(f"{fn} {iid}: audio rỗng")


def main():
    # chỉ n2-YYYY-MM.json; bỏ các bản sao lưu kiểu n2-2025-12.before_asr.json
    files = sorted(p for p in glob.glob(os.path.join(SRC, "*.json"))
                   if os.path.basename(p).count(".") == 1)
    if not files:
        print("Không có JSON trong", SRC)
        return 1
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
    for old in glob.glob(os.path.join(DATA, "*.js")):
        os.remove(old)
    exams, kinds = [], {}
    for f in files:
        fn = os.path.basename(f)
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            warn(f"{fn}: JSON hỏng ({e})")
            continue
        if not isinstance(d, dict) or "id" not in d:
            warn(f"{fn}: không có id, bỏ qua")
            continue
        g = merge_gemini(d)
        check(d, fn)
        counts = {}
        for m in d["mondai"]:
            counts["m%s" % m["n"]] = len(m["items"])
            kinds.setdefault(m["n"], {"n": m["n"], "kind": m["kind"], "kind_vi": m.get("kind_vi", "")})
        with open(os.path.join(DATA, d["id"] + ".js"), "w", encoding="utf-8") as fh:
            fh.write('window.N2NGHE = window.N2NGHE || {};\nwindow.N2NGHE[%s] = %s;\n' %
                     (json.dumps(d["id"]), json.dumps(d, ensure_ascii=False, separators=(",", ":"))))
        exams.append({"id": d["id"], "ky": d["ky"], "label": d["label"], "counts": counts, "status": d["status"],
                      "du_doan": bool(d.get("du_doan")), "ghi_chu": d.get("ghi_chu", "")})
        print("ok", d["id"], "items:", sum(counts.values()), "gemini:", g)
    exams.sort(key=lambda e: e["ky"], reverse=True)
    idx = {"exams": exams, "kinds": [kinds[k] for k in sorted(kinds)]}
    with open(os.path.join(DATA, "index.js"), "w", encoding="utf-8") as fh:
        fh.write('window.N2NGHE = window.N2NGHE || {};\nwindow.N2NGHE.__index = %s;\n' % json.dumps(idx, ensure_ascii=False))
    for n in ("base.css", "player.js", "player.css"):
        shutil.copyfile(os.path.join(CHUNG, n), os.path.join(SITE, "assets", n))
    print("Xong: %d kỳ, %d cảnh báo%s" % (len(exams), warn_n, " (mock)" if MOCK else ""))
    return 0


sys.exit(main())
