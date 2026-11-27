# Tài liệu ôn JLPT N2

Excel tổng hợp từ kho Super Shiken. Hai bản đọc hiểu lấy bài và lời chữa đã được đăng trong bản phát hành GitHub của NihongoN2.

| File | Dùng để |
| --- | --- |
| [Thống kê Excel](<JLPT N2 - Thong ke 32 ky thi.xlsx>) | Tra tần suất từ vựng, hình thức đáp án ngữ pháp, số câu theo kỳ và cách luyện nghe. |
| [Bài đọc hiểu Word](<JLPT N2 - Bài đọc hiểu NihongoN2 v2.docx>) | Đọc tiếng Nhật, đối chiếu bản dịch, làm câu hỏi và xem lời chữa từ bản phát hành GitHub. |
| [Bài đọc hiểu Markdown](<JLPT N2 - Bài đọc hiểu NihongoN2 v2.md>) | Tìm kiếm và đọc cùng bộ bài bằng trình soạn thảo Markdown. |

## Phương pháp thống kê

- Nguồn gồm 32 bộ làm trực tuyến mà Super Shiken gắn nhãn từ 07/2010 đến 07/2026, tổng cộng **2.347 câu**. Kho này vắng nhãn 07/2020. Phiên 07/2023 có 71 câu trong dữ liệu chấm, trong khi danh mục ghi 69.
- 994 câu chữ và từ vựng cho **824 mục khác nhau**. Mỗi câu đóng góp một mục tiêu là từ gạch chân, từ trên đầu bài hoặc phương án đúng, tùy dạng. Mục tiêu có thể là tiền tố hoặc hậu tố.
- 692 câu ngữ pháp gồm 532 câu ngữ pháp câu và ngữ pháp đoạn văn, cho **487 hình thức đáp án khác nhau**. 160 câu sắp xếp được đếm vào tổng số câu. Lựa chọn ở ô sao chỉ là một mảnh của cấu trúc nên nằm ngoài thống kê hình thức ngữ pháp.
- Phép đếm chuẩn hóa Unicode NFKC, bỏ thẻ và khoảng trắng, giữ các cách viết và biến thể chia. Phân biệt số lượt xuất hiện và số bộ có mặt. 661 câu đọc hiểu được tính vào quy mô. Từ trong bài đọc, các phương án nhiễu và lời thoại nghe nằm ngoài phép đếm.
- Tab **Kỳ thi** cho thấy độ phủ, tab **Chi tiết** truy vết từng lượt theo kỳ và số câu. Dùng tab **Từ vựng** và **Ngữ pháp** để lọc theo năm. Tần suất mô tả kho Super Shiken. Chưa xác minh các bộ này trùng nguyên văn đề thi thật hoặc do JLPT phát hành. [Super Shiken](https://www.superhonki.com/shiken/) · [FAQ về đề các kỳ trước](https://www.jlpt.jp/e/faq/index.html)

Tab **Nghe hiểu** hướng dẫn luyện theo năm dạng và dùng audio mẫu chính thức. Kho 32 bộ đang xét không có câu nghe để tính tần suất theo kỳ. Hinxutanoshii được dùng để tham khảo cách gom nội dung. Tần suất trong Excel được tính trực tiếp từ dữ liệu Super Shiken. [Bài mẫu và audio JLPT](https://www.jlpt.jp/e/samples/sample09.html) · [Hinxutanoshii](https://hinxutanoshii.com/category/jlpt/n2/)

## Nguồn GitHub và phạm vi bài chữa

Bản phát hành **v2.0** có tệp `NihongoN2_v2.zip`. Bên trong, `NihongoN2_v2/data/noi_dung.db` chứa **200 bài đọc N2 có câu hỏi** và **8 đoạn văn mẫu N2**. Mỗi bài trong nhóm 200 có ba câu, tổng cộng **600 câu**. Cả 600 đều có đáp án và lời chữa trong nguồn. Một số lời chữa giải thích cả phương án nhiễu, số khác tập trung vào căn cứ chọn đáp án. Tám đoạn văn mẫu có nội dung và bản dịch. [Bản phát hành v2.0](https://github.com/Comm90021/nihongo-n2/releases/tag/v2.0)

Các bảng `exam`, `question`, `listening_set` và `listening_item` đều có 0 dòng. Hai file xuất GitHub là bộ đọc hiểu. Hai file tra đáp án 32 bộ Super Shiken từ lần trước vẫn là bản tra cứu rút gọn. Phần đề bài đầy đủ của 32 bộ đó chưa được đưa vào V2.

## Kiểm tra lại khi cập nhật

1. Lấy danh mục Super Shiken ở `shiken/data/index.json`. Lọc `level = n2`, bỏ mục chỉ dẫn tải PDF (`dl`) và ngân hàng luyện riêng (`bt`). Duyệt `sections → mondai → qs` trong JSON mỗi bộ để lấy số câu và đáp án.
2. Đối chiếu tổng số bộ và số câu ở **Kỳ thi** với số lượt ở **Chi tiết** và các bảng tổng hợp. Nếu đổi cách đếm, ghi rõ tiêu chí mới ở tab **Hướng dẫn**.
3. Mở cơ sở dữ liệu của bản phát hành GitHub ở chế độ chỉ đọc. Lọc `article.level = 'N2'`, nối `article_question.article_id` với `article.id`. Theo thứ tự `article.ord` và `article_question.no`. Trường `options` là mảng JSON. Đáp án đánh số từ 1.
4. Đối chiếu số bài, bản dịch, số câu, thứ tự lựa chọn, đáp án và lời chữa giữa SQLite với hai bản xuất. Kiểm tra lại các bảng đề và bài nghe khi đổi phiên bản phát hành.
