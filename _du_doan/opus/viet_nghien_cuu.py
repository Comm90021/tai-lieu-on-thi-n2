# Opus: sinh mục "Nghiên cứu & chứng minh" (HTML) từ số liệu tự tính → nhan_xet.json["nghien_cuu"]
import json, math, re, unicodedata, html as H, glob
from collections import defaultdict, Counter

KQ = json.load(open(r"d:\N2\_du_doan\opus\ket_qua.json", encoding="utf-8"))
NH = json.load(open(r"d:\N2\_du_doan\opus\nhip.json", encoding="utf-8"))
NXP = r"d:\N2\_du_doan\nhan_xet.json"
NX = json.load(open(NXP, encoding="utf-8"))
e = H.escape
vn = lambda x, d=1: (f"{x:.{d}f}").replace(".", ",")
pct = lambda x, d=1: vn(100 * x, d) + "%"
ja = lambda s: f'<span class="ja">{e(s)}</span>'
jl = lambda xs: "、".join(ja(x) for x in xs)


def table(head, rows, so=()):
    th = "".join(f"<th{' class=so' if i in so else ''}>{h}</th>" for i, h in enumerate(head))
    tr = "".join("<tr>" + "".join(f"<td{' class=so' if i in so else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="nc-bang"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def block(tieu_de, ket_luan, *phan):
    return f'<h3>{tieu_de}</h3><p class="nc-kl">{ket_luan}</p>' + "".join(phan)


P = lambda s: f"<p>{s}</p>"
out = []
LT = KQ["do_tre"]

# 1. Từ vựng nghỉ 3 kỳ
v = LT["V"]; rows = []
for r in v["theo_do_tre"][:8]:
    rows.append([f"{r['L']} kỳ", r["cap"], f"<b>{r['quan_sat']}</b>", f"{vn(r['ky_vong'])} ({r['ci95'][0]}–{r['ci95'][1]})"])
hd = {h: v["hai_nua"][h] for h in ("dau", "sau")}
f3 = lambda h: "·".join(str(r["quan_sat"]) for r in hd[h][:3]) + " (ngẫu nhiên ~" + vn(sum(r["ky_vong"] for r in hd[h][:3]) / 3) + " mỗi khoảng)"
ngoai = "; ".join(f"{ja(x['chung'][0])} ({x['a']} → {x['b']})" for x in v["vi_du_L1_3"])
t16 = NH["V"]["tong16"]
out.append(block(
    "1. Từ vựng: luật \"nghỉ 3 kỳ\" — chắc chắn",
    "Một từ đã được hỏi (ở bất kỳ mondai 文字語彙 nào) gần như <b>không bao giờ được hỏi lại trong 3 kỳ kế tiếp</b> (1,5 năm). Sau đó thì trở lại bình thường.",
    table(["Hai kỳ cách nhau", "Số cặp kỳ", "Từ chung thực tế", "Nếu ngẫu nhiên: TB (95%)"], rows, so=(1, 2, 3)),
    P(f"<b>Chứng minh:</b> xáo ngẫu nhiên thứ tự 32 kỳ 5.000 lần (giữ nguyên bộ từ mỗi kỳ): cách 1–3 kỳ thực tế chỉ có "
      f"<b>{v['L1_3']['quan_sat']}</b> từ chung, ngẫu nhiên trung bình {vn(v['L1_3']['ky_vong'])}; không lần xáo nào thấp như vậy (p &lt; 0,0002). "
      f"Đúng ở cả hai nửa: 2010–2017 cách 1·2·3 kỳ = {f3('dau')}; 2018–2026 = {f3('sau')}. "
      f"Riêng 16 kỳ gần nhất: từ chung với kỳ liền trước {t16['cach1']}, cách 2 kỳ {t16['cach2']}, cách 3 kỳ {t16['cach3']} — trong khi một kỳ xa bất kỳ chung trung bình {vn(t16['tb_ky_xa']/16, 2)} từ."),
    P(f"Cả 32 kỳ chỉ có 3 ngoại lệ: {ngoai}."),
    P("<b>Dùng:</b> khoảng 90 từ đã hỏi ở 7/2025, 12/2025, 7/2026 gần như chắc không ra ở 12/2026 → bỏ qua khi ôn; dồn sức cho từ của các kỳ trước đó.")))

# 2. Nghe 問題4 nhịp 3 kỳ
l4 = LT["L4"]; rr = l4["theo_do_tre"]
rows = [[r["ky"].replace("-", "/")[5:] + "/" + r["ky"][:4] if False else r["ky"], r["cach1"], r["cach2"], f"<b>{r['cach3']}</b>", jl(r["vd_cach3"]) or "—"]
        for r in NH["L4"]["theo_ky"]]
for r in rows:
    y, m = r[0].split("-"); r[0] = f"{int(m)}/{y}"
t4 = NH["L4"]["tong16"]
dem = sum(1 for r in NH["L4"]["theo_ky"] if r["cach3"] > 0)
# kiểm chứng ngược luật nhịp (tính lại tại đây)
def chuan(x):
    x = H.unescape(re.sub(r"<[^>]+>", "", x or "")).replace("～", "")
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", x)).translate(str.maketrans("", "", "〜・"))
m4 = json.load(open(r"d:\N2\_du_doan\nhan\nghe_m4.json", encoding="utf-8"))
by = defaultdict(set)
for k, x in m4.items():
    c = chuan(x["bieu_hien"])
    if c:
        by[k[:10]].add(c)
K = [by[i] for i in sorted(by)]
def rank(t, nhip, cong3=0):
    cnt, last, seen = Counter(), {}, defaultdict(set)
    for s in range(t):
        for k in K[s]:
            cnt[k] += 1; last[k] = s; seen[k].add(s)
    def sc(k):
        x = cnt[k]
        if nhip:
            x = x - 100 if seen[k] & {t - 1, t - 2} else x + (cong3 if t - 3 in seen[k] else 0)
        return (-x, -last[k], k)  # phá hòa cố định theo chuỗi
    return sorted(cnt, key=sc)
def bt(lo, hi, nhip, cong3=0):
    h = n = 0
    for t in range(lo, hi):
        h += len(set(rank(t, nhip, cong3)[:44]) & K[t]); n += len(K[t])
    return f"{h}/{n} = {pct(h/n)}"
out.append(block(
    "2. Nghe 問題4: \"nhịp 3 kỳ\" — chắc chắn, mạnh dần",
    "Biểu hiện then chốt của 即時応答 <b>không lặp ở kỳ liền sau hay cách 2 kỳ</b>, nhưng <b>hay quay lại đúng sau 3 kỳ</b> (1,5 năm).",
    table(["Kỳ", "Lấy từ kỳ cách 1", "cách 2", "cách 3", "Biểu hiện lấy từ kỳ cách 3"], rows, so=(1, 2, 3)),
    P(f"16 kỳ gần nhất cộng lại: lấy từ kỳ cách 1 lượt <b>{t4['cach1']}</b>, cách 2 lượt <b>{t4['cach2']}</b>, cách 3 lượt <b>{t4['cach3']}</b>; "
      f"một kỳ xa bất kỳ chỉ trung bình {vn(t4['tb_ky_xa']/16, 2)}/kỳ. {dem}/16 kỳ có ít nhất 1 biểu hiện lấy từ đúng 3 kỳ trước."),
    P(f"<b>Chứng minh (toàn bộ 32 kỳ, xáo 5.000 lần):</b> cách 3 kỳ có {rr[2]['quan_sat']} biểu hiện chung, ngẫu nhiên {vn(rr[2]['ky_vong'])} "
      f"(95%: {rr[2]['ci95'][0]}–{rr[2]['ci95'][1]}), p = {vn(rr[2]['p_cao'], 4)}; cách 1 kỳ {rr[0]['quan_sat']} (ngẫu nhiên {vn(rr[0]['ky_vong'])}), "
      f"cách 2 kỳ {rr[1]['quan_sat']} ({vn(rr[1]['ky_vong'])}). Hai nửa cùng chiều: 2010–2017 cách 3 kỳ {l4['hai_nua']['dau'][2]['quan_sat']} vs {vn(l4['hai_nua']['dau'][2]['ky_vong'])}; "
      f"2018–2026 {l4['hai_nua']['sau'][2]['quan_sat']} vs {vn(l4['hai_nua']['sau'][2]['ky_vong'])} (p = {vn(l4['hai_nua']['sau'][2]['p_cao'], 3)})."),
    P(f"<b>Kiểm chứng ngược</b> (danh sách 44 biểu hiện đứng đầu, chỉ dùng dữ liệu trước mỗi kỳ): đếm tần suất thuần trúng {bt(22, 27, False)} ở 5 kỳ thẩm định và {bt(27, 32, False)} ở 5 kỳ giữ lại; "
      f"thêm luật nhịp (đẩy xuống biểu hiện vừa ra ở 1–2 kỳ trước) trúng {bt(22, 27, True)} và {bt(27, 32, True)}; "
      f"nếu cộng thêm điểm cho biểu hiện của đúng 3 kỳ trước: {bt(22, 27, True, 3)} và {bt(27, 32, True, 3)}. "
      "Luật đẩy xuống tăng nhỏ nhưng cùng chiều ở cả hai giai đoạn → dùng để chọn 問題4 cho đề nghe dự đoán. "
      "Cộng điểm kỳ cách 3 hòa ở kỳ thẩm định nên không dùng (chống overfitting: hòa thì chọn cách đơn giản) — nhịp 3 kỳ có thật, nhưng các biểu hiện đó vốn đã nằm sẵn trong danh sách tần suất."),
    P(f"<b>Dùng cho 12/2026:</b> kỳ cách 3 lượt là <b>7/2025</b>: {jl(KQ['l4_7_2025'])}. Biểu hiện của 12/2025 và 7/2026 gần như chắc không ra.")))

# 3. Ngữ pháp không có nhịp
g = LT["G"]; tg = NH["G"]["tong16"]
out.append(block(
    "3. Ngữ pháp: không có nhịp",
    "Điểm ngữ pháp lặp lại <b>không theo nhịp nào</b> — không tránh kỳ gần, không chu kỳ.",
    P(f"Cách 1–3 kỳ: {g['L1_3']['quan_sat']} điểm chung, ngẫu nhiên {vn(g['L1_3']['ky_vong'])} (p = {vn(g['L1_3']['p'], 2)}, không khác). "
      f"16 kỳ gần nhất: lấy từ kỳ cách 1·2·3 lượt = {tg['cach1']}·{tg['cach2']}·{tg['cach3']}, một kỳ xa trung bình {vn(tg['tb_ky_xa']/16, 2)}/kỳ. "
      "Vài độ trễ lẻ (cách 2, 4, 5 kỳ) lệch với p ≈ 0,02 nhưng kiểm 15 độ trễ cùng lúc thì đó là nhiễu."),
    P("<b>Dùng:</b> chỉ còn tần suất là có ích — điểm ra nhiều lần vẫn đoán trúng gấp đôi ngẫu nhiên (mục 10).")))

# 4. Từ vựng cách 11 kỳ
r11 = v["theo_do_tre"][10]; b2021 = v["L11_bo_2021"]
vd11 = "; ".join(f"{x['a']} → {x['b']}: {jl(x['chung'])}" for x in v["vi_du_L11"][:6])
out.append(block(
    "4. Từ vựng \"cách 11 kỳ\": từng có, nay đã yếu → KHÔNG dùng",
    "Giai đoạn 2010–2023 từ vựng hay quay lại sau đúng 11 kỳ (~5,5–6 năm), nhưng 5 cặp gần nhất không còn — nên không đặt cược vào đề 7/2021 (sửa lại gợi ý ở bản trước).",
    P(f"Toàn bộ: cách 11 kỳ có {r11['quan_sat']} từ chung trên {r11['cap']} cặp, ngẫu nhiên {vn(r11['ky_vong'])} (95%: {r11['ci95'][0]}–{r11['ci95'][1]}). "
      f"Bỏ hẳn đợt dùng lại câu 12/2020–12/2021: vẫn {b2021['quan_sat']} trên {b2021['cap']} cặp so với {vn(b2021['ky_vong'])} → không phải do đợt COVID. "
      f"Nhưng tách hai nửa: 2010–2017 {v['hai_nua']['dau'][10]['quan_sat']} vs {vn(v['hai_nua']['dau'][10]['ky_vong'])}; 2018–2026 chỉ {v['hai_nua']['sau'][10]['quan_sat']} vs {vn(v['hai_nua']['sau'][10]['ky_vong'])} → <b>không lặp lại ở giai đoạn gần</b>, theo luật chống overfitting thì không dùng."),
    P(f"Ví dụ: {vd11}.")))

# 5. Lặp nguyên văn (tự dò)
def load(p):
    t = open(p, encoding="utf-8").read()
    return json.loads(t[t.index("= {", t.index("N2DATA[")) + 2:].rstrip().rstrip(";"))
def c2(x):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", H.unescape(re.sub(r"<[^>]+>", "", x or ""))))
sig = defaultdict(list)
for p in sorted(glob.glob(r"d:\N2\JLPT N2 - 32 đề web\data\n2-*.js")):
    d = load(p)
    for s in d["sections"]:
        for m in s["mondai"]:
            if m["n"] <= 8:
                for q in m["qs"]:
                    sig[(m["n"], c2(q["s"]), tuple(sorted(c2(o["t"]) for o in q["o"])))].append((d["label"], m["n"], q["no"], c2(q["s"])))
rows = [[f"{v_[0][0]} 問題{v_[0][1]} câu {v_[0][2]}", f"{v_[1][0]} 問題{v_[1][1]} câu {v_[1][2]}", ja(v_[0][3][:38])]
        for v_ in sig.values() if len({x[0] for x in v_}) > 1]
out.append(block(
    "5. Câu ra lại y nguyên: chỉ có ở đợt 2021",
    f"Tự dò lại toàn bộ 2.347 câu: <b>{len(rows)} câu đọc giống hệt từng chữ</b> (câu đề + 4 phương án), tất cả nằm ở 7/2021 và 12/2021, lấy từ đề 12/2010 – 12/2015; nghe có 1 câu 問題4 mở đầu giống hệt (7/2012 → 7/2021).",
    table(["Lần đầu", "Ra lại", "Câu"], rows),
    P("Ngoài đợt này (ngay sau khi hủy kỳ 7/2020) không có câu nào ra lại y nguyên → đừng trông chờ \"đề lộ\"; nếu có dùng lại thì là câu của ~6–10 năm trước.")))

# 6. Ôn cái cũ phủ bao nhiêu
cv = KQ["phu"]
rows = []
for i in range(6, 16):
    rv, rg, rl = cv["V"]["theo_ky"][i], cv["G"]["theo_ky"][i], cv["L4"]["theo_ky"][i]
    rows.append([rv["label"], f"{rv['cu']}/{rv['tong']}", f"{rg['cu']}/{rg['tong']}", f"{rl['cu']}/{rl['tong']}"])
out.append(block(
    "6. Ôn lại cái đã từng ra phủ được bao nhiêu",
    f"Trung bình 10 kỳ gần nhất: <b>{pct(cv['V']['tb_10_ky'], 0)} từ vựng, {pct(cv['G']['tb_10_ky'], 0)} điểm ngữ pháp, {pct(cv['L4']['tb_10_ky'], 0)} biểu hiện 問題4</b> của một kỳ là thứ đã từng được hỏi ở các kỳ trước.",
    table(["Kỳ", "Từ vựng đã từng ra", "Ngữ pháp", "Biểu hiện 問題4"], rows, so=(1, 2, 3)),
    P("<b>Dùng:</b> ôn hết từ/ngữ pháp/biểu hiện của 32 đề là cách chắc ăn nhất để phủ ~40–57% điểm của kỳ tới; phần còn lại là điểm mới, phải học rộng.")))

# 7. Khuôn loại từ
TL = {"danh_tu": "danh từ", "danh_tu_suru": "danh từ する", "dong_tu": "động từ", "tu_tuong_thanh": "tượng thanh/hình", "pho_tu": "phó từ"}
MD = {"D1": ("漢字読み", 5), "D2": ("表記", 5), "D4": ("文脈規定", 7), "D5": ("言い換え", 5), "D6": ("用法", 5)}
def bin_exp(n, p, ks):
    return 32 * sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in ks)
rows = []
for mk, tl, ks in (("D1", "dong_tu", (1,)), ("D1", "danh_tu_suru", (1, 2)), ("D2", "dong_tu", (1, 2)), ("D4", "danh_tu_suru", (2,)),
                   ("D4", "dong_tu", (1,)), ("D4", "tu_tuong_thanh", (1,)), ("D5", "pho_tu", (1,)), ("D6", "dong_tu", (1,))):
    q = KQ["han_ngach"][mk][tl]; name, n = MD[mk]
    thuc = sum(c for k, c in q["phan_bo"].items() if int(k) in ks)
    rows.append([ja(name), TL[tl], "đúng " + " hoặc ".join(map(str, ks)), f"<b>{thuc}</b>/32", vn(bin_exp(n, q["tb"] / n, ks)) + "/32",
                 f"{vn(q['phuong_sai'], 2)} / {vn(q['phuong_sai_ngau_nhien'], 2)}", vn(q["p_thap"], 4)])
out.append(block(
    "7. Đề có \"khuôn\" loại từ cố định",
    "Số câu mỗi loại từ trong từng mondai dao động <b>ít hơn hẳn</b> so với chọn ngẫu nhiên → người ra đề giữ khuôn.",
    table(["Mondai", "Loại từ", "Số câu/kỳ", "Số kỳ thực tế", "Nếu ngẫu nhiên", "Phương sai thực / ngẫu nhiên", "p"], rows, so=(3, 4, 5, 6)),
    P("<b>Chứng minh:</b> \"nếu ngẫu nhiên\" = số kỳ kỳ vọng theo phân phối nhị thức với đúng tỉ lệ loại từ chung; p = tỉ lệ 3.000 lần mô phỏng có phương sai thấp như thực tế."),
    P("<b>Dùng:</b> 漢字読み gần như luôn có 1 động từ và 1–2 danh từ する; 文脈規定 có 2 danh từ する, 1 động từ, 1 từ tượng thanh/hình; 言い換え có đúng 1 phó từ.")))

# 8. Đáp án
A = KQ["dap_an"]; MN = {"D1": "漢字読み", "D2": "表記", "D5": "言い換え", "D6": "用法", "D8": "★ (問題8)", "D9": "文章の文法"}
rows = []
for k, name in MN.items():
    x = A.get(k, {}).get("du_o")
    if x:
        rows.append([ja(name), f"{x['so_cau']} câu", f"<b>{x['du']}</b>/{x['so_ky']}", pct(x["p_ngau_nhien"]), f"{x['p_value']:.1e}".replace(".", ",")])
d7 = A["D7_bo_dem"]; d7m = {tuple(r["bo"]): r for r in d7}
lt = [[ja(n), A[k]["lien_truoc"]["so_cap"], f"<b>{A[k]['lien_truoc']['quan_sat']}</b>", vn(A[k]["lien_truoc"]["ky_vong"])]
      for k, n in (("D7", "問題7"), ("N2", "聴解 問題2"), ("N4", "聴解 問題4"), ("N5", "聴解 問題5"))]
out.append(block(
    "8. Đáp án được dàn đều có chủ ý",
    "Mondai 5 câu gần như luôn dùng đủ cả 4 ô; 問題7 (12 câu) hay chia đúng 3-3-3-3; câu liền nhau ít khi trùng đáp án.",
    table(["Mondai", "Số câu", "Số kỳ đủ 4 ô", "Nếu ngẫu nhiên", "Xác suất ngẫu nhiên ra được như vậy"], rows, so=(2, 3, 4)),
    P(f"<b>Cách tính:</b> 5 câu, mỗi câu 4 ô đều nhau → số cách có đủ 4 ô = 240 trên 4⁵ = 1.024 cách = 23,4%. "
      f"問題7: chia đúng 3-3-3-3 ở <b>{d7m[(3,3,3,3)]['so_ky']}/32 kỳ</b> (ngẫu nhiên chỉ {pct(d7m[(3,3,3,3)]['p_ngau_nhien'])} ≈ 0,7 kỳ); "
      f"3-3-3-3 hoặc 4-3-3-2 ở {d7m[(3,3,3,3)]['so_ky'] + d7m[(4,3,3,2)]['so_ky']}/32 kỳ."),
    table(["Phần", "Số cặp câu liền nhau", "Trùng đáp án thực tế", "Kỳ vọng (đã tính cân bằng)"], lt, so=(1, 2, 3)),
    P("<b>Dùng khi bí:</b> mondai 5 câu còn thiếu ô nào thì câu bí rất có thể là ô đó; 問題7 đếm 11 câu đã làm, ô nào mới có 2 thì câu còn lại hay là ô đó; tránh chọn trùng đáp án câu liền trước ở 問題7 và phần nghe.")))

# 9. Mùa
s = KQ["mua"]
out.append(block(
    "9. Kỳ tháng 7 và tháng 12 không khác nhau",
    "Không có \"đề tháng 12 giống đề tháng 12\".",
    P(f"So số khóa chung giữa hai kỳ cùng tháng với hai kỳ khác tháng (đã trừ ảnh hưởng khoảng cách): từ vựng chênh {vn(s['V']['chenh'], 3)} khóa/cặp (p = {vn(s['V']['p'], 2)}), "
      f"ngữ pháp {vn(s['G']['chenh'], 3)} (p = {vn(s['G']['p'], 2)}), 問題4 {vn(s['L4']['chenh'], 3)} (p = {vn(s['L4']['p'], 2)}) — đều bằng 0.")))

# 10. Kiểm chứng ngược của Opus
B = KQ["kiem_chung"]; rows = []
for kind, ten in (("V", "Từ vựng (120 từ, bỏ từ của 3 kỳ gần)"), ("G", "Ngữ pháp (84 điểm ra nhiều nhất)"), ("L4", "問題4 (44 biểu hiện ra nhiều nhất)")):
    gl = B[kind]["giu_lai"]
    vd = "; ".join(f"{r['label']}: {jl(r['cau_trung'][:4])}" for r in B[kind]["theo_ky"][5:] if r["cau_trung"])
    rows.append([ten, f"<b>{gl['trung']}/{gl['tong']} = {pct(gl['ti_le'])}</b>", pct(gl["ngau_nhien"]), vd])
out.append(block(
    "10. Kiểm chứng ngược (tự làm): đoán được bao nhiêu",
    "Đứng ở trước mỗi kỳ 7/2024 → 7/2026, chỉ dùng các kỳ trước đó để lập danh sách, rồi đếm số câu của đề thật nằm trong danh sách.",
    table(["Danh sách", "Trúng (5 kỳ)", "Ngẫu nhiên", "Ví dụ trúng"], rows, so=(1, 2)),
    P("<b>Kết luận:</b> 問題4 đoán tốt (gần 4 lần ngẫu nhiên), ngữ pháp gấp đôi ngẫu nhiên, từ vựng chỉ nhỉnh hơn ngẫu nhiên một chút.")))

# 11. Đối chiếu Codex
out.append(block(
    "11. Đối chiếu với bản tính của Codex",
    "Mình tính lại độc lập từ dữ liệu gốc; các con số chính khớp với bản Codex.",
    P("Khớp: tránh lặp gần (từ vựng, 問題4), nhịp 3 kỳ ở 問題4, không có hiệu ứng mùa, ngữ pháp không có nhịp, đáp án dàn đều, 9 câu đọc lặp nguyên văn, kiểm chứng ngược từ vựng 9,3% và ngữ pháp 18,1% (trùng từng con số). "
      "問題4 cũng khớp 40,0% sau khi mình cố định cách phá hòa điểm (lần đầu ra 41,8% vì phá hòa theo thứ tự ngẫu nhiên — đã sửa để chạy lại lần nào cũng ra cùng số)."),
    P("Mình sửa 2 điểm: (1) bỏ gợi ý \"đánh cược đề 7/2021\" vì quy luật cách 11 kỳ không còn ở giai đoạn gần; "
      "(2) thêm luật nhịp 3 kỳ vào phần chọn 問題4 của đề nghe dự đoán (Đề chốt không còn các biểu hiện vừa ra ở 12/2025 như 〜わりに, 〜ところだった, ご覧になる).")))

NX["nghien_cuu"] = out
NX["tom_tat"][3] = ("<b>\"Quỹ tích\" đã chứng minh ở nghe 問題4 — nhịp 3 kỳ:</b> 16 kỳ gần nhất lấy lại biểu hiện từ kỳ cách 1 lượt 2 lần, cách 2 lượt 1 lần, "
                    "nhưng cách 3 lượt tới 20 lần. Kỳ cách 12/2026 ba lượt là 7/2025 → biểu hiện của 7/2025 đáng học; của 12/2025, 7/2026 thì gần như không ra.")
NX["muc"]["quy_tich"][3] = ("<b>4. Từ vựng cách 11 kỳ — từng có, nay đã yếu, KHÔNG dùng.</b> 2010–2017 rất rõ (12 từ chung trên 5 cặp, ngẫu nhiên 2,6) nhưng 5 cặp gần nhất chỉ 2 (ngẫu nhiên 2,1). "
                            "Vì vậy bỏ gợi ý \"đánh cược đề 7/2021\" ở bản trước. Chi tiết ở mục Nghiên cứu & chứng minh.")
NX["muc"]["cach_on"][0] = ("<b>1. Nghe 問題4 (lời nhất):</b> học danh sách biểu hiện đứng đầu (trúng ~40–44%) và 11 biểu hiện của 7/2025 (nhịp 3 kỳ); "
                           "biểu hiện của 12/2025 và 7/2026 có thể để sau.")
json.dump(NX, open(NXP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ghi", len(out), "khối nghiên cứu vào", NXP)
