# -*- coding: utf-8 -*-
"""Sinh du lieu cho trang web "JLPT N2 - 32 de" tu build/final/*.json.

Chay: py -I -X utf8 d:\\N2\\_xu_ly_v2\\scripts\\render_web.py
Ghi: <SITE>\\data\\index.js, <SITE>\\data\\n2-YYYY-MM.js, <SITE>\\assets\\base.css
(index.html, assets/app.js, assets/app.css la file nguon viet tay, khong bi script ghi de.)
"""
import glob
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

SRC = Path(r"d:\N2\_xu_ly_v2\build\final")
SITE = Path(r"d:\N2\JLPT N2 - 32 đề web")
BASE_CSS = Path(r"d:\N2\_chung\base.css")
STAR_TSV = Path(r"d:\N2\_xu_ly_v2\build\gemini\star_mismatch.tsv")
EXPECT_TOTAL = 2347

BLANK, STAR = "\ue000", "\ue001"  # dau cho o trong / o ★ (JS doi thanh span)

# ---- Bang sua loi OCR (chi cac loi da kiem tra ngu canh) -------------------
# (sai, dung, ghi chu)
OCR_FIXES = [
    ("パンコン", "パソコン", "2021-12 c45: OCR"),
    ("人れ", "入れ", "2021-12: 入れる/取り入れて/入れ直した (OCR 入->人)"),
    ("ご部合", "ご都合", "2012-07 c48: OCR"),
    ("入っしまいまして", "入ってしまいまして", "2021-12 c46: thieu て"),
    ("いかがでしようか", "いかがでしょうか", "2012-07 c48 / 2021-12 c46: ょ nho"),
    ("ア二メ", "アニメ", "2024-07 c46: 二->ニ trong katakana"),
    ("1·2·3·4", "1・2・3・4", "2021-12 instr: dau cham giua"),
]
FIX_HITS = {}


NFC_CHANGED = [0]


def fix_text(s, where):
    # Du lieu nguon co chuoi tieng Viet dang to hop (NFD) -> doi sang NFC de hien thi dung
    n = unicodedata.normalize("NFC", s)
    if n != s:
        NFC_CHANGED[0] += 1
        s = n
    for bad, good, note in OCR_FIXES:
        if bad in s:
            n = s.count(bad)
            s = s.replace(bad, good)
            FIX_HITS.setdefault((bad, good, note), []).append((where, n))
    return s


def fix_deep(o, where):
    if isinstance(o, str):
        return fix_text(o, where)
    if isinstance(o, list):
        return [fix_deep(x, where) for x in o]
    if isinstance(o, dict):
        return {k: fix_deep(v, where) for k, v in o.items()}
    return o


# ---- Ten dang bai (chuan hoa theo so mondai; du lieu 32 nam dong nhat) -----
KINDS = [
    # n, key, section, ja, vi
    (1, "kanji-yomi", "moji", "漢字読み", "Cách đọc Kanji"),
    (2, "hyouki", "moji", "表記", "Viết Kanji / biểu ký"),
    (3, "gokeisei", "moji", "語形成", "Tạo từ ghép"),
    (4, "bunmyaku", "moji", "文脈規定", "Điền từ theo ngữ cảnh"),
    (5, "iikae", "moji", "言い換え類義", "Từ đồng nghĩa"),
    (6, "youhou", "moji", "用法", "Cách dùng từ"),
    (7, "bunpou-bun1", "bunpou", "文の文法1", "Ngữ pháp: chọn hình thức đúng"),
    (8, "bunpou-star", "bunpou", "文の文法2 (★)", "Ngữ pháp: sắp xếp câu (★)"),
    (9, "bunpou-bunshou", "bunpou", "文章の文法", "Ngữ pháp: điền vào đoạn văn"),
    (10, "dokkai-tanbun", "dokkai", "内容理解(短文)", "Đọc hiểu đoạn ngắn"),
    (11, "dokkai-chuubun", "dokkai", "内容理解(中文)", "Đọc hiểu đoạn trung"),
    (12, "dokkai-tougou", "dokkai", "統合理解", "Đọc hiểu tổng hợp (so sánh A, B)"),
    (13, "dokkai-choubun", "dokkai", "主張理解(長文)", "Đọc hiểu đoạn dài (nắm chủ trương)"),
    (14, "dokkai-jouhou", "dokkai", "情報検索", "Tìm kiếm thông tin"),
]
KIND_BY_N = {k[0]: k for k in KINDS}
SEC_VI = {"moji": "Chữ và từ vựng", "bunpou": "Ngữ pháp", "dokkai": "Đọc hiểu"}
SEC_JA = {"moji": "文字・語彙", "bunpou": "文法", "dokkai": "読解"}

TOK = re.compile(r"_*★_*|_{2,}|＿")


def norm_star_stem(stem):
    """Chuan hoa cau ★: moi o trong -> BLANK, o ★ -> STAR (vi tri tam, JS/Python dat lai)."""
    # 2019-07 c45/c46: OCR in thua dong "___ ___" truoc dong "＿ ＿ ★ ＿" -> bo dong thua
    stem = re.sub(r"(?:_{2,}[ ]*)+\n(?=＿)", "", stem)
    # noi dong bi ngat quanh o trong
    stem =re.sub(r"([_＿★])[ \t]*\n[ \t]*(?=[_＿★])", r"\1 ", stem)
    stem = re.sub(r"([_＿★])[ \t]*\n[ \t]*(?=[぀-ヿ一-龥])", r"\1 ", stem) if False else stem
    return stem


def build_star_stem(stem, true_slot):
    stem = norm_star_stem(stem)
    toks = list(TOK.finditer(stem))
    if len(toks) != 4:
        return stem, None, len(toks)
    printed = None
    out, pos = [], 0
    for i, m in enumerate(toks, 1):
        out.append(stem[pos:m.start()])
        if "★" in m.group(0):
            printed = i
        out.append(STAR if i == true_slot else BLANK)
        pos = m.end()
    out.append(stem[pos:])
    s = "".join(out)
    # dong dau/cuoi bi ngat ngay sau o trong: noi lai
    s = re.sub("([" + BLANK + STAR + "])[ \\t]*\\n[ \\t]*(?=[^\\n(（「A-Z])", r"\1", s)
    return s, printed, 4


def load_star_notes():
    notes = {}
    for line in STAR_TSV.read_text(encoding="utf-8").splitlines():
        p = line.split("\t")
        if len(p) >= 4:
            notes[(p[0], int(p[1]))] = (int(p[2]), int(p[3]))
    return notes


from noi_dong import noi_theo_quyet_dinh  # 02/12/2026: nối dòng ngắt giữa câu theo build/noi_dong


def paras(ja):
    lines = [l.strip() for l in (ja or "").split("\n")]
    while lines and lines[-1] in ("", "読解.", "読解"):
        lines.pop()
    out = [l for l in lines if l]
    if out and out[-1].endswith("読解."):
        out[-1] = out[-1][:-3]
    return out


def plain(s):
    s = re.sub(r"<[^>]*>", "", s or "")
    return re.sub(r"[\ue000\ue001_＿]+", "＿", s).replace("\n", " ")


def strip_vi_marks(s):
    return s


def write_js(path, var_assign, obj):
    txt = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    path.write_text("window.N2DATA = window.N2DATA || {};\n" + var_assign + txt + ";\n", encoding="utf-8")


def main():
    (SITE / "data").mkdir(parents=True, exist_ok=True)
    (SITE / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BASE_CSS, SITE / "assets" / "base.css")
    star_notes = load_star_notes()
    star_seen = set()

    exams_meta, search = [], []
    kind_counts = {k[0]: 0 for k in KINDS}
    total = 0
    problems = []

    files = sorted(glob.glob(str(SRC / "*.json")))
    for f in files:
        src = json.load(open(f, encoding="utf-8-sig"))
        eid = src["id"]
        src = fix_deep(src, eid)
        y, m = int(src["y"]), int(src["m"])
        label = "%d/%d" % (m, y)
        sections, passages_used = [], set()
        cnt = {"moji": 0, "bunpou": 0, "dokkai": 0}
        per_m = {}
        n_q = 0
        for s in src["sections"]:
            mos = []
            for mo in s["mondai"]:
                n = mo["n"]
                kd = KIND_BY_N[n]
                qs = []
                for q in mo["qs"]:
                    n_q += 1
                    cnt[s["key"]] += 1
                    kind_counts[n] += 1
                    per_m[n] = per_m.get(n, 0) + 1
                    dap = int(q["dap_an"])
                    opts = q["phuong_an"]
                    for o in opts:
                        if bool(o.get("dung")) != (int(o["so"]) == dap):
                            problems.append("%s c%s: co dung != dap_an" % (eid, q["no"]))
                    stem = q["cau_hoi"] or ""
                    d = {"id": "%s-%s" % (eid, q["no"]), "no": q["no"]}
                    tt = q.get("thu_tu")
                    if n == 8 and tt:
                        true_slot = tt.index(dap) + 1
                        stem2, printed, ntok = build_star_stem(stem, true_slot)
                        if printed is None and ntok == 4:
                            problems.append("%s c%s: khong thay ★ trong de" % (eid, q["no"]))
                        if ntok != 4:
                            problems.append("%s c%s: %d o trong (khong phai 4), giu nguyen" % (eid, q["no"], ntok))
                        else:
                            stem = stem2
                        key = (eid, q["no"])
                        if key in star_notes:
                            star_seen.add(key)
                            pr, tr = star_notes[key]
                            if (printed, true_slot) != (pr, tr):
                                problems.append("%s c%s: TSV %s vs tinh duoc %s" % (eid, q["no"], (pr, tr), (printed, true_slot)))
                            d["note"] = ("Đề gốc in dấu ★ ở ô thứ %d, nhưng đáp án chính thức ứng với ô thứ %d. "
                                         "Web hiển thị ★ ở ô thứ %d theo đáp án." % (pr, tr, tr))
                        d["tt"] = tt
                    d["s"] = stem
                    if q.get("vi"):
                        d["vi"] = q["vi"]
                    d["o"] = [{"t": o.get("text") or "", "m": o.get("nghia") or "", "r": o.get("ly_do") or ""} for o in opts]
                    d["a"] = dap
                    if q.get("passage") not in (None, ""):
                        d["p"] = str(q["passage"])
                        passages_used.add(str(q["passage"]))
                    for k_src, k_dst in (("cau_dung", "cd"), ("can_cu", "can"), ("ghi_nho", "gn"), ("exp_web", "ex"), ("nghi_van", "nv")):
                        if q.get(k_src):
                            d[k_dst] = q[k_src]
                    qs.append(d)
                    sk = {"moji": 1, "bunpou": 2, "dokkai": 3}[s["key"]]
                    ja_blob = plain(stem) + " | " + " / ".join(plain(o.get("text")) for o in opts)
                    vi_blob = (q.get("vi") or "") + " | " + " / ".join(o.get("nghia") or "" for o in opts)
                    search.append([eid, q["no"], n, sk, ja_blob, vi_blob])
                mos.append({"n": n, "kind": kd[4], "ja": kd[3], "instr": mo.get("instr") or "", "qs": qs})
            sections.append({"key": s["key"], "label": s["label"], "vi": SEC_VI[s["key"]], "mondai": mos})
        total += n_q
        # bai doc
        pas = {}
        for pid, p in src["passages"].items():
            if pid not in passages_used:
                continue
            if isinstance(p, str):
                p = {"ja": p}
            e = {"p": noi_theo_quyet_dinh(eid, paras(p.get("ja"))), "vi": [x for x in (p.get("full") or []) if x]}
            if p.get("v"):
                e["v"] = p["v"]
            pas[pid] = e
        missing = passages_used - set(pas)
        for pid in missing:
            problems.append("%s: passage %s thieu" % (eid, pid))
        obj = {"id": eid, "y": y, "m": m, "label": label, "sections": sections, "passages": pas}
        write_js(SITE / "data" / (eid + ".js"), 'window.N2DATA["%s"] = ' % eid, obj)
        src_count = sum(len(mo["qs"]) for s in src["sections"] for mo in s["mondai"])
        if src_count != n_q:
            problems.append("%s: dem lech" % eid)
        exams_meta.append({"id": eid, "y": y, "m": m, "label": label, "total": n_q,
                           "counts": cnt, "mondai": {str(k): v for k, v in sorted(per_m.items())}})
        print("%s: %d cau (%s)" % (eid, n_q, ", ".join("%s=%d" % kv for kv in cnt.items())))

    exams_meta.sort(key=lambda e: (e["y"], e["m"]), reverse=True)
    kinds = [{"n": k[0], "key": k[1], "sec": k[2], "ja": k[3], "vi": k[4], "count": kind_counts[k[0]]} for k in KINDS]
    idx = {"exams": exams_meta, "kinds": kinds, "total": total,
           "sec": {k: {"ja": SEC_JA[k], "vi": SEC_VI[k]} for k in SEC_VI}, "search": search}
    write_js(SITE / "data" / "index.js", "window.N2DATA.__index = ", idx)

    # (index.html/app.* khong ghi o day)
    print("\nTONG SO CAU RENDER: %d (ky vong %d) %s" % (total, EXPECT_TOTAL, "OK" if total == EXPECT_TOTAL else "LECH!"))
    print("So de: %d" % len(files))
    print("\nCac loi OCR da thay:")
    for (bad, good, note), hits in FIX_HITS.items():
        print("  %s -> %s  [%s]  %d cho: %s" % (bad, good, note, sum(h[1] for h in hits),
                                                ", ".join(sorted(set(h[0] for h in hits)))))
    print("\nChuoi doi NFD->NFC: %d" % NFC_CHANGED[0])
    print("\nCau ★ in sai o (TSV): %d/%d da xu ly" % (len(star_seen), len(star_notes)))
    if problems:
        print("\nCANH BAO (%d):" % len(problems))
        for p in problems:
            print("  " + p)
    if total != EXPECT_TOTAL:
        sys.exit(1)


if __name__ == "__main__":
    main()
