# Soát luồng JLPT N2 · 32 đề web

Ngày 02/12/2026 · Bản giao diện `20261202d`

## Đường đi và đích quay về

| Điểm vào | Màn con và thao tác | Sau một câu / Câu tiếp | Nút ‹ đưa về |
|---|---|---|---|
| Trang chủ · 🎲 Ngôn ngữ | Luyện một câu 文字・語彙 hoặc 文法 | Ghi đáp án, bốc tiếp trong hai phần này | Trang chủ |
| Trang chủ · 🎲 Đọc hiểu | Luyện với bài đọc đi kèm | Bốc tiếp trong 読解 | Trang chủ |
| Trang chủ · 🎲 Nghe | Nghe rồi chọn phương án | Bốc tiếp câu nghe | Trang chủ |
| Trang chủ · 🎲 Trộn tất cả | Luyện một câu đọc hoặc nghe | Bốc tiếp trong hai kho, giữ điểm của cùng phiên | Trang chủ |
| Thanh trên · 🎯 | Chọn phần luyện → Bắt đầu | Câu trước/tiếp theo lịch phiên, gồm cả từng 問題 nghe | Chọn phần luyện, giữ lựa chọn |
| Trang chủ · Làm nguyên đề này hoặc ✍ Làm đề trên thẻ kỳ | Tổng quan bộ đề → chọn phần đọc/nghe → làm → nộp | Chọn câu kế trên phiếu. Khi nộp, cập nhật những câu đã chọn và mở kết quả | Từ bài hoặc kết quả về tổng quan. Từ tổng quan về trang chủ |
| Trang chủ · Bốc đề hoặc thanh trên · ✍️ | Bốc đề mới → Bắt đầu làm → tổng quan → làm một phần | Làm và nộp như đề thật. Lịch sử bốc giữ mã bộ | Từ phần thi về tổng quan, từ tổng quan về Bốc đề |
| Trang chủ · Thẻ đề đọc | Chọn kỳ và phần → bấm số câu hoặc Luyện từng câu | Câu trước/tiếp trong kỳ | Đúng trang kỳ và phần đã mở |
| Trang chủ · Thẻ đề nghe | Tab 聴解 → ô câu hoặc Tiếp tục vòng | Câu trước/tiếp theo thứ tự kỳ. Lần chọn đầu vẫn tính điểm vòng | Đúng tab nghe của kỳ, kể cả khi mở qua `#/ky/<id>` |
| Trang kỳ · Nghe liền như thi thật | Thi liên tục → chọn trên phiếu → nộp | Phát tiếp theo danh sách bài nghe. Nộp một lần, mở kết quả | Trang kỳ đã mở bài thi |
| Trang chủ · Học theo dạng đọc | Dạng → số câu | Câu trước/tiếp cùng dạng qua các kỳ | Đúng dạng đọc |
| Trang chủ · Học theo dạng nghe | 問題 → một câu, 10 câu ngẫu nhiên hoặc các câu chưa làm | Câu trước/tiếp theo danh sách đã chọn | Đúng 問題 nghe |
| Học theo dạng · Làm 1 問題 ngẫu nhiên dạng này | Tổng quan bộ có một 問題 → làm phần tương ứng | Làm các câu của 問題 đã bốc trên phiếu | Từ phần thi về tổng quan, từ tổng quan về dạng |
| Trang chủ · Câu đã sai hoặc thanh trên · ❌ | Chọn tab, lọc rồi Luyện lại các câu sai hoặc mở thẻ → Luyện câu này | Sai vẫn còn trong phiên. Đúng thì bỏ ngay. Câu tiếp bỏ qua câu đã sửa. Đúng câu cuối mở 🎉 Hết câu sai | Câu đã sai, đúng tab và bộ lọc. Màn hoàn tất có thêm 🏠 Trang chủ |
| Đã đánh dấu · ⭐ trên thanh trên | Chọn kết quả → xem câu trong đề → luyện | Câu trước/tiếp theo các câu đã đánh dấu trong danh sách | Đã đánh dấu |
| Ô tìm kiếm trên thanh trên | Gửi từ khóa → chọn kết quả → xem câu trong đề → luyện | Câu trước/tiếp theo các kết quả đang hiển thị | Tìm kiếm với nguyên từ khóa |
| Xem lại từ kết quả gần đây trên trang chủ, Bốc đề hoặc tổng quan | Mở lần nộp → xem tất cả hoặc lọc câu sai → mở câu gốc | Xem lời giải giữ nguyên điểm. Khi luyện riêng, lựa chọn mới cập nhật lịch sử câu | Từ câu gốc về lần nộp. Từ lần nộp về nơi đã mở |
| Link câu mở trực tiếp trong tab mới | Luyện một câu đọc hoặc nghe | Câu trước/tiếp theo kỳ | Trang đề/phần đọc hoặc kỳ nghe tương ứng |

## Những chỗ đã sửa

- Một lần đúng xóa cờ sai ở cả hai kho. Lịch sử vẫn giữ phương án sai gần nhất, kể cả bản ghi cũ chỉ có `sel`. Bài nộp chỉ ghi các câu có lựa chọn.
- Hai tab câu sai dùng cùng cách duyệt. Số còn lại lấy từ cờ sai thực tế trong nhóm đã lọc. Nếu câu đầu vẫn sai, đến cuối danh sách có thể quay lại câu đó. Về tab và trang chủ sẽ thấy số mới.
- Router giữ nguồn và vị trí cuộn theo từng mục lịch sử. Nút ‹ dùng lại mục lịch sử nguồn. Back/Forward của trình duyệt vẫn đi từng trang. Hai địa chỉ trang kỳ nghe đều mở được.
- Bỏ nút “Về kỳ” trùng ở kết quả vòng, thay các đường ‹ cố định trên câu và bài thi. Mở trực tiếp một câu nghe từ trang dạng cũng tạo đúng danh sách cho câu tiếp. Trên kết quả tìm kiếm có số câu, nút luyện bắt đầu ngay ở câu đó.
- Sau khi nộp, địa chỉ kết quả xác định đúng lần nộp. Mở câu từ kết quả rồi quay lại vẫn xem được kết quả đó. Các lần làm cũ thiếu đáp án chi tiết tiếp tục hiện điểm.

## Kiểm chứng

Chạy Node với `N2_EDGE_NO_SANDBOX=1`. Các bài CDP dùng Edge mở trang qua `file://`.

| Script | Phạm vi |
|---|---|
| `test_luong.js` | Tab CDP loại page ở 390px. Tạo bốn câu sai bằng cách chọn trên giao diện, kiểm hai tab từ 2 xuống 0, thông báo, số trang chủ, kỳ, dạng, ngẫu nhiên, tìm kiếm, đánh dấu, Back/Forward, nộp bài và chiều rộng |
| `test_luyen_sai.js` | Lịch câu ngẫu nhiên, ghi/lọc/mở lại kết quả đề thật và đề bốc, bài đọc, hai tab sai, bộ lọc, đánh dấu đã hiểu và hoàn tác |
| `check_site.js` | 18 route, gồm bản in đọc/nghe, kiểm tra DOM và ảnh chụp màn hình |
| `test_lam.js` | 1.000 bộ bốc, mã hóa/giải mã, bốc lại và chấm điểm |
| `test_anh_hl.js` | Ảnh phương án, tô sáng, cảm ứng và bố cục 390px |
| `test_nghe_vong.js` | Điểm vòng nghe và quy đổi /60 |
