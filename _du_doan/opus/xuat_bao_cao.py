# Opus: cập nhật mô tả đề trong nhan_xet.json + xuất 1 bản báo cáo HTML tự chứa (rồi in PDF bằng Edge)
import json, html as H
NXP = r"d:\N2\_du_doan\nhan_xet.json"
NX = json.load(open(NXP, encoding="utf-8"))
OP = json.load(open(r"d:\N2\_du_doan\opus\de_opus.json", encoding="utf-8"))
NX["muc"]["du_doan"] = [
    "<b>1 đề đọc (71 câu) + 1 đề nghe (30 câu) do Opus tự chọn</b> từ câu thật 32 kỳ (giữ nguyên lời giải, dịch, audio), đúng format 7/2026. Mỗi câu ghi nguồn và lý do chọn.",
    "Từ vựng: từ đã hỏi ≥ 2 lần nhưng KHÔNG ra ở 3 kỳ gần nhất (luật nghỉ 3 kỳ), đúng khuôn loại từ của từng mondai. Ngữ pháp: điểm ra nhiều nhất; 問題7 xếp trợ từ câu 1, phó từ câu 2, kính ngữ câu 7, đáp án chia 3-3-3-3. Nghe 問題4: biểu hiện ra nhiều nhất, bỏ biểu hiện vừa ra ở 12/2025 và 7/2026. Bài đọc, nghe 問題1–3, 5: đúng dạng phổ biến nhất.",
    "<b>Kỳ vọng thực tế</b> (kiểm chứng ngược cùng cách chọn): 1 đề chứa khoảng 5% điểm ngữ pháp (~1 điểm) và 2% từ vựng (0–1 từ) của đề thật; 問題4 là phần trúng nhiều nhất (danh sách đứng đầu trúng ~40%). Đây là đề luyện đúng trọng tâm, không phải đề lộ.",
]
NX["tom_tat"][-1] = ("<b>Độ chính xác của dự đoán</b> (chấm trên 5 kỳ 7/2024–7/2026, chỉ dùng dữ liệu trước mỗi kỳ): danh sách biểu hiện 問題4 trúng 40–44%; "
                     "danh sách ngữ pháp trúng 18% (ngẫu nhiên 10%); từ vựng 9% (ngẫu nhiên 6%) — gần như không đoán được.")
json.dump(NX, open(NXP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

e = H.escape
def rows_tbl(rows, nghe=False):
    tr = "".join(f"<tr><td>{r['no']}</td><td>問題{r['mondai']}</td><td class='ja'>{e(r['khoa'] or '')}</td>"
                 f"<td>{e(r['src']['label'])} {e(str(r['src']['no']))}</td><td>{e(r['ly_do'])}</td></tr>" for r in rows)
    return f"<div class='nc-bang'><table><thead><tr><th>Câu</th><th>Mondai</th><th>Khóa</th><th>Nguồn</th><th>Lý do chọn</th></tr></thead><tbody>{tr}</tbody></table></div>"
li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
paras = lambda xs: "".join(f"<p>{x}</p>" for x in xs)
css = """
:root{--bg:#fbfaf7;--text:#1f2328;--muted:#5f6670;--border:#dcd8cf;--accent:#2f6f8f;--soft:#e8f1f5}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.65 "Segoe UI",system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 18px 60px}
h1{font-size:1.7rem;margin:.2em 0}h2{font-size:1.3rem;margin:1.6em 0 .5em;padding-bottom:4px;border-bottom:2px solid var(--accent)}
h3{font-size:1.08rem;margin:1em 0 .3em}.muted{color:var(--muted)}
.ja{font-family:"Yu Gothic","Meiryo",sans-serif}
.card{background:#fff;border:1px solid var(--border);border-radius:10px;padding:12px 16px;margin:12px 0;break-inside:avoid}
.nc-kl{padding:8px 12px;border-left:3px solid var(--accent);background:var(--soft);border-radius:6px}
.nc-bang{overflow-x:auto;margin:8px 0}table{border-collapse:collapse;width:100%;font-size:.88rem}
th,td{padding:4px 8px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}th{color:var(--muted);white-space:nowrap}
td.so,th.so{text-align:right;white-space:nowrap}td:first-child{white-space:nowrap}
ul{padding-left:1.2em}li{margin:.3em 0}.toc a{color:var(--accent);text-decoration:none}
@media print{body{background:#fff;font-size:12.5px}main{max-width:none;padding:0}.card{border-color:#ccc}h2{break-before:auto}}
"""
blocks = "".join(f"<div class='card'>{b}</div>" for b in NX["nghien_cuu"])
tt = OP["tom_tat"]
page = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Báo cáo quy luật ra đề JLPT N2</title><style>{css}</style></head><body><main>
<h1>Báo cáo: Quy luật ra đề JLPT N2 và đề dự đoán 12/2026</h1>
<p class="muted">Người nghiên cứu: Opus · cập nhật {NX['cap_nhat']} · dữ liệu: 32 kỳ 7/2010 → 7/2026 (2.347 câu đọc, 986 câu nghe), nhãn loại từ/ngữ pháp/chủ đề cho từng câu.</p>
<p class="muted"><b>Phương pháp:</b> mỗi quy luật so với ngẫu nhiên (xáo thứ tự 32 kỳ hàng nghìn lần, hoặc xác suất chính xác), phải đúng ở cả hai nửa dữ liệu (2010–2017 và 2018–2026); cách đoán được chọn trên 5 kỳ 12/2021–12/2023 rồi chấm trên 5 kỳ 7/2024–7/2026 chưa dùng để chọn (chống overfitting). Mọi số liệu được tính lại độc lập và đối chiếu với bản tính thứ hai (Codex) — khớp.</p>
<h2>1. Tóm tắt</h2>{li(NX['tom_tat'])}
<h2>2. Cách ôn 11 ngày còn lại</h2>{paras(NX['muc']['cach_on'])}
<h2>3. Nghiên cứu và chứng minh</h2>{blocks}
<h2>4. Format đề qua các năm</h2><div class='card'>{paras(NX['muc']['format'])}</div>
<h2>5. Đề dự đoán 12/2026 (1 đề đọc + 1 đề nghe)</h2>
<div class='card'>{paras(NX['muc']['du_doan'])}
<p>Làm đề trên web: <b>d:\\N2\\JLPT N2 - 32 đề web\\index.html</b> → "🎯 Đề dự đoán 12/2026" · <a href="../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/ky/du-doan-chot">phần nghe</a>.</p></div>
<h3>Đề đọc — 71 câu</h3>{rows_tbl(tt['doc'])}
<h3>Đề nghe — 30 câu</h3>{rows_tbl(tt['nghe'], True)}
</main></body></html>"""
out = r"d:\N2\Du doan N2\Bao cao quy luat de N2.html"
open(out, "w", encoding="utf-8").write(page)
print("ghi", out, len(page))
