# Việc: quyết định nối dòng bài đọc tiếng Nhật

Mỗi file `d:\N2\_xu_ly_v2\build\noi_dong\ung_vien\<eid>.json` là mảng các mục `{"k": "...", "truoc": "<đoạn trước>", "sau": "<đoạn sau>"}`.
Bài đọc đề JLPT bị chép từ PDF nên nhiều chỗ xuống dòng giữa câu. Với MỖI mục, quyết định:
- `"noi"` — `sau` là phần tiếp của CÙNG một câu/đoạn với `truoc` (truoc bị cắt giữa chừng: kết thúc bằng trợ từ, giữa từ, giữa câu; sau bắt đầu bằng phần còn lại như 「まり、」「あります。」「ろう」…). Ví dụ: truoc="…どの型になるかが決まります。つ" sau="まり、…" → noi.
- `"giu"` — đây là xuống dòng thật: tiêu đề, dòng ngày tháng, tên người/công ty, 拝啓/敬具, mục trong thư/thông báo/bảng/danh sách, chú thích (注), dòng "下の文章は…です" giới thiệu, chỗ chuyển sang đoạn văn mới với ý mới, dòng số (1)(2), dòng chỉ có chỗ trống (（50）) đứng riêng mà sau là mục khác.
- Phân vân → `"giu"`.

Ghi kết quả ra `d:\N2\_xu_ly_v2\build\noi_dong\quyet_dinh\<eid>.json`: MỘT object JSON `{"<k>": "noi"|"giu", ...}` có đủ mọi `k` của file ứng viên, không thiếu, không thêm khóa lạ. Dùng công cụ Write để ghi (UTF-8). Không sửa file nào khác.
Làm xong mỗi file, kiểm bằng lệnh:
`py -I -X utf8 -c "import json,sys;u=json.load(open(r'd:\N2\_xu_ly_v2\build\noi_dong\ung_vien\EID.json',encoding='utf8'));q=json.load(open(r'd:\N2\_xu_ly_v2\build\noi_dong\quyet_dinh\EID.json',encoding='utf8'));ks={c['k'] for c in u};print(ks==set(q), set(q.values()))"` (thay EID) — phải in `True {'noi', 'giu'}` hoặc tập con.
Cuối cùng báo: mỗi file bao nhiêu noi / giu.
