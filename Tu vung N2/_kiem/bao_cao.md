# Báo cáo kiểm thử trang Từ vựng N2

## File đã tạo

- `index.html` — trang ôn và tra cứu, dùng được với `file://`.
- `assets/tv.css` — bố cục Bảng/Lưới, ngăn cài đặt, chủ đề và bản in.
- `assets/tv.js` — luồng học, lưu tiến độ, `window.N2TVCORE` và các thao tác của trang.
- `_kiem/test_tv.js` — kiểm thử hàm thuần bằng `vm` với bộ dữ liệu thật.
- `_kiem/chup.js` — kiểm tra tương tác, chụp Edge và đếm dòng bằng `--dump-dom`.
- `_kiem/shots/` — tám ảnh bên dưới.
- `_kiem/bao_cao.md` — báo cáo này.

## Phần đã làm

- Quét mới và Ôn từ sai theo khối 30, 50 hoặc 100 từ. Khối đang dở giữ nguyên thứ tự và dấu khi tải lại. Xong khối cập nhật tiến độ, Hoàn tác phục hồi khối và nhật ký.
- Bảng và Lưới, bốn cột che, năm mẫu nhanh, chạm hoặc vuốt trái/phải, chi tiết từ và liên kết đề thật. Tra cứu có tìm kiếm bỏ dấu và quy đổi kana, lọc trạng thái và phân trang.
- Chọn sách, lọc theo nguồn và đặc điểm từ, sắp xếp hoặc trộn theo hạt giống. Tiến độ có nhật ký theo ngày giờ máy và kế hoạch đến kỳ thi.
- Trượt tự động, hiện chữ sau thời gian tự nhớ, phím tắt, tùy chọn giọng Nhật, in từ chưa thuộc, chuyển tiến độ qua link hoặc file JSON.
- Đã xem cả tám ảnh cuối. Sau lượt xem đầu, nhóm Bảng/Lưới được ghim trên điện thoại, tùy chọn đọc to được đưa vào ngăn cài đặt và cột Đồng nghĩa trên máy tính hiển thị gọn một dòng. Ảnh cuối và kiểm tra DOM xác nhận khối mặc định 50 từ, không cuộn ngang ở các kích thước chụp.

## Phần chưa xác minh

- Kiểm thử dùng Edge từ `file://`, với điện thoại mô phỏng qua DevTools. Chưa kiểm tra trên thiết bị thật hoặc trên bản GitHub Pages đã triển khai.
- Đọc thành tiếng, chia sẻ qua hệ điều hành, hộp thoại in và giao diện tải/nhập file JSON có mã triển khai. Các thao tác đó chưa được xác minh đầu cuối.

## Quyết định triển khai

- Tệp dữ liệu kiểm thử có 5.801 từ và thêm nguồn `DE` ngoài bốn sách. Nguồn này có chip riêng, tắt mặc định và không tham gia phép đếm ở bộ lọc Có trong ≥ 2 sách hoặc thứ tự Nhiều sách trước.
- Trong khối Ôn từ sai, các từ đã sai ở lượt trước chờ đánh giá với nền thường. Màu đỏ trong khối biểu thị các từ vẫn chưa chắc ở lượt hiện tại. Nhờ vậy thao tác Xong khối có thể chuyển các từ không bị đánh lại sang Thuộc.
- Khi đổi phạm vi, cỡ khối hoặc thứ tự sau khi có đánh dấu, hộp xác nhận cho phép dựng lại khối và giữ các dấu đã ghi.
- Bản chạy Edge với cơ chế sandbox nội bộ mặc định không trả lời `Page.enable` trong môi trường này. Script chụp chạy được khi thêm `--in-process-gpu` và `--no-sandbox` cho phiên Edge kiểm thử cục bộ. Profile `_kiem/.edge_tmp` đã được xóa.

## Output `node "_kiem\test_tv.js"`

```text
OK normalize (Vietnamese, kana, dakuten)
OK pack/unpack (5801 words, malformed codes, runs over 255)
OK merge (either side only, conflict, max misses, supplied timestamp)
OK queues (scope, filters, search, status, all sort orders)
OK plan (29/11, 05/12, 06/12, 07/12)
Queue benchmark (lookup + review, all books): median 7.68 ms; max 22.70 ms
All N2TV core checks passed.
```

## Output `node "_kiem\chup.js"`

```text
OK desktop-quet-moi.png (1366×900, 50 rows, no horizontal overflow)
OK desktop-chi-tiet.png (1366×900, 50 rows, no horizontal overflow)
OK desktop-luoi.png (1366×900, 50 rows, no horizontal overflow)
OK desktop-on-tu-sai.png (1366×900, 50 rows, no horizontal overflow)
OK mobile-bang.png (390×844, 50 rows, no horizontal overflow)
OK mobile-luoi.png (390×844, 50 rows, no horizontal overflow)
OK mobile-cai-dat.png (390×844, 50 rows, no horizontal overflow)
OK desktop-toi.png (1366×900, 50 rows, no horizontal overflow)
OK file:// interactions (fixed block, miss count, finish, undo, review, reload, demo storage isolation)
OK auto-scroll reveal/pause, debounced lookup and transfer-link import
OK mobile touch swipes (left = wrong, right = known) and reload of the in-progress block
OK --dump-dom (50 rendered vocabulary rows)
```

## Ảnh đã chụp

| Máy tính 1366 × 900 | Điện thoại 390 × 844 |
| --- | --- |
| [Quét mới · Đoán nghĩa](shots/desktop-quet-moi.png) | [Bảng](shots/mobile-bang.png) |
| [Chi tiết từ](shots/desktop-chi-tiet.png) | [Lưới](shots/mobile-luoi.png) |
| [Lưới](shots/desktop-luoi.png) | [Ngăn cài đặt](shots/mobile-cai-dat.png) |
| [Ôn từ sai](shots/desktop-on-tu-sai.png) | |
| [Chế độ tối](shots/desktop-toi.png) | |
