# Đề bài Codex N (02/12/2026) — Trắc nghiệm từ vựng (gpt-6.2-sol, medium)

Bạn làm CẢ mục 1 (build_tracnghiem.py + tn_sua.json rỗng {}) và mục 2 (giao diện) và test_tn.js trong kế hoạch dưới. Phần 'Phân việc' chỉ để biết — Haiku/Opus làm phần soát.

Bắt buộc đọc trước: d:\N2\_chung\HOP_DONG.md mục 6, d:\N2\_xu_ly_tuvung\build_tuvung.py, d:\N2\Tu vung N2\assets\tv.js (window.N2TVCORE, prefs, st, đánh dấu đỏ), index.html (cách gắn ?v=), _kiem\test_tv.js + chup.js (mẫu CDP; chọn tab type==='page'; đặt N2_EDGE_NO_SANDBOX=1 nếu Edge lỗi GPU).
Python: py -I -X utf8 <file.py>. Dữ liệu chỉ đọc từ Tu vung N2\data\tuvung.js (không sửa build_tuvung.py). Chỉ số từ = chỉ số trong N2TV.words; khi tuvung.js đổi v thì tracnghiem.js phải build lại (ghi N2TV.v vào N2TN.src_v, trang kiểm khớp, lệch thì ẩn nút và báo).
Ngẫu nhiên có seed cố định khi build (tái lập được). Mỗi loại tối đa 1 câu/từ. Lựa chọn trộn vị trí lúc hiển thị (không cố định đáp án ở ô 1).
Lựa chọn hiển thị: Cách đọc = 4 cách đọc kana; Nghĩa = 4 nghĩa Việt (đảo chiều: 4 từ Nhật); Đồng/Trái nghĩa = 4 từ Nhật. Câu hỏi đồng/trái: 'Từ gần nghĩa nhất với 〇〇' / 'Từ trái nghĩa với 〇〇'.

Cuối: chạy build, test_tv.js, chup.js, test_tn.js — đều đạt; cập nhật HOP_DONG.md mục 6; KHÔNG git commit. In tóm tắt: số câu mỗi loại, số nhiễu bị loại bởi từng luật kiểm, file sửa, kết quả kiểm thử.

---

# Kế hoạch: Trắc nghiệm từ vựng (Cách đọc · Nghĩa · Đồng nghĩa · Trái nghĩa)

## Bối cảnh
Trang `d:\N2\Tu vung N2\` hiện chỉ để quét bảng/thẻ 5.796 từ (`data\tuvung.js` = `window.N2TV`, cột `[w, r, hv, m, syn, ant, rel, use, mx, src, de]`). Người dùng muốn tự kiểm tra bằng trắc nghiệm trước kỳ thi 06/12. Đã chốt:
- Làm **trong trang Từ vựng**.
- **Ưu tiên từ đã ra đề + từ đỏ**.
- **Làm từng câu, hiện đáp án ngay**, giống "Luyện từng câu".

Số liệu kho từ:
- 4.640 từ có kanji → làm được câu Cách đọc.
- 5.796 từ có nghĩa → câu Nghĩa.
- 5.278 từ có đồng nghĩa → câu Đồng nghĩa.
- 3.633 từ có trái nghĩa → câu Trái nghĩa.
- 1.185 từ đã ra trong 32 đề.

## Cách làm

### 1. Ngân hàng câu dựng sẵn — `_xu_ly_tuvung\build_tracnghiem.py` → `Tu vung N2\data\tracnghiem.js`
Phương án nhiễu được dựng sẵn khi build, không bốc tại trình duyệt, để kiểm được chất lượng và sửa tay. Định dạng `window.N2TN = {v, doc:[...], nghia:[...], dong:[...], trai:[...]}`; mỗi câu `[chỉ số từ, đáp án, [3 nhiễu]]` (nghĩa/đồng/trái lưu chỉ số từ của nhiễu nếu có trong kho để hiện nghĩa khi giải thích). Luật nhiễu (Opus chốt, giống bẫy đề thật):
- **Cách đọc** (như 問題1): biến đổi cách đọc đúng theo các bẫy:
  - Âm dài ↔ ngắn: こう↔こ, しゅう↔しゅ, えい↔え.
  - Thêm/bỏ dấu ゛.
  - Thêm/bỏ っ.
  - ゃゅょ ↔ やゆよ.
  - Thêm/bỏ ん.
  - Lấy âm On khác của cùng chữ Hán từ từ khác trong kho, ví dụ 生 せい/しょう.

  Bỏ nhiễu nào trùng cách đọc thật của bất kỳ từ cùng chữ viết. 4 lựa chọn phải khác nhau.
- **Nghĩa** (từ Nhật → chọn nghĩa Việt; có nút đảo chiều nghĩa → chọn từ): nhiễu là nghĩa của từ cùng loại (động từ / tính từ い / する / danh từ, đoán theo đuôi cách đọc). Ưu tiên từ **có chung chữ Hán** để dễ nhầm. Loại nhiễu nào trùng ≥ 50% chữ nghĩa với đáp án, hoặc nằm trong syn/rel của từ hỏi.
- **Đồng nghĩa** (như 問題4 言い換え): đáp án là một từ trong `syn`, ưu tiên từ có trong kho. Nhiễu là đồng nghĩa/từ của các từ cùng loại, loại bỏ nếu nằm trong syn/rel/ant của từ hỏi.
- **Trái nghĩa**: đáp án lấy từ `ant`. Nhiễu như trên, loại bỏ nếu nằm trong ant/syn của từ hỏi.
- File ghi đè tay `_xu_ly_tuvung\tn_sua.json`: `{"<loại>|<w|r>": null (bỏ câu) | {đáp án, nhiễu}}`, áp sau cùng.
- Script tự kiểm: không trùng lựa chọn; nhiễu ≠ đáp án; nhiễu cách đọc không phải cách đọc thật; nhiễu đồng/trái không nằm trong syn/ant. In số câu mỗi loại.

### 2. Giao diện trong trang Từ vựng (`assets\tv.js`, `tv.css`, `index.html`)
- Nút **"📝 Trắc nghiệm"** trên thanh đầu, route `#tn`. Thoát thì về đúng vị trí quét cũ.
- Chip chọn dạng: Trộn · Cách đọc · Nghĩa · Đồng nghĩa · Trái nghĩa. Chip nguồn mặc định là **Ưu tiên**: từ đã ra đề ×3, từ đỏ/chưa thuộc ×3, sách N2 ×1. Có thêm: Chỉ từ đỏ · Chỉ đã ra đề · Theo sách đang bật.
- Thẻ câu hỏi chữ to, 4 lựa chọn là `div role="button"`, chép được chữ. Có A−/A+ dùng lại `prefs.scale`. Bàn phím 1–4, Enter = câu tiếp.
- Sau khi chọn, hiện:
  - Đúng/sai.
  - Đáp án đúng, kèm cách đọc · Hán Việt · nghĩa của từ hỏi.
  - Nghĩa và cách đọc của **cả 4 lựa chọn**.
  - Chip "Đã ra đề" có link câu gốc (dùng lại phần `de` đang hiện ở bố cục Thẻ).
- Nút: "Câu tiếp ›" (bốc câu ngẫu nhiên khác, không lặp trong phiên) · "‹ Câu trước" · "✓ Đã hiểu" (gỡ đỏ).
- Thanh đầu ghi: "Trắc nghiệm · Cách đọc · đã làm n · đúng k (x%)".
- Câu sai → đặt từ thành **đỏ** (`st` s=2) để hiện trong lọc "Từ đỏ" của bảng quét. Thống kê lưu `n2tv:tn` = `{d:{loại:[làm, đúng]}, seen:[...]}`.
- Nút phụ "Câu 文字・語彙 đề thật" → `../JLPT N2 - 32 đề web/index.html#/luyen/ngau-nhien/moji`.
- Điện thoại 390px: không cuộn ngang, chữ xuống dòng.
- Đổi `?v=` của tv.js/tv.css, thêm `tracnghiem.js?v=<N2TN.v>` vào index.html.

### 3. Phân việc (chạy song song khi được)
| Việc | Ai |
| --- | --- |
| Chốt luật nhiễu (mục 1), đặc tả, kiểm cuối, đẩy | **[Opus]** |
| Viết `build_tracnghiem.py` + giao diện `#tn` + kiểm thử `_kiem\test_tn.js` (1 phiên) | **[Codex gpt-6.2-sol, medium]** |
| Soát mẫu 4 × 75 câu: câu có 2 đáp án đúng, nghĩa sai, nhiễu quá lộ. Ghi đề xuất vào `tn_sua.json` | **[Haiku × 3]**, sau khi có ngân hàng câu |
| Đọc kết quả soát, sửa luật/ghi đè, build lại | **[Opus]** |

## File chính
- Mới: `d:\N2\_xu_ly_tuvung\build_tracnghiem.py`, `tn_sua.json`; `d:\N2\Tu vung N2\data\tracnghiem.js`; `Tu vung N2\_kiem\test_tn.js`.
- Sửa: `Tu vung N2\assets\tv.js` (thêm view, dùng lại `N2TVCORE`, `prefs`, `st`), `tv.css`, `index.html`; `_chung\HOP_DONG.md` mục 6 (định dạng `N2TN`, route `#tn`, khóa `n2tv:tn`).
- Workflow Pages không cần sửa (thư mục `Tu vung N2` đã được đăng).

## Kiểm tra
1. `py -I -X utf8 build_tracnghiem.py` tự kiểm đạt, in số câu mỗi loại (dự kiến ~4.600 / ~5.800 / ~5.200 / ~3.600).
2. Lấy 30 câu ngẫu nhiên mỗi loại, Opus đọc tay. Kèm kết quả soát của Haiku.
3. `node "Tu vung N2\_kiem\test_tv.js"`, `chup.js` (bảng quét cũ vẫn chạy) và `test_tn.js`:
   - Mỗi dạng làm 5 câu, câu sai làm từ chuyển đỏ.
   - Không lặp câu trong phiên.
   - 390px không cuộn ngang.
   - Chọn được chữ trong lựa chọn.
4. Opus xem ảnh chụp 390px, rồi commit + push. Chờ Pages đăng và kiểm link thật.
