# Soát câu trắc nghiệm từ vựng JLPT N2

File mẫu `d:\N2\_xu_ly_tuvung\soat\haiku_<loại>.md`. Mỗi câu bắt đầu bằng `## <khóa>`, có "Từ hỏi", "ĐÁP ÁN", 3 "nhiễu". Loại:
- `doc` (Cách đọc): chọn cách đọc đúng của từ. Nhiễu tốt = cách đọc SAI nhưng trông hợp lý (sai trường âm, dấu ゛, っ, ゃゅょ…).
- `nghia`: chọn nghĩa tiếng Việt đúng.
- `dong` (Đồng nghĩa): chọn từ gần nghĩa nhất với từ hỏi.
- `trai` (Trái nghĩa): chọn từ trái nghĩa với từ hỏi.

Với MỖI câu, chỉ báo khi có LỖI THẬT:
- `hai_dap_an`: một nhiễu cũng đúng (cũng là cách đọc chấp nhận được / cũng đúng nghĩa / cũng là đồng nghĩa / cũng là trái nghĩa).
- `dap_an_sai`: ĐÁP ÁN không đúng (đọc sai, nghĩa sai, không phải đồng/trái nghĩa).
- `nhieu_vo_ly`: nhiễu không phải tiếng Nhật thật / kana sai luật đến mức nhìn là loại (chỉ với `doc`).
- `du_lieu_hong`: từ hỏi/nghĩa bị lỗi dữ liệu (có trợ từ thừa như がひきとめる, chữ lạ…).
Câu không lỗi thì KHÔNG ghi.

Ghi kết quả bằng Write ra `d:\N2\_xu_ly_tuvung\soat\ket_qua_<loại>.json`: mảng JSON
`[{"k": "<khóa sau ##>", "loi": "<một trong 4 mã>", "ghi": "<giải thích ngắn tiếng Việt>", "nhieu_loi": "<chữ của nhiễu bị lỗi nếu có>"}]`.
Không sửa file nào khác. Cuối cùng báo: tổng số câu đã xem, số lỗi theo từng mã.
