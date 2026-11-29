# Tài liệu ôn thi JLPT N2

Bộ tài liệu tự ôn JLPT N2: 32 kỳ đề (7/2010 → 7/2026) phần Đọc và Nghe, có giải thích tiếng Việt, chế độ làm bài có giờ và bốc đề ngẫu nhiên. Tất cả là trang HTML tĩnh, **chạy offline**: tải về rồi mở `index.html` bằng trình duyệt, không cần cài gì.

## Cách dùng

1. Tải repo về: nút **Code → Download ZIP**, hoặc `git clone`.
2. Mở `index.html` ở thư mục gốc → chọn phần muốn học.
3. Tiến độ (câu đã đọc, câu sai, kết quả làm bài) lưu trong trình duyệt của bạn.

## Các phần

| Thư mục | Nội dung |
|---|---|
| [`JLPT N2 - 32 đề web/`](<JLPT N2 - 32 đề web/>) | **Trang chính.** 文字・語彙・文法・読解: câu hỏi, đáp án, giải thích từng phương án, dịch, tìm kiếm. 聴解: nghe từng câu, script + dịch + giải thích, nghe liền như thi thật. **Làm bài**: 105 phút đọc + 聴解, chấm điểm ước tính /180. **Bốc đề**: mỗi 問題 lấy ngẫu nhiên từ một kỳ khác, cùng dạng. |
| [`Tu vung N2/`](<Tu vung N2/>) | Ôn từ vựng kiểu quét bảng/lưới (không flashcard): 4 sách Mimikara N2, Tango 2500 N2, Tango 3000 N1, Mimikara N1 gộp trùng; đánh dấu từ chưa thuộc theo khối, che cột theo dạng 問題, trượt tự động, đánh dấu từ đã ra trong 32 đề. Nguồn `.md` ở `tu vung/`, dựng bằng `_xu_ly_tuvung/build_tuvung.py`. |
| [`Du doan N2/`](<Du doan N2/>) | Quy luật ra đề rút từ 32 kỳ, đề dự đoán kỳ 12/2026, báo cáo kiểm chứng. |
| [`Meo khoanh N2/`](<Meo khoanh N2/>) | Thống kê vị trí đáp án: nên khoanh gì khi không biết. |
| [`Sach kaiwa v2/`](<Sach kaiwa v2/>) | 48 bài hội thoại có audio. |
| [`Tai lieu cu/`](<Tai lieu cu/>) | Bản docx/md/xlsx làm trước đó (32 đề giải chi tiết dạng Word, bảng thống kê). |

Thư mục bắt đầu bằng `_` là công cụ dựng tài liệu (Python/Node), không cần cho việc học:
`_xu_ly_v2` (dữ liệu phần đọc), `_xu_ly_tuvung` (chuyển 4 bảng từ vựng .md → dữ liệu web), `_xu_ly_nghe` (cắt audio, script, dịch phần nghe; `raw/` là file gốc từng kỳ), `_du_doan` (phân tích quy luật), `_thong_ke` (thống kê đáp án), `_chung` (giao diện dùng chung, hợp đồng dữ liệu, kiểm thử trang), `_cong_cu` (whisper.cpp; model `ggml-small.bin` không kèm vì quá 100 MB — tải tại huggingface.co/ggerganov/whisper.cpp).

## Lưu ý

- Điểm khi làm bài là **ước tính theo tỉ lệ đúng**, không phải điểm thang IRT của kỳ thi thật.
- Phần giải thích, dịch do máy hỗ trợ soạn rồi kiểm lại; có thể còn sót lỗi — lấy đề và audio làm chuẩn.
- Đề thi JLPT thuộc bản quyền của đơn vị tổ chức kỳ thi (Japan Foundation, JEES). Repo này chỉ phục vụ ôn tập cá nhân, phi thương mại.
