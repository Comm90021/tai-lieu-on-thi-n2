# -*- coding: utf-8 -*-
"""Build d:/N2/Tu vung N2/data/tuvung.js from 4 markdown word tables,
merge duplicates across books, and mark which words appear in the
32 real N2 exams (moji/gobi questions n=1..6)."""
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from datetime import date
from pathlib import Path

TV_DIR = Path("d:/N2/tu vung")
DATA_DIR = Path("d:/N2/JLPT N2 - 32 đề web/data")
OUT = Path("d:/N2/Tu vung N2/data/tuvung.js")

BOOKS = [
    ("M2", "Mimikara_N2.md", "Mimikara N2", "N2"),
    ("T25", "2500TANGO_N2.md", "Tango 2500 N2", "N2"),
    ("T30", "TANGO_3000.md", "Tango 3000 N1", "N1"),
    ("M1", "1170_MIMIKARA_N1.md", "Mimikara N1", "N1"),
]

COLMAP = {
    "kanji": "kanji", "từ vựng": "kanji",
    "hiragana": "doc", "cách đọc": "doc",
    "âm hán việt": "hv", "âm hán": "hv",
    "nghĩa": "m",
    "từ đồng nghĩa": "syn",
    "từ trái nghĩa": "ant",
    "từ liên quan": "rel",
    "cách sử dụng": "use",
}
REQUIRED = ["kanji", "doc", "hv", "m", "syn", "ant", "rel", "use"]
COLS = ["w", "r", "hv", "m", "syn", "ant", "rel", "use", "mx", "src", "de"]

SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}")
SPLIT_RE = re.compile(r"[,、，;；]")
MX_DROP = set(",.;:()（）、。")
TAG_RE = re.compile(r"<[^>]+>")
UL_RE = re.compile(r"<u>(.*?)</u>", re.S)
PAIR_RE = re.compile(r"([一-龯々〆ヶぁ-ゖァ-ヺー〜～]+)[（(]([ぁ-ゖァ-ヺー]+)[）)]")
HEAD_STOP = "（(:：＝;"

WARN = []


def warn(msg):
    WARN.append(msg)


def fail(msg):
    print("LOI: " + msg)
    sys.exit(1)


def nosp(s):
    return re.sub(r"\s+", "", s or "")


def clean(s):
    s = unicodedata.normalize("NFC", s)
    s = s.replace("**", "")
    s = re.sub(r"\s+", " ", s).strip()
    if s in ("-", "—", "–", "−"):
        return ""
    return s


def split_row(ln):
    t = ln.strip()
    if t.startswith("|"):
        t = t[1:]
    if t.endswith("|"):
        t = t[:-1]
    return [clean(c) for c in t.split("|")]


def split_items(s):
    return [x.strip() for x in SPLIT_RE.split(s or "") if x.strip()]


def norm_m(s):
    return "".join(ch for ch in s.lower() if not ch.isspace() and ch not in MX_DROP)


def parse_book(bk, fname, rowsout):
    path = TV_DIR / fname
    if not path.exists():
        fail(f"khong tim thay {path}")
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    hdr = None
    for i, ln in enumerate(lines):
        if re.match(r"^\s*\|\s*STT\s*\|", ln, re.I):
            hdr = i
            break
    if hdr is None:
        fail(f"{fname}: khong co dong tieu de '| STT'")
    header = split_row(lines[hdr])
    names = [h.lower() for h in header]
    if "stt" not in names:
        fail(f"{fname}: thieu cot STT")
    stt_idx = names.index("stt")
    colidx = {}
    for j, nm in enumerate(names):
        k = COLMAP.get(nm)
        if k and k not in colidx:
            colidx[k] = j
    missing = [k for k in REQUIRED if k not in colidx]
    if missing:
        fail(f"{fname}: thieu cot {missing}; tieu de = {header}")
    ncol = len(header)

    j = hdr + 1
    if j < len(lines) and SEP_RE.match(lines[j]):
        j += 1
    raw = 0
    kept = []
    for lineno, ln in enumerate(lines[j:], start=j + 1):
        if not ln.strip().startswith("|"):
            if raw > 0:
                break
            continue
        raw += 1
        cells = split_row(ln)
        if len(cells) != ncol:
            warn(f"{bk} dong {lineno}: {len(cells)} o thay vi {ncol} -> bo")
            continue
        d = {k: cells[v] for k, v in colidx.items()}
        w = d["kanji"] or d["doc"]
        r = d["doc"] or w
        if not w and not r:
            warn(f"{bk} dong {lineno}: kanji va doc deu rong -> bo")
            continue
        sraw = re.sub(r"\.$", "", cells[stt_idx]).strip()
        try:
            stt = int(sraw)
        except ValueError:
            stt = raw
            warn(f"{bk} dong {lineno}: STT '{cells[stt_idx]}' khong doc duoc -> dung so thu tu dong {raw}")
        kept.append({"stt": stt, "w": w, "r": r, "hv": d["hv"], "m": d["m"],
                     "syn": d["syn"], "ant": d["ant"], "rel": d["rel"], "use": d["use"]})
    rowsout[bk] = (raw, kept)

    cnt = Counter(x["stt"] for x in kept)
    for s_, c in sorted(cnt.items()):
        if c > 1:
            warn(f"{bk}: STT {s_} trung {c} lan")
    for p, q in zip(kept, kept[1:]):
        if q["stt"] != p["stt"] + 1:
            warn(f"{bk}: STT nhay coc {p['stt']} -> {q['stt']}")


def find_line(path, prefix):
    if not path.exists():
        fail(f"khong tim thay {path}")
    for ln in path.read_text(encoding="utf-8-sig").splitlines():
        if ln.startswith(prefix):
            return ln
    fail(f"{path}: khong co dong bat dau bang '{prefix}'")


def strip_tags(s):
    return TAG_RE.sub("", s or "")


def U(text):
    out = []
    for m in UL_RE.findall(text or ""):
        x = nosp(strip_tags(m))
        if x:
            out.append(x)
    return out


def head(gn):
    gn = gn or ""
    cut = len(gn)
    for ch in HEAD_STOP:
        i = gn.find(ch)
        if 0 <= i < cut:
            cut = i
    return gn[:cut]


PAIR_OK_RE = re.compile(r"([一-龯々〆ヶぁ-ゖァ-ヺー〜～]+)[（(]([ぁ-ゖァ-ヺー]+)[）)]([ぁ-ゖ]*)")
VOCAB = set()
STOP0 = set("がをにはのでともへやだ")
STOPMID = set("がをにはのでともへやなだ")
OKU_LOG = []


def ends_kanji(x):
    return bool(x) and bool(re.match(r"[一-龯々ヶ]", x[-1]))


def join_okuri(word, reading, F):
    """Attach okurigana F after the bracket to word/reading. Logs (w0, w1, r0, r1, step)."""
    if not F:
        return word, reading
    for k in range(min(len(F), 5), 0, -1):
        if word + F[:k] in VOCAB:
            OKU_LOG.append((word, word + F[:k], reading, reading + F[:k], 2))
            return word + F[:k], reading + F[:k]
    if ends_kanji(word) and (len(word) == 1 or re.search(r"[ぁ-ゖ]", word)):
        if F[0] in STOP0:
            return word, reading
        if F.startswith("な") and not (F.startswith("ない") or F.startswith("なる")):
            return word, reading
        cut = len(F)
        for i in range(1, len(F)):
            if F[i] in STOPMID:
                cut = i
                break
        G = F[:cut]
        OKU_LOG.append((word, word + G, reading, reading + G, 3))
        return word + G, reading + G
    return word, reading


def pairs_full(gn):
    """(word, reading) pairs from gn, with okurigana after the bracket attached when it applies."""
    out = []
    for m in PAIR_OK_RE.finditer(gn or ""):
        w0, r0, F = m.group(1), m.group(2), m.group(3)
        w, r = join_okuri(w0, r0, F)
        out.append((w, r))
    return out


def sets_for(n, q):
    s = q.get("s") or ""
    gn = q.get("gn") or ""
    ot = [nosp(x.get("t") or "") for x in (q.get("o") or [])]
    a = q.get("a")
    ps = [nosp(w) for w, _r in pairs_full(gn)]
    first = ps[0] if ps else nosp(head(gn))
    rest = ps[1:]
    if n == 1:
        A = U(s) + [first]
        O = rest
    elif n in (2, 4):
        ai = int(a) - 1 if a is not None else -1
        ans = ot[ai] if 0 <= ai < len(ot) else ""
        A = [ans, first]
        O = [ot[i] for i in range(len(ot)) if i != ai] + rest
    elif n == 3:
        A = [first]
        O = rest
    elif n == 5:
        A = U(s) + [first]
        O = ot + rest
    else:  # n == 6
        A = [nosp(strip_tags(s)), first]
        O = rest
    return [x for x in A if x], [x for x in O if len(x) > 1]


KANA_RE = re.compile(r"^[ぁ-ゖァ-ヺー]+$")
DE_BAD = set("［[＋+")


def de_clean_t(t):
    m = re.search(r"[=＝/／]", t)
    if m:
        t = t[:m.start()]
    t = re.sub(r"[〜～]", "", t)
    return t.strip()


def de_meaning(gn):
    pos = [i for i in (gn.find(":"), gn.find("：")) if i >= 0]
    if not pos:
        return ""
    rest = gn[min(pos) + 1:]
    m = re.search(r"[;；]", rest)
    if m:
        rest = rest[:m.start()]
    rest = rest.strip()
    if rest.endswith("."):
        rest = rest[:-1].strip()
    return rest


PARTICLES = {"に", "を", "が", "は", "で", "と", "も", "の", "へ"}
HIRA_HEAD_RE = re.compile(r"^[ぁ-ゖ]+")
FIX1 = []


def clean_m(s):
    out = []
    depth = 0
    for ch in s or "":
        if ch in "（(":
            depth += 1
            out.append(ch)
        elif ch in "）)":
            if depth > 0:
                depth -= 1
                out.append(ch)
        else:
            out.append(ch)
    s = "".join(out).strip()
    s = re.sub(r"\.{2,}$", "…", s)
    return re.sub(r"\s+", " ", s).strip()


def de_target(n, q):
    """Return (T, R, M, gn) for the target word of a 文字・語彙 question, or None."""
    gn = q.get("gn") or ""
    pr = pairs_full(gn)
    R = None
    if pr:
        T, R = pr[0]
    elif n in (2, 4):
        ot = q.get("o") or []
        a = q.get("a")
        ai = int(a) - 1 if a is not None else -1
        T = (ot[ai].get("t") or "") if 0 <= ai < len(ot) else ""
    else:
        T = head(gn)
    T = de_clean_t(T)
    if R is None:
        R = T
    else:
        T0, R0 = T, R
        mh = HIRA_HEAD_RE.match(T)
        if mh and not KANA_RE.match(T) and not R.startswith(mh.group(0)):
            H = mh.group(0)
            if H in PARTICLES or H == "かどうか":
                T = T[len(H):]
            else:
                R = H + R
        if (T, R) != (T0, R0):
            FIX1.append((T0, R0, T, R))
    if not T or re.search(r"[A-Za-z]", T) or any(c in DE_BAD for c in T):
        return None
    return T, R, de_meaning(gn), gn


def main():
    rowsout = {}
    for bk, fname, _name, _lv in BOOKS:
        parse_book(bk, fname, rowsout)

    print("== So dong doc duoc theo sach (dung / tong dong trong bang)")
    for bk, fname, _name, _lv in BOOKS:
        raw, kept = rowsout[bk]
        print(f"  {bk} | {fname} | {len(kept)} / {raw}")

    VOCAB.update(nosp(row["w"]) for bk, _f, _n, _l in BOOKS for row in rowsout[bk][1])

    # ---- merge duplicates ----
    groups = {}
    glist = []
    for bk, _fname, _name, _lv in BOOKS:
        for row in rowsout[bk][1]:
            key = nosp(row["w"]) + "|" + nosp(row["r"])
            g = groups.get(key)
            if g is None:
                g = {"w": row["w"], "r": row["r"], "hv": "", "m": "", "mx": [], "mxn": set(),
                     "syn": [], "ant": [], "rel": [], "use": "", "src": [], "books": set(),
                     "de": set()}
                groups[key] = g
                glist.append(g)
            g["src"].append([bk, row["stt"]])
            g["books"].add(bk)
            if not g["hv"]:
                g["hv"] = row["hv"]
            if not g["use"]:
                g["use"] = row["use"]
            if row["m"]:
                nm = norm_m(row["m"])
                if not g["m"]:
                    g["m"] = row["m"]
                    g["mxn"].add(nm)
                elif nm and nm not in g["mxn"]:
                    g["mxn"].add(nm)
                    g["mx"].append(row["m"])
            g["syn"].extend(split_items(row["syn"]))
            g["ant"].extend(split_items(row["ant"]))
            g["rel"].extend(split_items(row["rel"]))

    # ---- exams ----
    idx_line = find_line(DATA_DIR / "index.js", "window.N2DATA.__index = ")
    idx = json.loads(idx_line.split(" = ", 1)[1].strip().rstrip(";"))
    exams = idx["exams"]
    exam_map = OrderedDict()
    rank = {}
    for e in exams:
        exam_map[e["id"]] = e["label"]
        rank[e["id"]] = e["y"] * 100 + e["m"]

    word_index = {}
    for gi, g in enumerate(glist):
        word_index.setdefault(nosp(g["w"]), []).append(gi)

    total_q = 0
    hit_q = 0
    dq = []
    for e in exams:
        eid = e["id"]
        line = find_line(DATA_DIR / f"{eid}.js", f'window.N2DATA["{eid}"] = ')
        exam = json.loads(line.split(" = ", 1)[1].strip().rstrip(";"))
        moji = [s for s in exam.get("sections", []) if s.get("key") == "moji"]
        if not moji:
            warn(f"{eid}: khong co phan moji")
            continue
        for md in moji[0].get("mondai", []):
            n = int(md.get("n", 0))
            if not (1 <= n <= 6):
                continue
            for q in md.get("qs", []):
                total_q += 1
                A, O = sets_for(n, q)
                ma = set()
                mo = set()
                for x in A:
                    ma.update(word_index.get(x, ()))
                for x in O:
                    mo.update(word_index.get(x, ()))
                mo -= ma
                if ma:
                    hit_q += 1
                no = int(q.get("no"))
                tg = de_target(n, q)
                if tg:
                    dq.append((rank.get(eid, 0), no, eid, n, tg))
                for gi in ma:
                    glist[gi]["de"].add((eid, no, n, "a"))
                for gi in mo:
                    glist[gi]["de"].add((eid, no, n, "o"))

    # ---- DE: tu da hoi trong 32 de ----
    dq.sort(key=lambda t: (-t[0], t[1]))
    agg = OrderedDict()
    for rk, no, eid, n, (T, R, M, gn) in dq:
        a = agg.get(T)
        if a is None:
            a = {"T": T, "R": R, "gn": gn, "M": "", "Ms": [], "exams": set(),
                 "newest": rk, "qs": [], "gns": [], "idx": len(agg)}
            agg[T] = a
        a["exams"].add(eid)
        a["newest"] = max(a["newest"], rk)
        a["qs"].append((eid, no, n))
        a["gns"].append(gn)
        if M:
            a["Ms"].append(M)
            if not a["M"]:
                a["M"] = M
    n_rfix = 0
    n_mfb = 0
    for a in agg.values():
        T = a["T"]
        if (not a["R"] or a["R"] == T) and re.search(r"[一-龯々〆ヶ]", T):
            for gtxt in a["gns"]:
                mm = re.search(re.escape(T) + r"[（(]([ぁ-ゖァ-ヺー]+)[）)]", gtxt)
                if mm:
                    a["R"] = mm.group(1)
                    n_rfix += 1
                    break
        if not a["M"]:
            a["M"] = (a["gn"] or "")[:120]
            n_mfb += 1
    de_list = sorted(agg.values(), key=lambda a: (-len(a["exams"]), -a["newest"], a["idx"]))
    r_index = {}
    for gi, g in enumerate(glist):
        r_index.setdefault(nosp(g["r"]), []).append(gi)
    n_att = 0
    n_new = 0
    n_conf = 0
    for stt, a in enumerate(de_list, start=1):
        T = a["T"]
        Tk = nosp(T)
        hits = set(word_index.get(Tk, []))
        if KANA_RE.match(Tk):
            hits.update(r_index.get(Tk, []))
        a["cnt"] = len(a["exams"])
        a["stt"] = stt
        a["att"] = bool(hits)
        if hits:
            n_att += 1
            for gi in hits:
                g = glist[gi]
                if not g["m"]:
                    g["m"] = a["M"]
                if not any(s[0] == "DE" for s in g["src"]):
                    g["src"].append(["DE", stt])
                for eid, no, n in a["qs"]:
                    if (eid, no, n, "o") in g["de"]:
                        n_conf += 1
                    g["de"].add((eid, no, n, "a"))
        else:
            n_new += 1
            seen = {norm_m(a["M"])} if a["M"] else set()
            mx = []
            for mm in a["Ms"]:
                nm = norm_m(mm)
                if nm and nm not in seen:
                    seen.add(nm)
                    mx.append(mm)
            g = {"w": T, "r": a["R"], "hv": "", "m": a["M"], "mx": mx, "mxn": set(),
                 "syn": [], "ant": [], "rel": [], "use": a["gn"],
                 "src": [["DE", stt]], "books": set(),
                 "de": set((eid, no, n, "a") for eid, no, n in a["qs"]),
                 "new": True, "cnt": a["cnt"], "T": T}
            glist.append(g)
    n_de_rows = sum(1 for g in glist if any(s[0] == "DE" for s in g["src"]))
    m_changed = 0
    for g in glist:
        old_m, old_mx = g["m"], g["mx"]
        g["m"] = clean_m(g["m"])
        g["mx"] = [x for x in OrderedDict.fromkeys(clean_m(x) for x in g["mx"]) if x and x != g["m"]]
        if g["m"] != old_m or g["mx"] != old_mx:
            m_changed += 1
    n_m_empty = sum(1 for g in glist if not g["m"])

    # ---- rows ----
    rows = []
    for g in glist:
        de = sorted(g["de"], key=lambda t: (-rank.get(t[0], 0), t[1], t[2], t[3]))
        g["de_sorted"] = de
        rows.append([
            g["w"], g["r"], g["hv"], g["m"],
            ", ".join(OrderedDict.fromkeys(g["syn"])),
            ", ".join(OrderedDict.fromkeys(g["ant"])),
            ", ".join(OrderedDict.fromkeys(g["rel"])),
            g["use"],
            list(g["mx"]),
            [list(x) for x in g["src"]],
            [list(x) for x in de],
        ])

    v = hashlib.sha1(json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:8]
    books_meta = [{"key": bk, "name": name, "lv": lv, "n": len(rowsout[bk][1])}
                  for bk, _f, name, lv in BOOKS]
    books_meta.append({"key": "DE", "name": "Từ đã hỏi trong 32 đề", "lv": "N2", "n": n_de_rows})
    head_obj = OrderedDict([("v", v), ("built", date.today().isoformat()), ("books", books_meta),
                            ("exams", exam_map), ("cols", COLS)])
    hdr = json.dumps(head_obj, ensure_ascii=False, separators=(",", ":"))
    body_rows = ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows)
    text = "window.N2TV = " + hdr[:-1] + ',"words":[\n' + body_rows + "\n]};\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

    # ---- verify ----
    back = OUT.read_text(encoding="utf-8")
    pre = "window.N2TV = "
    assert back.startswith(pre), "sai tien to"
    body = back[len(pre):].rstrip()
    assert body.endswith(";"), "thieu ; cuoi"
    obj = json.loads(body[:-1])
    v2 = hashlib.sha1(json.dumps(obj["words"], ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:8]
    print("== Kiem tra file ghi ra")
    print(f"  json.loads OK; so muc doc lai = {len(obj['words'])}, so muc ghi = {len(rows)}, khop = {len(obj['words']) == len(rows)}")
    print(f"  v trong file = {obj['v']}, v tinh lai = {v2}, khop = {obj['v'] == v2}")

    # ---- stats ----
    n_total = len(glist)
    n_multi = sum(1 for g in glist if len(g["books"]) >= 2)
    n_n2only = sum(1 for g in glist if g["books"] and g["books"] <= {"M2", "T25"})
    n_a = sum(1 for g in glist if any(t[3] == "a" for t in g["de"]))
    n_o = sum(1 for g in glist if g["de"] and all(t[3] == "o" for t in g["de"]))
    print("== Thong ke")
    print(f"  Tong so muc sau gop: {n_total}")
    print(f"  Muc nam trong >= 2 sach: {n_multi}")
    print(f"  Muc chi co trong sach N2 (M2/T25): {n_n2only}")
    print(f"  Muc co it nhat 1 vai a: {n_a}")
    print(f"  Muc chi co vai o: {n_o}")
    print(f"  So cau 文字・語彙 n=1..6 da duyet: {total_q}")
    print(f"  So cau co it nhat 1 muc khop vai a: {hit_q}")

    print("== Canh bao")
    print(f"  Tong: {len(WARN)}")
    for x in WARN:
        print("  " + x)

    print("== 5 muc gop mau (src, m, mx)")
    merged_mx = [g for g in glist if len(g["src"]) >= 2 and g["mx"]]
    merged_other = [g for g in glist if len(g["src"]) >= 2 and not g["mx"]]
    for g in (merged_mx + merged_other)[:5]:
        print(json.dumps({"w": g["w"], "r": g["r"], "src": g["src"], "m": g["m"], "mx": g["mx"]},
                         ensure_ascii=False))

    print("== 8 muc mau co de vai a")
    with_a = [g for g in glist if any(t[3] == "a" for t in g["de_sorted"])][:8]
    for g in with_a:
        print(json.dumps({"w": g["w"], "r": g["r"], "de": g["de_sorted"]}, ensure_ascii=False))

    print("== DE: tu da hoi trong 32 de")
    print(f"  So cau co dich T (n=1..6): {len(dq)}")
    print(f"  So dich T khac nhau: {len(de_list)}")
    print(f"  So T gan vao muc san: {n_att}; so muc moi tao: {n_new}")
    print(f"  So muc co DE trong src: {n_de_rows}")
    print(f"  Sua kana dau T (fix 1): {len(set(FIX1))} truong hop")
    for t0, r0, t1, r1 in OrderedDict.fromkeys(FIX1):
        print(f"    {t0} | {r0} -> {t1} | {r1}")
    print(f"  Sua R theo gn (fix 3): {n_rfix} T; nghia lay tu gn (fix 2): {n_mfb} T")
    print(f"  Muc co m thay doi do lam sach (fix 3, moi sach): {m_changed}")
    print(f"  So muc co m rong sau sua: {n_m_empty}")
    print(f"  Dung 'o' bi giu lai khi them 'a' (xung dot): {n_conf}")
    print("  15 muc moi mau (w, r, m, cnt):")
    for g in [g for g in glist if g.get("new")][:15]:
        print("  " + json.dumps({"w": g["w"], "r": g["r"], "m": g["m"], "cnt": g["cnt"]}, ensure_ascii=False))
    print("  10 T co cnt cao nhat (T, cnt, newest, att):")
    for a in de_list[:10]:
        print("  " + json.dumps({"T": a["T"], "cnt": a["cnt"], "newest": a["newest"],
                                 "att": a["att"]}, ensure_ascii=False))

    print("== Muc w dai 1 ky tu, src chi co DE (w | r | m)")
    one = [g for g in glist if len(nosp(g["w"])) == 1 and all(s[0] == "DE" for s in g["src"])]
    print(f"  so luong: {len(one)}")
    for g in one:
        print(f"  {g['w']} | {g['r']} | {g['m']}")
    print("== Muc 人")
    for g in glist:
        if nosp(g["w"]) == "人":
            print("  " + json.dumps({"w": g["w"], "r": g["r"], "src": g["src"],
                                     "de": sorted(g["de"])}, ensure_ascii=False))
    okl = list(OrderedDict.fromkeys(OKU_LOG))
    print("== Cac truong hop da noi okurigana (truoc -> sau, buoc)")
    print(f"  tong so truong hop: {len(okl)}")
    for w0, w1, r0, r1, st in okl:
        print(f"  {w0} | {r0} -> {w1} | {r1}  [buoc {st}]")
    print("== Vai cua 話題 va 話")
    for tw in ["話題", "話"]:
        found = [g for g in glist if nosp(g["w"]) == tw]
        if not found:
            print(f"  {tw}: khong co muc")
        for g in found:
            print("  " + json.dumps({"w": g["w"], "r": g["r"], "src": g["src"],
                                     "de": sorted(g["de"])}, ensure_ascii=False))

    print(f"== Kich thuoc file: {OUT.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
