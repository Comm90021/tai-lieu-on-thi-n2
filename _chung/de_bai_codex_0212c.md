# Đề bài Codex 02/12/2026 (lượt 3) — SOÁT LOGIC điều hướng + câu sai, trang "JLPT N2 - 32 đề web" (gpt-6.2-astra, medium)

Thư mục `d:\N2\JLPT N2 - 32 đề web` (assets\app.js, core.js, doc.js, nghe.js, lam.js, hl.js, app.css, index.html). Hợp đồng `d:\N2\_chung\HOP_DONG.md`. Người dùng rất bực vì logic "lú": làm xong câu sai không biến mất; bấm quay lại thì nhảy về trang đề tháng chứ không về chỗ vừa đi ra. Giữ mọi tính năng hiện có.

## Luật A — Câu sai bị xóa ngay khi làm đúng 1 lần
- `applyAnswer` (nghe.js, dùng chung cho đọc qua `A.nghe.applyAnswer`): đang cần đúng 2 lần liên tiếp (`s >= 2`). Đổi: câu đang sai (`w`) mà trả lời ĐÚNG 1 lần → `w = false` ngay. Giữ `lastWrong` để xem lại.
- Mọi nơi trả lời được (luyện từng câu đọc, luyện nghe, ngẫu nhiên, luyện lại câu sai, nộp bài làm bài `#/lam`) đều theo luật này. Kiểm cả chỗ nộp bài lam.js ghi `ans:` có dùng cùng luật không (nếu ghi riêng thì đổi cho thống nhất).
- Sửa chữ hướng dẫn ở trang chủ ("Làm lại đúng 2 lần liên tiếp…") thành "Làm đúng 1 lần là tự bỏ khỏi danh sách".
- Khi đang luyện danh sách câu sai: trả lời đúng → hiện "✔ Đúng — đã bỏ khỏi danh sách câu sai"; "Câu tiếp ›" đi tới câu sai kế tiếp CÒN LẠI; hết câu → màn "🎉 Hết câu sai" + nút "‹ Về Câu đã sai" và "🏠 Trang chủ". Số đếm trên tab/trang chủ cập nhật.

## Luật B — "Quay lại" luôn về đúng nơi đã đi vào
- Router (app.js `route()`) ghi lại "trang danh sách" gần nhất mỗi khi vào: trang chủ `#/`, `#/sai` (kèm tab đang mở), `#/luyen`, `#/de/<id>/<phần>`, `#/ky/<id>` / `#/de/<id>/choukai`, `#/dang/...`, `#/sao`, `#/tim?...`, `#/boc`, `#/lam/<set>` (tổng quan), `#/lamlai/...`. Lưu sessionStorage.
- Mọi màn "con" (luyện từng câu đọc `#/luyen/<id>/<qid>`, luyện nghe `#/ky/<id>/m<n>/<no>`, xem lại, thi thật, …) có MỘT nút quay lại ở đầu trang, nhãn theo nơi đi vào: "‹ Câu đã sai", "‹ Chọn phần luyện", "‹ Kỳ 7/2019", "‹ 問題3 (theo dạng)", "‹ Đã đánh dấu", "‹ Tìm kiếm", "‹ Trang chủ"… và bấm thì về đúng trang đó (đúng tab, đúng chỗ cuộn nếu làm được). Mở link trực tiếp không có nguồn → về trang kỳ/đề của câu đó như hiện tại.
- Bỏ các nút quay lại cố định sai ngữ cảnh: nghe.js crumb luôn "← Kỳ …" (dòng ~316), doc.js "‹ Xem đề", nghe "Về kỳ" trong thẻ kết quả vòng, v.v. — thay bằng nút theo luật B. Nút "Câu trước/Câu tiếp" vẫn đi trong cùng danh sách đang luyện (sai / ngẫu nhiên / kỳ / dạng), không nhảy sang danh sách khác.
- Nút Back của trình duyệt/điện thoại cũng phải hợp lý: không dùng `location.replace` làm mất lịch sử ở chỗ người dùng cần quay lại; không tạo vòng lặp.

## Việc C — Soát toàn bộ luồng và báo cáo
Lập bảng (ghi vào `d:\N2\_chung\kiem_web\soat_luong.md`): mỗi điểm vào (trang chủ: 4 nút 🎲, Làm bài, Bốc đề, thẻ đề, Học theo dạng, Câu đã sai, Đã đánh dấu, tìm kiếm; thanh trên: 🎯 ✍️ ⭐ ❌) → màn con → làm 1 câu (đúng/sai) → Câu tiếp → Quay lại → về đâu. Sửa mọi chỗ trái luật A/B hoặc rối (nút chết, nút trùng, về nhầm trang, số đếm không cập nhật). Ghi rõ đã sửa gì.

## Kiểm thử bắt buộc (đặt `N2_EDGE_NO_SANDBOX=1`)
- `node d:\N2\_chung\kiem_web\check_site.js`, `test_lam.js`, `test_luyen_sai.js`, `test_anh_hl.js` đạt (sửa test cũ nếu nó kiểm luật 2 lần).
- Thêm `d:\N2\_chung\kiem_web\test_luong.js` (CDP, tab `type==='page'`, 390px): (1) tạo 2 câu sai đọc + 2 câu sai nghe → `#/sai` đếm 2/2 → luyện lại, trả lời đúng câu 1 → số đếm còn 1 → câu tiếp → đúng → màn "Hết câu sai" → quay lại `#/sai` hiện 0; (2) từ `#/sai` tab Nghe mở 1 câu → nút quay lại về `#/sai` tab Nghe (không về trang kỳ); (3) từ 🎲 ngẫu nhiên → quay lại về `#/luyen`/trang chủ đúng nơi vào; (4) từ trang kỳ → câu → quay lại về trang kỳ; (5) từ Học theo dạng → câu → quay lại về dạng đó; (6) không cuộn ngang.
- Đổi `?v=` trong index.html thành `20261202d`. Cập nhật HOP_DONG.md. Không git commit. In tóm tắt + đường dẫn soat_luong.md.
