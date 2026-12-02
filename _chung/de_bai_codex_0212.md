# Đề bài Codex 02/12/2026 — trang "JLPT N2 - 32 đề web" (gpt-6.2-astra, medium)

Thư mục web: `d:\N2\JLPT N2 - 32 đề web` (index.html, assets\core.js, doc.js, nghe.js, lam.js, app.js, hl.js, app.css). Hợp đồng dữ liệu/route: `d:\N2\_chung\HOP_DONG.md` — đọc trước, cập nhật sau khi làm. Dữ liệu đọc `data\*.js` (`window.N2DATA`), nghe `data\nghe\*.js` (`window.N2NGHE`). localStorage giữ tiền tố cũ `n2de:` / `n2nghe:`. Giao diện tiếng Việt, ưu tiên điện thoại 390px: KHÔNG cuộn ngang, chữ dài xuống dòng, không ellipsis.

Lưu ý: các file vừa được sửa hôm nay (lựa chọn là `div role="button"`, thuộc tính `data-hl` cho tô sáng, `assets/hl.js`). Giữ nguyên các thay đổi đó, không đổi lại thành `<button>`.

## Việc 1 — Xem lại bài các lần thi trước
Hiện làm bài (`#/lam/...`) nộp xong mới xem lại được ngay lúc đó; các lần trước chỉ còn điểm. Cần:
- Khi nộp bài (cả đọc lẫn nghe, cả đề thật lẫn bốc đề), lưu đủ để dựng lại: mã bộ đề, phần, thời điểm, điểm, và lựa chọn từng câu (picks). Giới hạn ~30 lần gần nhất để không phình localStorage.
- Danh sách các lần trước (chỗ đang hiện "kết quả gần đây" ở trang chủ / trang bốc đề) — mỗi dòng có nút "Xem lại" mở lại màn xem lại y như ngay sau khi nộp (đúng/sai từng câu, đáp án đúng, giải thích nếu có), có lọc "Chỉ câu sai". Route gợi ý `#/lamlai/<khóa lần thi>`.
- Lần thi cũ đã lưu trước hôm nay không có picks thì ghi "không có dữ liệu chi tiết".

## Việc 2 — Chế độ luyện từng câu cho Ngôn ngữ + Đọc hiểu
Giống luyện nghe: hiện 1 câu (kèm bài đọc nếu câu thuộc bài đọc), bấm chọn → hiện ngay đúng/sai, đáp án đúng, giải thích (dùng các trường giải thích/dịch đã có trong dữ liệu đọc, xem doc.js đang hiện gì ở chế độ xem đề), nút "Câu tiếp ›" / "‹ Câu trước", "Làm lại câu này". Vào được từ: trang đề (`#/de/<id>/...`) nút "Luyện từng câu", và chọn câu bất kỳ (bấm vào số câu). Lưu kết quả vào cùng kho câu sai của phần đọc đang dùng cho `#/sai` (đúng/sai, số lần). Route gợi ý `#/luyen/<id>/<qid>`.

## Việc 3 — Trang "Mục đã sai" (`#/sai`)
- Tách 2 phần riêng: "Ngôn ngữ + Đọc hiểu" và "Nghe" (tab hoặc 2 khối có tiêu đề).
- Vào là thấy LUÔN đáp án: mỗi câu sai hiện đề, các lựa chọn, đánh dấu đáp án đúng + lựa chọn đã chọn sai (nếu có lưu), giải thích; không phải bấm mở.
- Phần nghe: hiện câu hỏi, lựa chọn, đáp án đúng, script/giải thích như trên — nhưng KHÔNG tự phát audio; mỗi câu có nút "▶ Nghe" riêng, bấm mới tải/phát audio câu đó (dùng N2Player hoặc thẻ audio, chỉ 1 câu phát một lúc).
- Có nút "Luyện lại các câu sai" dẫn vào chế độ luyện từng câu (đọc) / luyện nghe hiện có.

## Kiểm thử bắt buộc
- `node d:\N2\_chung\kiem_web\check_site.js` và `node d:\N2\_chung\kiem_web\test_lam.js` phải đạt.
- Thêm `d:\N2\_chung\kiem_web\test_luyen_sai.js` (theo mẫu CDP trong check_site.js, chọn tab có `type === 'page'`): nộp 1 bài → lưu → mở lại xem lại từ danh sách; luyện từng câu: chọn sai → hiện đáp án + giải thích → câu tiếp; `#/sai` có 2 phần, hiện đáp án, không có thẻ audio nào đang phát khi mở trang; đo `scrollWidth === 390` trên điện thoại.
- Cập nhật `_chung\HOP_DONG.md` (route + khóa localStorage mới). Không git commit.
- Cuối cùng in tóm tắt: file đã sửa, route/khóa mới, kết quả các lệnh kiểm thử.
