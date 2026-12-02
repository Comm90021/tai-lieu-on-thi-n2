# Đề bài Codex 02/12/2026 (lượt 2) — trang "JLPT N2 - 32 đề web" (gpt-6.2-sol, medium)

Thư mục: `d:\N2\JLPT N2 - 32 đề web` (assets\app.js, doc.js, nghe.js, lam.js, hl.js, app.css, index.html). Hợp đồng: `d:\N2\_chung\HOP_DONG.md` — đọc trước, cập nhật sau. Giao diện tiếng Việt, điện thoại 390px: không cuộn ngang, chữ dài xuống dòng. Giữ các thay đổi đã có (lựa chọn `div role="button"`, `data-hl`, route `#/luyen`, `#/lamlai`, `#/sai`). Người dùng ghét phải lướt dài.

## Việc 1 — Luyện từng câu NGẪU NHIÊN trên cả 33 đề
Hiện `#/luyen` là bảng chọn từng đề (hàm `viewLuyenChon` trong app.js) — người dùng KHÔNG muốn vậy. Thay bằng:
- `#/luyen` = trang ngắn: chọn phần (chip/tab): **Tất cả đọc** · 文字・語彙 · 文法 · 読解 · **Nghe** (và với nghe: Tất cả · 問題1…5). Nút to "▶ Bắt đầu".
- Bấm bắt đầu → mở 1 câu NGẪU NHIÊN thuộc phần đó, lấy từ mọi đề thật (bỏ đề dự đoán `du-doan-*`). Đọc dùng màn luyện từng câu hiện có (`doc.viewPractice`, câu có bài đọc thì hiện bài đọc); nghe dùng màn luyện nghe hiện có (`nghe.viewPractice`). Chọn đáp án → hiện ngay đúng/sai + đáp án + giải thích (như hiện tại).
- Nút "Câu tiếp ›" trong chế độ ngẫu nhiên = bốc câu ngẫu nhiên KHÁC cùng phần (không lặp câu đã ra trong phiên cho tới khi hết). Thanh trên ghi "Ngẫu nhiên · <phần> · đã làm n · đúng k". Có "‹ Câu trước" quay lại câu vừa làm.
- Câu nghe ngẫu nhiên: tự phát audio như luyện nghe hiện tại là được.
- Khối "🎯 Luyện từng câu" ở trang chủ (app.js, class `home-luyen`) đổi thành các nút bắt đầu ngẫu nhiên: "🎲 Ngôn ngữ", "🎲 Đọc hiểu", "🎲 Nghe", "🎲 Trộn tất cả"; bỏ ô chọn đề. Nút 🎯 trên thanh đầu (index.html) giữ, trỏ `#/luyen`.
- Phải nạp dữ liệu đề lười (chỉ nạp đề chứa câu được bốc), không nạp cả 33 đề một lúc nếu tránh được: chỉ số câu lấy từ `data/index.js` / `data/nghe/index.js` nếu đủ; nếu thiếu thì nạp dần.
- Route gợi ý: `#/luyen/ngau-nhien/<phần>` rồi chuyển sang câu cụ thể kèm `?nn=<phần>`.

## Việc 2 — `#/sai`: 2 tab nhỏ thay vì 2 khối dài
- Đầu trang 2 tab: "Ngôn ngữ + Đọc hiểu (n)" | "Nghe (n)" (n = số câu). Chỉ hiện nội dung tab đang chọn; nhớ tab trong localStorage.
- Trong mỗi tab, mỗi câu sai là 1 thẻ GỌN: mặc định thu gọn còn 1 dòng (đề/stem rút gọn + đáp án đúng); bấm để mở xem đủ (lựa chọn, đáp án đúng, lựa chọn sai đã chọn, giải thích; nghe có nút "▶ Nghe" như hiện có — không tự phát). Có nút "Mở hết / Gấp hết".
- Có lọc nhanh theo phần (文字・語彙 / 文法 / 読解; nghe: 問題1…5) bằng chip — để không phải lướt.
- Nút "Luyện lại các câu sai" giữ.

## Việc 3 — Nút "✓ Đã hiểu"
- Mỗi thẻ câu sai (trong `#/sai`) và màn kết quả sau khi trả lời (luyện từng câu đọc, luyện nghe) có nút "✓ Đã hiểu".
- Bấm → thẻ mờ đi + gạch, nút đổi thành "↶ Bỏ đánh dấu" (bấm nhầm còn gỡ được). Khi RỜI trang `#/sai` (đổi route) hoặc mở lại trang sau, những câu đã đánh dấu bị XÓA khỏi danh sách câu sai (xóa cờ sai trong kho đáp án hiện có `n2de:ans:<qid>` / `n2nghe:ans:<itemId>` theo đúng cách module đang dùng để đánh dấu sai; không xóa lịch sử điểm). Ở màn luyện, bấm "Đã hiểu" thì câu đó không còn trong danh sách sai.
- Số đếm câu sai ở trang chủ (thẻ "❌ Câu đã sai") phải cập nhật theo.

## Kiểm thử bắt buộc
- `node d:\N2\_chung\kiem_web\check_site.js`, `test_lam.js`, `test_luyen_sai.js`, `test_anh_hl.js` (đặt biến môi trường `N2_EDGE_NO_SANDBOX=1`) đều đạt; sửa `test_anh_hl.js` phần "lối vào luyện từng câu" cho khớp giao diện mới (nó đang kiểm `.luyen-row` ≥ 32 và `#/luyen/n2-2019-07/dokkai`).
- Bổ sung vào `test_luyen_sai.js`: bắt đầu ngẫu nhiên đọc → làm 3 câu "Câu tiếp" ra 3 câu khác nhau, có thể khác đề; ngẫu nhiên nghe mở được câu nghe; `#/sai` có 2 tab, chỉ 1 tab hiện; đánh dấu "Đã hiểu" 1 câu → rời trang → quay lại thì câu đó mất và số đếm giảm 1; 390px không cuộn ngang.
- Đổi số phiên bản `?v=20261202b` trong index.html thành `?v=20261202c`.
- Cập nhật HOP_DONG.md. Không git commit. In tóm tắt: file sửa, route/khóa mới, kết quả kiểm thử.
