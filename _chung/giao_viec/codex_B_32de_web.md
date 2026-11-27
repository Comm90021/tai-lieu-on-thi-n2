Bạn là thợ code B (Codex). Làm việc tự chủ tới khi xong, KHÔNG hỏi lại; gặp chỗ mơ hồ thì tự chọn phương án hợp lý và ghi vào báo cáo. Cuối cùng in báo cáo ≤ 60 dòng.

# Nhiệm vụ: trang web tĩnh "JLPT N2 - 32 đề" (thay docx 2.000 trang)
Người dùng thi JLPT N2 ngày 06/12/2026, cần xong nhanh, đẹp, dễ đọc. Người dùng chỉ ĐỌC lời giải, không làm bài. Bản docx cũ bị chê trình bày xấu và đọc ngợp.

Máy Windows, PowerShell 5.1 (KHÔNG có `&&`, dùng `;`). Python 3.14: chạy `py -I -X utf8 <file.py>`; viết script ra file. Node v24 có sẵn. Trang không dùng thư viện/CDN ngoài (chạy offline qua `file://`).

Có thể đã có file làm dở của thợ trước trong vùng của bạn (render_web.py, thư mục trang) — xem qua, dùng lại nếu tốt, không thì ghi đè.

## Đọc trước (bắt buộc)
1. `d:\N2\_chung\HOP_DONG.md` — hợp đồng chung (thư mục, quyền ghi, dữ liệu `.js` không fetch, định tuyến hash, localStorage `n2de:`, in PDF). Tuân thủ tuyệt đối.
2. `d:\N2\_chung\base.css` — token màu/chữ + lớp dùng chung. Dùng biến CSS, không viết mã màu cứng. Không sửa file này; thiếu gì viết trong `app.css`.
3. Dữ liệu: `d:\N2\_xu_ly_v2\build\final\*.json` (32 file `n2-2010-07` … `n2-2026-07`, tổng 2347 câu). Cấu trúc: top `id, y, m, title, sections[], passages{}`; `sections[]`: `key` (moji/bunpou/dokkai), `label`, `mondai[]`; `mondai[]`: `n, kind, ja, instr, qs[]`; `qs[]`: `no, cau_hoi, phuong_an[], dap_an`, tùy chọn `vi, exp_web, passage, ghi_nho, thu_tu, cau_dung, can_cu, nghi_van`; `phuong_an[]`: `so, text, nghia, nghia_nguon, dung, ly_do`. Mở 1 file mẫu và `d:\N2\_xu_ly_v2\scripts\render.py` (bộ xuất md/docx hiện có) để hiểu cách hiển thị các trường đặc biệt (★ sắp xếp câu `thu_tu`/`cau_dung`, `can_cu` của đọc hiểu, gạch chân `<u>`, khoảng trống, passages).
4. `d:\N2\_xu_ly_v2\build\gemini\star_mismatch.tsv` — 9 câu ★ đề cũ in sai ô; hiển thị đúng và ghi chú cho người đọc.

## Quyền ghi (chỉ ở đây)
- `d:\N2\_xu_ly_v2\scripts\render_web.py`, `d:\N2\_xu_ly_v2\scripts\check_web.js`
- `d:\N2\JLPT N2 - 32 đề web\` (toàn bộ trang)
- `d:\N2\_chung\xuat_pdf.ps1`
- Nháp: `d:\N2\_xu_ly_v2\build\web_tmp\`
KHÔNG sửa `build\final\*.json` — sửa lỗi dữ liệu trong `render_web.py` (bảng thay thế có ghi chú).

## Sản phẩm
`py -I -X utf8 d:\N2\_xu_ly_v2\scripts\render_web.py` sinh:
```
d:\N2\JLPT N2 - 32 đề web\index.html
  assets\base.css (chép từ _chung), assets\app.js, assets\app.css
  data\index.js         (danh sách đề, số câu theo phần, danh sách dạng bài, chỉ mục tìm kiếm gọn)
  data\n2-YYYY-MM.js     (mỗi đề 1 file; bỏ trường không hiển thị như nghia_nguon cho nhẹ)
```

### Tính năng
- **Trang chủ**: lưới 32 đề (mới nhất trước): kỳ, số câu, tiến độ đã đọc (%); khu "Học theo dạng bài"; đếm ngược tới 06/12/2026.
- **Theo đề** `#/de/<id>/<section>`: thẻ phần 文字・語彙 / 文法 / 読解; thanh bên liệt kê mondai (tên Nhật + tên Việt + số câu) để nhảy nhanh.
- **Theo dạng** `#/dang/<khóa>`: gom mọi câu cùng dạng (vd. 漢字読み) qua 32 đề, nhóm theo đề, đề mới trước. Chuẩn hóa tên dạng giữa các năm (dạng đề đổi theo thời gian — kiểm tra `kind`/`ja` thực tế, lập bảng ánh xạ).
- **Thẻ câu hỏi** (gọn):
  - Số câu + câu hỏi (`.ja`, giữ gạch chân/khoảng trống) + `vi` nhỏ nhạt (nút ẩn/hiện dịch toàn trang).
  - 4 phương án lưới 2×2 (1 cột trên điện thoại); phương án đúng nền `--ok-soft` + ✓; nghĩa ngắn `nghia` nhỏ bên dưới.
  - Gấp mặc định (`details.fold`): "Vì sao" (lý do phương án đúng trước, rồi lý do loại từng phương án sai), "Ghi nhớ" (`ghi_nho`), "Lời giải của web" (`exp_web`). Câu ★ hiện thứ tự đúng.
  - Thanh công cụ: Mở hết / Gấp hết; Ẩn/hiện dịch; ⭐ đánh dấu câu (localStorage); tự đánh dấu "đã đọc" khi cuộn qua câu (IntersectionObserver), key `n2de:read:<qid>`.
- **Đọc hiểu**: màn ≥ 1100px: bài đọc cột trái dính (sticky, cuộn riêng), câu hỏi cột phải; điện thoại: bài đọc trên (gấp được), câu hỏi dưới. Tô `mark` câu `can_cu` trong bài đọc nếu khớp được.
- **Tìm kiếm** `#/tim?q=`: trong câu hỏi, phương án, bản dịch (Nhật hoặc Việt) bằng chỉ mục gọn trong `index.js` (không tải 32 file); kết quả có `<mark>`, bấm tới đúng câu (cuộn + nháy sáng).
- **Đã đánh dấu** `#/sao`.
- Nút sáng/tối (theo hợp đồng). `<title>`: "JLPT N2 · 32 đề".
- **In/PDF**: `?print=1#/de/<id>` hiện toàn bộ 1 đề (cả 3 phần), mở hết `details`, ẩn điều khiển, ngắt trang trước mỗi phần. `xuat_pdf.ps1`: `.\xuat_pdf.ps1 -Trang "<thư mục trang>" -Hash "#/de/n2-2026-07" -Out "<file.pdf>"` và chế độ `-TatCa` (32 file vào `<Trang>\pdf\`); Edge headless như hợp đồng, thêm `--virtual-time-budget=8000`. Viết tham số chung để trang nghe dùng lại.

### Sửa lỗi dữ liệu đã biết (trong render_web.py, có bảng ghi chú)
- OCR câu đề gốc: `パンコン` → `パソコン`, `人れ` → `入れ` (kiểm tra ngữ cảnh từng chỗ, in danh sách chỗ đã thay). Quét thêm lỗi OCR phổ biến (khoảng trắng thừa giữa chữ Nhật, `ー`/`一`, `力`/`カ`, `口`/`ロ`, `夕`/`タ`, `二`/`ニ` trong katakana) — chỉ sửa khi chắc chắn, liệt kê trong báo cáo.

### Chất lượng giao diện
Đẹp, thoáng như một app học tốt: chữ Nhật lớn (`.ja`), dòng thoáng, ít viền, chỉ dùng biến màu. Hiệu năng: chỉ tải file đề đang xem; dựng DOM theo mondai.

## Kiểm tra trước khi báo cáo
1. render_web.py in tổng câu = **2347** và từng đề khớp `build\final`.
2. `node d:\N2\_xu_ly_v2\scripts\check_web.js`: dùng `vm` nạp `index.js` + từng `n2-*.js` với `window={}` để chắc không lỗi cú pháp và số câu đúng.
3. Kiểm tra trang chạy thật bằng Edge headless:
   - `--dump-dom` để xem DOM sau khi JS chạy (có nội dung câu hỏi, không có lỗi): `& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless --disable-gpu --virtual-time-budget=6000 --dump-dom "file:///d:/N2/JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/de/n2-2026-07/moji"`
   - Chụp ảnh `--screenshot="<png>" --window-size=1366,900` (và 390,844 cho điện thoại) cho: trang chủ, 1 đề phần moji, phần dokkai, trang dạng bài, tìm kiếm. Lưu ở `d:\N2\_xu_ly_v2\build\web_tmp\`. Nếu xem được ảnh thì xem và chỉnh giao diện.
4. Xuất thử PDF 1 đề bằng `xuat_pdf.ps1`, kiểm tra file tồn tại và số trang hợp lý.

## Báo cáo cuối
File đã tạo; cách chạy lại; số câu; bảng ánh xạ dạng bài; lỗi dữ liệu đã sửa; đường dẫn ảnh chụp; điều chưa làm được.
