# Báo cáo kiểm thử Từ vựng N2

## Thay đổi

- `index.html`, `assets/tv.css`, `assets/tv.js` gom toàn bộ 5.796 từ từ M2, T25, T30, M1 và DE vào một vùng cuộn. Bảng dựng ảo theo dòng, Lưới dựng ảo theo hàng ô. Thứ tự mặc định ưu tiên số lần được hỏi trong đề thật và giữ thứ tự dữ liệu khi bằng nhau.
- Ba bộ lọc Tất cả, Từ đỏ và Chưa lướt dùng chung ô tìm, bộ lọc bổ sung và công tắc Ẩn từ đã thuộc. Trang lưu dòng đầu đang hiện theo cấu hình danh sách và khôi phục vị trí đã lưu khi bỏ tìm kiếm.
- Vạch đọc đổi từ chưa lướt sang trạng thái 3, cộng nhật ký ngày và gom ghi localStorage khoảng 500 ms. Chạm, vuốt, nút ✗/✓ và phím tắt cập nhật trạng thái. Chuyển máy hỗ trợ đủ 2 bit cho trạng thái và gộp theo ưu tiên 2 > 1 > 3.
- Thanh kéo nhanh hỗ trợ chuột và màn hình cảm ứng. Máy tính có thêm ô Nhảy tới #. Chi tiết mở ở panel bên phải hoặc ngăn dưới trên điện thoại. Trượt tự động chạy theo pixel, lật ô che theo thời gian, hỗ trợ đánh đỏ trong khi chạy và dừng sau từ cuối.
- Lần mở đầu nâng phạm vi mặc định cũ lên 5 nguồn, bỏ `size` và dọn `n2tv:blk`, `n2tv:undo`. Kiểm thử xác nhận tiến độ trạng thái 1 và 2 đã lưu vẫn đọc được. SHA-256 của `data/tuvung.js` trước và sau là `FA4F937F7B534007B17B138B8F9282A110EC5D69A0CC4C8354CBF9D265652AFE`.

## Quyết định triển khai và giới hạn kiểm thử

- Bộ lọc Chưa lướt chốt thứ tự cho lượt đang cuộn. Các từ vừa được đánh dấu đã lướt rời bộ lọc khi dựng lại danh sách, để dòng kế tiếp và vị trí cuộn ổn định. Từ đỏ cũng giữ vị trí trong lượt ôn như đặc tả.
- Thanh kéo nhanh, Nhảy tới # và khôi phục vị trí là các lần nhảy trực tiếp. Các từ nằm giữa hai vị trí nhảy chỉ được tính khi thực sự cuộn qua vạch đọc. Trượt tự động dùng chế độ Bảng như đặc tả cũ.
- Đã xem 10 ảnh Edge và thu gọn thanh bên máy tính sau khi thấy mục chuyển máy bị cắt ở mép dưới. Kiểm thử hiệu năng và thao tác chạm chạy trên Edge headless với kích thước điện thoại giả lập. Âm thanh đọc to chưa được nghe kiểm trên thiết bị thật.

## Ảnh trong `_kiem/shots/`

- Máy tính 1366×900 — `desktop-dau.png`, `desktop-giua.png`, `desktop-chi-tiet.png`, `desktop-luoi.png`, `desktop-toi.png`.
- Điện thoại 390×844 — `mobile-bang.png`, `mobile-luoi.png`, `mobile-chi-tiet.png`, `mobile-cai-dat.png`, `mobile-tu-dong.png`.

## Output nguyên văn

### `node _kiem/test_tv.js`

```text
OK normalize (Vietnamese, kana, dakuten)
OK pack/unpack (5796 words including s=3, malformed codes, runs over 255)
OK merge (all state pairs, priority 2 > 1 > 3, max misses)
OK queues (scope, filters, search in All and Red, Unread, hide known, all sort orders)
OK plan (29/11, 05/12, 06/12, 07/12)
OK virtual window (start, partial row, middle, end, trailing space, short/empty, grid)
Queue benchmark (lookup + review, all books): median 8.88 ms; max 17.31 ms
All N2TV core checks passed.
```

### `node _kiem/chup.js`

```text
OK desktop-dau.png (1366×900, 46 DOM / 5796 logic, no horizontal overflow)
OK desktop-giua.png (1366×900, 76 DOM / 5796 logic, no horizontal overflow)
OK desktop-chi-tiet.png (1366×900, 76 DOM / 5796 logic, no horizontal overflow)
OK desktop-luoi.png (1366×900, 88 DOM / 5796 logic, no horizontal overflow)
OK desktop-toi.png (1366×900, 46 DOM / 5796 logic, no horizontal overflow)
OK mobile-bang.png (390×844, 40 DOM / 5796 logic, no horizontal overflow)
OK mobile-luoi.png (390×844, 72 DOM / 5796 logic, no horizontal overflow)
OK mobile-chi-tiet.png (390×844, 40 DOM / 5796 logic, no horizontal overflow)
OK mobile-cai-dat.png (390×844, 40 DOM / 5796 logic, no horizontal overflow)
OK mobile-tu-dong.png (390×844, 41 DOM / 5796 logic, no horizontal overflow)
OK migration (legacy s=1/2, five default sources, old keys and size removed)
OK end of list (last word visible: ありとあらゆる)
OK reading line (crossing persisted as s=3 and counted in daily q)
OK search and reload (restored the same first index and word at #2000)
OK fast scroll (mouse drag and bubble target #2150)
OK mobile touch (left = red, right = known)
OK fast scroll (mobile touch drag to #2150; touch rail ≥ 28 px)
OK red filter (correct count; known word remains until filter is rebuilt)
OK auto-scroll (continuous movement, timed reveal, quick red, manual pause)
Virtual update benchmark (Edge, mobile viewport, 99 frames): p95 1.40 ms; max 2.40 ms
OK no horizontal overflow (320, 390, 768, 999, 1000, 1366 px)
OK auto-scroll end (final word reaches the reading line, reveals, then stops)
OK transfer link and merge preserve s=3
OK keyboard (K reaches first row; Space pauses with quick-red button focused)
OK --dump-dom (34 DOM / 5796 logic)
```

## Codex M — Thẻ đầy đủ (30/11/2026)

- Thẻ là bố cục mặc định và hiện toàn bộ mục có dữ liệu. Thêm Đầy đủ/Gọn, cài đặt từng mục, A−/A+ và menu Che trên màn nhỏ. Giữ Bảng/Lưới và panel chi tiết.
- Một danh sách ảo cho 5.796 từ với chiều cao từng thẻ. Vạch đọc theo dõi các từ đã lướt, bù vị trí khi đo, giữ từ khi đổi bố cục hoặc cỡ chữ. Thanh kéo nhanh chạy theo vị trí cuộn và tự động trượt theo số giây mỗi từ.
- Đánh dấu bằng ✓, ✗ hoặc phím tắt. Đã bỏ thao tác vuốt ngang và giới hạn `touch-action` của dòng. Mặc định không che và đã di trú prefs v2 → v3.
- Đã xem năm ảnh `mobile-the*.png`. Các mục xuống dòng, nhãn thẳng hàng, cỡ 150% vẫn đọc được. Pinch-zoom đã kiểm điều kiện CSS/viewport trong Edge headless, chưa thử trên máy thật.
- Hai đường dẫn trong `D:\N2\_chung\` nằm ngoài quyền ghi của phiên. Mục 6 của `HOP_DONG.md` và tệp `giao_viec\codex_M.last.txt` chưa cập nhật. Không tạo commit.

### Nội dung cập nhật mục 6

- Một danh sách cuộn liền, dựng ảo theo chiều cao từng hàng. Thẻ hiện đầy đủ mặc định. Bảng và Lưới có panel chi tiết. Dùng ✓, ✗ hoặc phím tắt để đánh dấu. Bỏ thao tác vuốt ngang.
- `prefs.layout`: `'card'` (mặc định), `'table'`, `'grid'`. `prefs.fields`: bitmask theo chỉ số trường cho Hán Việt, Đồng nghĩa, Trái nghĩa, Liên quan, Cách dùng, Nghĩa khác, Đã ra đề và Nguồn, mặc định bật hết. `prefs.scale`: 0.85, 1 (mặc định), 1.15, 1.3 hoặc 1.5.
- Với `prefsVersion < 3`, đặt một lần `layout='card'`, `preset='all'`, `mask=0` và lưu `prefsVersion=3`. Giữ sách, thứ tự và tiến độ của bản 2.

### `node "d:\N2\Tu vung N2\_kiem\test_tv.js"` — mã thoát 0

```text
OK normalize (Vietnamese, kana, dakuten)
OK pack/unpack (5796 words including s=3, malformed codes, runs over 255)
OK merge (all state pairs, priority 2 > 1 > 3, max misses)
OK queues (scope, filters, search in All and Red, Unread, hide known, all sort orders)
OK plan (29/11, 05/12, 06/12, 07/12)
OK virtual window (start, partial row, middle, end, trailing space, short/empty, grid)
OK variable heights (prefix sums, binary search and viewport boundaries)
OK preferences v2 → v3 (preserves books and order, applies defaults once)
Queue benchmark (lookup + review, all books): median 4.26 ms; max 6.74 ms
All N2TV core checks passed.
```

### `node "d:\N2\Tu vung N2\_kiem\chup.js"` — mã thoát 0

```text
OK desktop-dau.png (1366×900, 36 DOM / 5796 logic, no horizontal overflow)
OK desktop-giua.png (1366×900, 56 DOM / 5796 logic, no horizontal overflow)
OK desktop-chi-tiet.png (1366×900, 51 DOM / 5796 logic, no horizontal overflow)
OK desktop-luoi.png (1366×900, 88 DOM / 5796 logic, no horizontal overflow)
OK desktop-toi.png (1366×900, 36 DOM / 5796 logic, no horizontal overflow)
OK mobile-bang.png (390×844, 20 DOM / 5796 logic, no horizontal overflow)
OK mobile-luoi.png (390×844, 68 DOM / 5796 logic, no horizontal overflow)
OK mobile-chi-tiet.png (390×844, 20 DOM / 5796 logic, no horizontal overflow)
OK mobile-cai-dat.png (390×844, 5 DOM / 5796 logic, no horizontal overflow)
OK mobile-tu-dong.png (390×844, 21 DOM / 5796 logic, no horizontal overflow)
OK mobile-the.png (390×844, 5 DOM / 5796 logic, no horizontal overflow)
OK mobile-the-360.png (360×780, 4 DOM / 5796 logic, no horizontal overflow)
OK mobile-the-a150.png (390×844, 3 DOM / 5796 logic, no horizontal overflow)
OK mobile-the-toi.png (390×844, 5 DOM / 5796 logic, no horizontal overflow)
OK desktop-the.png (1440×900, 8 DOM / 5796 logic, no horizontal overflow)
OK mobile-the-giua.png (390×844, 10 DOM / 5796 logic, no horizontal overflow)
OK migration (legacy s=1/2, five default sources, old keys and size removed)
OK cards at 360/390 px (no overflow or overlap, full syn/ant/rel/use, scale/fields/layout preserve anchor)
OK variable-height scrolling (first 300 cards tracked, reading line agrees with rowAt)
OK end of list (last word visible: ありとあらゆる)
OK reading line (crossing persisted as s=3 and counted in daily q)
OK search and reload (restored the same first index and word at #2000)
OK fast scroll (mouse drag by pixel ratio and active reading row)
OK card pointer drag and unmasked tap leave status unchanged; ✗ and ✓ work
OK card fields and presets (minimal, syn masking, reveal and optional marking)
OK fast scroll (mobile touch scroll ratio and rail ≥ 28 px)
OK red filter (correct count; known word remains until filter is rebuilt)
OK auto-scroll (continuous movement, timed reveal, quick red, manual pause)
Virtual update benchmark (Edge, mobile viewport, 99 frames): p95 5.20 ms; max 16.20 ms
OK no horizontal overflow (320, 360, 390, 430, 768, 999, 1000, 1366 px)
OK auto-scroll end (final word reaches the reading line, reveals, then stops)
OK transfer link and merge preserve s=3
OK keyboard (K reaches first row; Space pauses with quick-red button focused)
OK --dump-dom (3 DOM / 5796 logic)
```

