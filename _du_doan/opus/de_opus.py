# Opus tự chọn 1 đề đọc + 1 đề nghe dự đoán 12/2026, bốc từ câu thật theo các quy luật đã chứng minh.
# py -I -X utf8 de_opus.py [--ghi]   (--ghi: ghi vào 2 web, cất 4 đề cũ sang _du_doan\ket_qua\de_codex_cu\)
import json, glob, os, re, sys, html as H, unicodedata, itertools, shutil, copy
from collections import Counter, defaultdict

R = r"d:\N2\JLPT N2 - 32 đề web\data"; L = r"d:\N2\JLPT N2 - 32 đề web\data\nghe"; N = r"d:\N2\_du_doan\nhan"
ID, LABEL = "du-doan-chot", "Đề dự đoán (Opus)"

def load(p):
    t = open(p, encoding="utf-8").read()
    return json.loads(t[t.index("= {", re.search(r"N2(?:DATA|NGHE)\[", t).start()) + 2:].rstrip().rstrip(";"))

def chuan(x):
    x = H.unescape(re.sub(r"<[^>]+>", "", x or "")).replace("～", "")
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", x)).translate(str.maketrans("", "", "〜・"))

doc = [load(p) for p in sorted(glob.glob(os.path.join(R, "n2-*.js")))]
nghe = [load(p) for p in sorted(glob.glob(os.path.join(L, "n2-*.js")))]
LAB = [d["label"] for d in doc]; T = 32
tv = json.load(open(f"{N}\\tu_vung.json", encoding="utf-8"))
npf = json.load(open(f"{N}\\ngu_phap.json", encoding="utf-8"))
m4t = json.load(open(f"{N}\\nghe_m4.json", encoding="utf-8"))
ncd = json.load(open(f"{N}\\nghe_chu_de.json", encoding="utf-8"))
bd = json.load(open(f"{N}\\bai_doc.json", encoding="utf-8"))
lt = json.load(open(f"{N}\\loai_tru.json", encoding="utf-8"))
BAD_DOC = set(lt["doc"]); BAD_NGHE = set(lt["nghe"]) | {"n2-2020-12-m2-5", "n2-2013-07-m2-4", "n2-2021-07-m2-6",
                                                        "n2-2011-12-m2-4", "n2-2011-12-m2-6", "n2-2010-12-m3-5"}
GAN = {29, 30, 31}  # 3 kỳ gần nhất: 7/2025, 12/2025, 7/2026

# ---------- câu đọc ----------
Q = []  # (t, m, q, passage_obj)
for t, d in enumerate(doc):
    for s in d["sections"]:
        for m in s["mondai"]:
            for q in m["qs"]:
                Q.append(dict(t=t, m=m["n"], q=q, d=d))
# thống kê khóa từ vựng / ngữ pháp
vcnt, vts, gcnt, gts = Counter(), defaultdict(set), Counter(), defaultdict(set)
for x in Q:
    i = x["q"]["id"]
    if x["m"] <= 6 and i in tv:
        k = chuan(tv[i]["lemma"]); x["key"] = k; x["show"] = tv[i]["lemma"]; x["loai"] = tv[i]["tu_loai"]
        if x["t"] not in vts[k]: vcnt[k] += 1
        vts[k].add(x["t"])
    elif 7 <= x["m"] <= 9 and i in npf:
        k = chuan(npf[i]["diem_np"]); x["key"] = k; x["show"] = npf[i]["diem_np"]; x["loai"] = npf[i]["loai"]
        if x["t"] not in gts[k]: gcnt[k] += 1
        gts[k].add(x["t"])

def ky_str(ts):
    return ", ".join(LAB[t] for t in sorted(ts))

def best_per_key(m, ok):
    # mỗi khóa lấy câu mới nhất của mondai m
    by = {}
    for x in Q:
        if x["m"] == m and x.get("key") and x["q"]["id"] not in BAD_DOC and ok(x):
            if x["key"] not in by or x["t"] > by[x["key"]]["t"]:
                by[x["key"]] = x
    return list(by.values())

def order_no_adjacent(items, fixed=None):
    # sắp thứ tự để không có 2 câu liền nhau trùng đáp án (giữ vị trí cố định nếu có)
    n = len(items); fixed = fixed or {}
    free = [x for x in items if id(x) not in {id(v) for v in fixed.values()}]
    best = None
    for perm in itertools.islice(itertools.permutations(free), 200000):
        seq, it = [], iter(perm)
        for p in range(n):
            seq.append(fixed[p] if p in fixed else next(it))
        bad = sum(a["q"]["a"] == b["q"]["a"] for a, b in zip(seq, seq[1:]))
        if best is None or bad < best[0]:
            best = (bad, seq)
            if bad == 0:
                break
    return best[1]

used_keys = set()
def pick_vocab(m, quota):
    cands = best_per_key(m, lambda x: not (vts[x["key"]] & GAN) and x["key"] not in used_keys)
    cands.sort(key=lambda x: (-vcnt[x["key"]], -max(vts[x["key"]]), x["key"]))
    sel = []
    for loai, n in quota.items():
        pool = [x for x in cands if x["loai"] in loai.split("|") and x not in sel]
        sel += pool[:n]
    # cân bằng đáp án: đủ 4 ô (5 câu trở lên) — thay câu điểm thấp nhất cùng loại bằng câu có ô còn thiếu
    for _ in range(6):
        have = Counter(x["q"]["a"] for x in sel)
        miss = [a for a in (1, 2, 3, 4) if a not in have]
        if not miss or len(sel) < 4:
            break
        a = miss[0]
        dup = [x for x in sel if have[x["q"]["a"]] > 1]
        out = min(dup, key=lambda x: (vcnt[x["key"]], max(vts[x["key"]])))
        alt = [x for x in cands if x not in sel and x["loai"] == out["loai"] and x["q"]["a"] == a]
        if not alt:
            alt = [x for x in cands if x not in sel and x["q"]["a"] == a]
        if not alt:
            break
        sel[sel.index(out)] = alt[0]
    for x in sel:
        used_keys.add(x["key"])
        x["ly_do"] = (f"{x['show']} · đã hỏi {vcnt[x['key']]} lần ({ky_str(vts[x['key']])}) · không ra ở 3 kỳ gần nhất "
                      f"(luật nghỉ 3 kỳ) · khuôn {m and x['loai']}")
    return order_no_adjacent(sel)

TL = {"danh_tu": "danh từ", "danh_tu_suru": "danh từ する", "dong_tu": "động từ", "tinh_tu_i": "tính từ い", "tinh_tu_na": "tính từ な",
      "pho_tu": "phó từ", "tu_tuong_thanh": "tượng thanh/hình", "tien_to": "tiền tố", "hau_to": "hậu tố"}
PICK = {}
PICK[1] = pick_vocab(1, {"danh_tu": 1, "danh_tu_suru": 2, "dong_tu": 1, "tinh_tu_i|tinh_tu_na": 1})
PICK[2] = pick_vocab(2, {"dong_tu": 2, "danh_tu_suru": 1, "danh_tu": 1, "tinh_tu_i|tinh_tu_na": 1})
PICK[3] = pick_vocab(3, {"hau_to": 2, "tien_to": 1})
PICK[4] = pick_vocab(4, {"danh_tu_suru": 2, "danh_tu": 2, "dong_tu": 1, "tinh_tu_na": 1, "tu_tuong_thanh": 1})
PICK[5] = pick_vocab(5, {"pho_tu": 1, "dong_tu": 1, "danh_tu_suru": 1, "tinh_tu_na": 1, "danh_tu": 1})
PICK[6] = pick_vocab(6, {"danh_tu_suru": 2, "dong_tu": 1, "danh_tu": 1, "tinh_tu_na": 1})
for m in range(1, 7):
    for x in PICK[m]:
        x["ly_do"] = x["ly_do"].replace(f"khuôn {x['loai']}", f"khuôn loại từ: {TL.get(x['loai'], x['loai'])}")

# ---------- ngữ pháp 問題7: vị trí 1 trợ từ, 2 phó từ, 7 kính ngữ, còn lại mẫu câu; cân bằng ~3-3-3-3 ----------
gused = set()
def gcands(m, loai=None):
    c = best_per_key(m, lambda x: x["key"] not in gused and (loai is None or x["loai"] in loai))
    c.sort(key=lambda x: (-gcnt[x["key"]], -max(gts[x["key"]]), x["key"]))
    return c
s0 = gcands(7, {"tro_tu"})[0]
s1 = next(x for x in gcands(7, {"pho_tu"}) if x["q"]["a"] != s0["q"]["a"])
slot = {0: s0, 1: s1, 6: gcands(7, {"kinh_ngu"})[0]}
for x in slot.values(): gused.add(x["key"])
mau = gcands(7, {"mau_cau", "the_dong_tu"})
sel7 = mau[:9]
for _ in range(10):  # đưa bộ đếm đáp án về 3-3-3-3
    allx = list(slot.values()) + sel7
    c = Counter(x["q"]["a"] for x in allx)
    hi = max((1, 2, 3, 4), key=lambda a: c[a]); lo = min((1, 2, 3, 4), key=lambda a: c[a])
    if c[hi] - c[lo] <= 1:
        break
    out = min([x for x in sel7 if x["q"]["a"] == hi], key=lambda x: (gcnt[x["key"]], max(gts[x["key"]])))
    alt = [x for x in mau if x not in sel7 and x["q"]["a"] == lo]
    if not alt: break
    sel7[sel7.index(out)] = alt[0]
for x in sel7: gused.add(x["key"])
PICK[7] = order_no_adjacent(list(slot.values()) + sel7, fixed=slot)
# ★
c8 = gcands(8); sel8 = []
for a in (1, 2, 3, 4):
    x = next((x for x in c8 if x["q"]["a"] == a and x not in sel8), None)
    if x: sel8.append(x)
sel8 += [x for x in c8 if x not in sel8][:5 - len(sel8)]
for x in sel8: gused.add(x["key"])
PICK[8] = order_no_adjacent(sel8)
for m in (7, 8):
    for x in PICK[m]:
        x["ly_do"] = f"{x['show']} · ra {gcnt[x['key']]} lần ({ky_str(gts[x['key']])}) · ngữ pháp: chọn theo tần suất (cách duy nhất có ích, gấp đôi ngẫu nhiên)"

# ---------- bài đọc (theo bộ) ----------
def sets(m, nq, tmin):
    out = []
    for t, d in enumerate(doc):
        if t < tmin: continue
        for s in d["sections"]:
            for mo in s["mondai"]:
                if mo["n"] != m: continue
                g = defaultdict(list)
                for q in mo["qs"]:
                    g[q.get("p")].append(q)
                for p, qs in g.items():
                    if p and len(qs) == nq and not any(q["id"] in BAD_DOC for q in qs):
                        lab = bd["bai"].get(f"{d['id']}:p{p}", {})
                        out.append(dict(t=t, d=d, p=p, qs=qs, the_loai=lab.get("the_loai"), chu_de=lab.get("chu_de")))
    return out
BLANK = re.compile(r"[（(]\s*([0-9０-９]+)\s*[）)]")
def blanks_ok(s):
    txt = "".join(s["d"]["passages"][s["p"]]["p"])
    nums = {int(unicodedata.normalize("NFKC", m_.group(1))) for m_ in BLANK.finditer(txt)}
    return all(int(q["no"]) in nums for q in s["qs"])
used_ex = set()
def take(m, nq, tmin, n, quota=None, key=None):
    c = [s for s in sets(m, nq, tmin) if (m != 9 or blanks_ok(s))]
    c.sort(key=key or (lambda s: -s["t"]))
    sel, dung = [], set()  # không trùng kỳ nguồn trong cùng mondai
    for want in (quota or [None] * n):
        for s in c:
            if s["t"] in dung or s in sel: continue
            if want and s["the_loai"] not in want.split("|"): continue
            sel.append(s); dung.add(s["t"]); break
    return sel
def g9(s):
    ks = [chuan(npf[q["id"]]["diem_np"]) for q in s["qs"] if q["id"] in npf]
    return -sum(gcnt[k] for k in ks) / max(1, len(ks)), -s["t"]
B = {9: take(9, 4, 20, 1, key=g9),
     10: take(10, 1, 16, 5, ["tieu_luan", "tieu_luan", "thu_email", "tieu_luan", "thong_bao_huong_dan"]),
     11: take(11, 2, 24, 4, ["tieu_luan", "tieu_luan", "tieu_luan", "tieu_luan|giai_thich"]),
     12: take(12, 2, 16, 1)}
B[13] = take(13, 3, 16, 1, key=lambda s: (s["t"] == B[12][0]["t"], -s["t"]))
B[14] = take(14, 2, 16, 1, key=lambda s: (s["t"] in (B[12][0]["t"], B[13][0]["t"]), -s["t"]))
for m, ss in B.items():
    for s in ss:
        s["ly_do"] = (f"Bài {s['the_loai'] or ''} · {s['chu_de'] or ''} — bài đọc không bao giờ lặp nên chọn bài đúng dạng phổ biến nhất "
                      f"của 問題{m} (12 kỳ gần nhất)" + (", ô trống hỏi các điểm ngữ pháp hay ra" if m == 9 else ""))

# ---------- ghép đề đọc ----------
tmpl = doc[-1]  # khuôn 2026-07
no = 0; passages = {}; sections = []
rows_tt = []
def add_q(x_q, src_d, m, ly, pmap=None, key=""):
    global no
    no += 1
    q = copy.deepcopy(x_q); old = q["no"]
    q["id"] = f"{ID}-{no}"; q["no"] = no
    q["src"] = {"de": src_d["id"], "label": src_d["label"], "no": old}; q["ly_do"] = ly
    if pmap is not None and q.get("p"): q["p"] = pmap
    rows_tt.append(dict(no=no, mondai=m, khoa=key, loai="", src={"label": src_d["label"], "no": old}, ly_do=ly))
    return q, old
for s in tmpl["sections"]:
    sec = dict(s, mondai=[])
    for mo in s["mondai"]:
        if not mo["qs"]: continue
        m = mo["n"]; newmo = dict(mo, qs=[])
        if m <= 8:
            for x in PICK[m]:
                q, _ = add_q(x["q"], x["d"], m, x["ly_do"], key=x["show"]); newmo["qs"].append(q)
        else:
            for k_, st in enumerate(B[m], 1):
                pid = str(len(passages) + 1)
                pas = copy.deepcopy(st["d"]["passages"][st["p"]])
                mp = {}
                for qq in st["qs"]:
                    q, old = add_q(qq, st["d"], m, st["ly_do"], pmap=pid); newmo["qs"].append(q); mp[int(old)] = q["no"]
                if m == 9:
                    f = lambda mm: f"（{mp.get(int(unicodedata.normalize('NFKC', mm.group(1))), mm.group(1))}）"
                    pas["p"] = [BLANK.sub(f, x) for x in pas["p"]]
                if m in (10, 11) and pas.get("p"):
                    pas["p"][0] = re.sub(r"^\s*[（(]\s*[0-9０-９]\s*[）)]", f"({k_})", pas["p"][0])
                    if pas.get("vi"): pas["vi"][0] = re.sub(r"^\s*[（(]\s*[0-9]\s*[）)]", f"({k_})", pas["vi"][0])
                passages[pid] = pas
        sec["mondai"].append(newmo)
    sections.append(sec)
cnt_sec = {s["key"]: sum(len(mo["qs"]) for mo in s["mondai"]) for s in sections}
per_m = {str(mo["n"]): len(mo["qs"]) for s in sections for mo in s["mondai"]}
GHI_DOC = ("1 đề do Opus tự chọn từ câu thật 32 kỳ theo quy luật đã chứng minh: từ vựng đã hỏi ≥ 2 lần nhưng KHÔNG ra ở 3 kỳ gần nhất "
           "(luật nghỉ 3 kỳ) + đúng khuôn loại từ; ngữ pháp ra nhiều nhất, 問題7 xếp trợ từ ở câu 1, phó từ câu 2, kính ngữ câu 7; "
           "đáp án dàn đều; bài đọc đúng dạng phổ biến. Kỳ vọng thật: trúng ~1 điểm ngữ pháp, 0–1 từ vựng của đề thật — đây là đề luyện đúng trọng tâm.")
exam_doc = dict(id=ID, y=2026, m=12, label=LABEL, du_doan=True, ghi_chu=GHI_DOC, sections=sections, passages=passages)
idx_doc = dict(id=ID, label=LABEL, y=2026, m=12, total=no, counts=cnt_sec, mondai=per_m, ghi_chu=GHI_DOC, du_doan=True)

# ---------- đề nghe ----------
items = {(t, mo["n"]): mo["items"] for t, d in enumerate(nghe) for mo in d["mondai"]}
lcnt, lts, lshow = Counter(), defaultdict(set), {}
for i, v in m4t.items():
    k = chuan(v["bieu_hien"])
    if k:
        t = [d["id"] for d in nghe].index(i[:10])
        if t not in lts[k]: lcnt[k] += 1
        lts[k].add(t); lshow[k] = v["bieu_hien"]
def it_ok(it): return it["id"] not in BAD_NGHE
# 問題4: tần suất, đẩy xuống biểu hiện của 1–2 kỳ trước (12/2025, 7/2026)
keys = sorted(lcnt, key=lambda k: (bool(lts[k] & {30, 31}), -lcnt[k], -max(lts[k]), k))
sel4, used_t = [], set()
for k in keys:
    c = [(t, it) for t in sorted(lts[k], reverse=True) for it in items.get((t, 4), [])
         if chuan((m4t.get(it["id"]) or {}).get("bieu_hien")) == k and it_ok(it) and t not in used_t]
    if c:
        t, it = c[0]; used_t.add(t)
        nhip = " · ra ở 7/2025 (cách 3 kỳ — nhịp 3 kỳ)" if 29 in lts[k] else ""
        sel4.append(dict(t=t, it=it, ly=f"{lshow[k]} · ra {lcnt[k]} lần ({ky_str(lts[k])}){nhip} · không ra ở 12/2025, 7/2026", key=lshow[k]))
    if len(sel4) == 11: break
def order_l(sel):
    for perm in itertools.islice(itertools.permutations(sel), 300000):
        if all(a["it"]["answer"] != b["it"]["answer"] for a, b in zip(perm, perm[1:])):
            return list(perm)
    return sel
def pick_l(m, n, want, tmin, desc):
    out, used, da = [], set(), Counter()
    for w in want:
        c = [(t, it) for t in range(31, tmin - 1, -1) if t not in used for it in items.get((t, m), [])
             if it_ok(it) and "-" not in it["no"]
             and all((ncd.get(it["id"]) or {}).get(f) in v.split("|") for f, v in w.items())]
        if c:
            # ưu tiên đáp án còn ít (đáp án dàn đều), rồi kỳ mới hơn
            t, it = min(c, key=lambda x: (da[x[1]["answer"]], -x[0]))
            out.append(dict(t=t, it=it, ly=desc(ncd.get(it["id"]) or {}), key="")); used.add(t); da[it["answer"]] += 1
    return out
BC = {"cong_ty": "công ty", "truong_hoc": "trường học", "truyen_thong": "TV/radio/bài giảng", "co_quan_cong": "cơ quan công", "dien_thoai": "điện thoại", "cua_hang_dich_vu": "cửa hàng"}
LCH = {"lam_gi_truoc": "làm gì trước", "lam_gi_sau": "làm gì sau", "ly_do": "lý do", "dieu_quan_trong": "điều quan trọng",
       "van_de_kho_khan": "vấn đề", "chu_de_noi_dung": "nội dung chính", "y_kien_cam_nghi": "ý kiến", "chon_mua_gi": "chọn cái nào"}
dsc = lambda m: (lambda v: f"Dạng phổ biến nhất của 問題{m}: bối cảnh {BC.get(v.get('boi_canh'), v.get('boi_canh'))}, hỏi {LCH.get(v.get('loai_cau_hoi'), v.get('loai_cau_hoi'))}")
L1 = pick_l(1, 5, [dict(boi_canh="truong_hoc", loai_cau_hoi="lam_gi_truoc"), dict(boi_canh="cong_ty", loai_cau_hoi="lam_gi_truoc"),
                   dict(boi_canh="truong_hoc", loai_cau_hoi="lam_gi_sau"), dict(boi_canh="cong_ty", loai_cau_hoi="lam_gi_sau"),
                   dict(boi_canh="dien_thoai|co_quan_cong")], 16, dsc(1))
L2 = pick_l(2, 6, [dict(loai_cau_hoi="ly_do", boi_canh="cong_ty"), dict(loai_cau_hoi="ly_do", boi_canh="truong_hoc"),
                   dict(loai_cau_hoi="ly_do", boi_canh="truyen_thong"), dict(loai_cau_hoi="dieu_quan_trong"),
                   dict(loai_cau_hoi="van_de_kho_khan"), dict(loai_cau_hoi="ly_do", boi_canh="nha|dien_thoai|cua_hang_dich_vu")], 20, dsc(2))
L3 = pick_l(3, 5, [dict(boi_canh="truyen_thong", loai_cau_hoi="chu_de_noi_dung")] * 4 + [dict(boi_canh="truong_hoc", loai_cau_hoi="chu_de_noi_dung|y_kien_cam_nghi")], 16, dsc(3))
# 問題5: 1 bài 1 câu + 1 bài 2 câu (dạng mới từ 12/2020)
s5 = next(dict(t=t, it=it, ly="Bài thảo luận nhiều người (dạng 1番 của 問題5)", key="") for t in range(31, 19, -1)
          for it in items.get((t, 5), []) if it["no"] == "1" and it_ok(it) and t not in {x["t"] for x in L1 + L2 + L3})
d5 = next([dict(t=t, it=a, ly="Bài 2 câu hỏi (dạng 2番 của 問題5)", key=""), dict(t=t, it=b, ly="Bài 2 câu hỏi (dạng 2番 của 問題5)", key="")]
          for t in range(31, 19, -1) if t != s5["t"]
          for a in items.get((t, 5), []) for b in items.get((t, 5), [])
          if a["no"].endswith("-1") and b["no"] == a["no"][:-1] + "2" and it_ok(a) and it_ok(b))
LP = {1: order_l(L1), 2: order_l(L2), 3: order_l(L3), 4: order_l(sel4), 5: [s5] + d5}
tm = nghe[-1]; mondai = []; rows_n = []
for mo in tm["mondai"]:
    m = mo["n"]; new = dict(mo, items=[])
    for k_, x in enumerate(LP[m], 1):
        it = copy.deepcopy(x["it"]); old = it["no"]
        nn = str(k_) if m != 5 else ("1" if k_ == 1 else f"2-{k_ - 1}")
        it["id"] = f"{ID}-m{m}-{nn}"; it["no"] = nn
        it["src"] = {"id": x["it"]["id"], "ky": nghe[x["t"]]["ky"], "label": LAB[x["t"]], "n": m, "no": old}; it["ly_do"] = x["ly"]
        new["items"].append(it)
        rows_n.append(dict(no=nn, mondai=m, khoa=x["key"], loai="", src={"label": LAB[x["t"]], "no": f"問題{m}-{old}"}, ly_do=x["ly"]))
    mondai.append(new)
GHI_NGHE = ("1 đề do Opus tự chọn từ câu thật: 問題4 = biểu hiện ra nhiều nhất, bỏ biểu hiện vừa ra ở 12/2025 và 7/2026 (luật nhịp: gần như không lặp ở 1–2 kỳ), "
            "ưu tiên giữ biểu hiện của 7/2025 (cách 3 kỳ); 問題1–3, 5 = tình huống và kiểu câu hỏi phổ biến nhất; đáp án không trùng liền nhau.")
exam_nghe = dict(id=ID, ky="2026-12", label=LABEL, du_doan=True, ghi_chu=GHI_NGHE,
                 status={"audio": True, "script": True, "answers": True, "vi": True}, mondai=mondai)

# ---------- in để duyệt ----------
for m in range(1, 9):
    print(f"問題{m}:", " | ".join(f"{x['show']}({x['loai'][:6]},{vcnt.get(x['key']) or gcnt.get(x['key'])}x,a{x['q']['a']},{x['d']['label']})" for x in PICK[m]))
for m, ss in B.items():
    print(f"問題{m}:", " | ".join(f"{s['d']['label']} p{s['p']} {s['the_loai']}" for s in ss))
for m in range(1, 6):
    print(f"Nghe 問題{m}:", " | ".join(f"{LAB[x['t']]} {x['it']['no']} a{x['it']['answer']} {x['key']}" for x in LP[m]))
print("Đọc:", no, "câu", cnt_sec, "| Nghe:", sum(len(mo["items"]) for mo in mondai), "câu")

if "--ghi" in sys.argv:
    bak = r"d:\N2\_du_doan\ket_qua\de_codex_cu"; os.makedirs(bak, exist_ok=True)
    for p in glob.glob(r"d:\N2\JLPT N2 - 32 đề web\data\du-doan-*.js") + glob.glob(r"d:\N2\_xu_ly_nghe\build\items\du-doan-*.json"):
        shutil.move(p, os.path.join(bak, os.path.basename(p)))
    with open(r"d:\N2\JLPT N2 - 32 đề web\data\du-doan-chot.js", "w", encoding="utf-8") as f:
        f.write("window.N2DATA = window.N2DATA || {};\nwindow.N2DATA[%s] = %s;\n" % (json.dumps(ID), json.dumps(exam_doc, ensure_ascii=False, separators=(",", ":"))))
    with open(r"d:\N2\JLPT N2 - 32 đề web\data\du_doan.js", "w", encoding="utf-8") as f:
        f.write("window.N2DATA = window.N2DATA || {};\nwindow.N2DATA.__dudoan = %s;\n" % json.dumps({"exams": [idx_doc]}, ensure_ascii=False))
    json.dump(exam_nghe, open(r"d:\N2\_xu_ly_nghe\build\items\du-doan-chot.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(dict(doc_index=idx_doc, nghe_index=dict(id=ID, label=LABEL, ky="2026-12", ghi_chu=GHI_NGHE,
                                                       counts={str(mo["n"]): len(mo["items"]) for mo in mondai}),
                   tom_tat=dict(id=ID, label=LABEL, du_doan=True, doc=rows_tt, nghe=rows_n)),
              open(r"d:\N2\_du_doan\opus\de_opus.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("đã ghi 2 web + de_opus.json; 4 đề cũ cất ở", bak)
