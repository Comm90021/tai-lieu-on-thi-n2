# Codex M — Trang từ vựng: chế độ THẺ ĐẦY ĐỦ, bỏ vuốt ngang, có cỡ chữ

Thư mục làm việc: `d:\N2\Tu vung N2\`. CHỈ sửa: `assets\tv.js`, `assets\tv.css`, `index.html`, `_kiem\test_tv.js`, `_kiem\chup.js`, và mục 6 của `d:\N2\_chung\HOP_DONG.md`. KHÔNG sửa `data\tuvung.js`, `assets\base.css`, các thư mục khác. Không commit git.

Dữ liệu: `window.N2TV.words[i] = [w, r, hv, m, syn, ant, rel, use, mx, src, de]` (xem HOP_DONG.md mục 6; hằng W, R, HV, M, SYN, ANT, REL, USE, MX, SRC, DE đã có trong tv.js). Hàm `detailHTML(id)` trong tv.js đã có sẵn cách hiện Đồng nghĩa / Trái nghĩa / Liên quan / Cách dùng / Nghĩa khác / Nguồn / Đã ra đề (link sang trang 32 đề) — dùng lại.

## Người dùng chê gì (bản hiện tại, trên điện thoại)
1. Dòng cao cố định 40/64px, `white-space: nowrap` + ellipsis → nghĩa bị cắt; Đồng nghĩa, Trái nghĩa, Liên quan, Cách dùng bị giấu, phải bấm ▾ mới thấy. Mặc định preset "Đoán nghĩa" còn che luôn nghĩa.
2. Vuốt trái/phải trên dòng (đánh đỏ/thuộc) và hàng chip preset cuộn ngang → trang "cứ kéo sang trái sang phải", vô ích.
3. Không phóng to được: `.swipe { touch-action: pan-y }` chặn pinch-zoom; không có nút cỡ chữ.
4. Trình bày lộn xộn, "tràn lan", không khoa học.

Muốn: **một chế độ hiện tất cả các mục của từ, chữ dài thì xuống dòng (không cắt, không cuộn ngang)**, bố cục gọn, thẳng hàng, dễ quét.

## Yêu cầu

### A. Bố cục mới "Thẻ" (mặc định)
- `#layouts` thành 3 nút: **Thẻ** (`data-layout="card"`) | Bảng | Lưới. `prefs.layout` mặc định `'card'`.
- Mỗi từ một thẻ rộng hết cột, CAO THEO NỘI DUNG, chữ tự xuống dòng (`white-space: normal; overflow-wrap: anywhere`), tuyệt đối không ellipsis, không tràn ngang.
- Cấu trúc thẻ:
  - Dòng đầu: **Từ** (to, ~1.35em, đậm) · cách đọc (nếu khác từ, `lang="ja"`) · Hán Việt (chữ nhỏ, muted) · huy hiệu `đề` / `×n` như cũ · bên phải: nút 🔊 (đọc từ, dùng `speak(id)` có sẵn; ẩn nếu máy không có giọng Nhật như logic hiện tại), ✓, ✗ (giữ `data-word-action="known"/"toggle"`).
  - Dòng 2: **Nghĩa** (cỡ thường, không đậm).
  - Dưới đó là bảng nhãn–nội dung `<dl>` 2 cột thẳng hàng: cột nhãn rộng cố định (~6.5em, ~5.5em khi màn < 420px), chữ nhỏ muted; cột nội dung xuống dòng tự do. Chỉ hiện mục có dữ liệu. Thứ tự: Đồng nghĩa (syn, ja) · Trái nghĩa (ant, ja) · Liên quan (rel, ja) · Cách dùng (use) · Nghĩa khác (mx, nối "; ") · Đã ra đề (chip link như detailHTML, chip nhỏ, tự xuống dòng) · Nguồn (src, nhỏ, muted, cuối cùng).
  - Màn ≥ 1000px: các cặp nhãn–nội dung xếp 2 cột (vd `grid-template-columns: repeat(2, minmax(0,1fr))`, mỗi ô là 1 cặp) để thẻ thấp hơn; mục dài (Cách dùng, Đã ra đề) chiếm cả hàng.
- Trạng thái giữ như cũ: thuộc = viền trái xanh + mờ nhẹ; chưa thuộc = viền trái đỏ + nền đỏ nhạt; thẻ đang ở vạch đọc = nền accent nhạt. Khoảng cách đều (padding ~8–10px, ngăn bằng 1px border), sáng/tối đều đẹp (dùng biến màu trong base.css).
- Bố cục Thẻ không cần bảng tiêu đề cột (`#table-head` ẩn) và không cần panel chi tiết (nút ▾ bỏ trong Thẻ; Bảng/Lưới vẫn giữ ▾ + panel như cũ).

### B. Bật/tắt mục — mặc định BẬT TẤT CẢ
- Trong Cài đặt thêm mục **"Hiện trong thẻ"**: hai nút **Bật tất cả** / **Chỉ từ + nghĩa**, rồi chip bật/tắt từng mục: Hán Việt, Đồng nghĩa, Trái nghĩa, Liên quan, Cách dùng, Nghĩa khác, Đã ra đề, Nguồn. Lưu `prefs.fields` (mảng khóa hoặc bitmask; mặc định tất cả bật).
- Trên thanh công cụ ngay trên danh sách (`.study-tools`, KHÔNG giấu trong cài đặt) có một nút bật/tắt nhanh **"Đầy đủ" ⇄ "Gọn"** (Gọn = chỉ từ, đọc, Hán Việt, nghĩa) — chỉ hiện khi đang ở Thẻ.

### C. Che (preset) — mặc định KHÔNG che
- Preset mặc định đổi thành `'all'` (Xem hết). Di trú: `prefsVersion` → 3; người dùng cũ có `prefsVersion < 3` thì đặt MỘT LẦN `layout='card'`, `preset='all'`, `mask=0`, rồi lưu `prefsVersion=3` (giữ nguyên books/order/tiến độ).
- Preset vẫn hoạt động trong Thẻ (che từ/đọc/Hán Việt/nghĩa bằng `.mask`; preset 言い換え che nghĩa — các mục Đồng nghĩa… cũng che khi preset là `syn`). Chạm vào thẻ = lật/hiện phần bị che (`flip(id)` như cũ). Chạm KHÔNG BAO GIỜ đổi trạng thái thuộc/đỏ trừ khi tùy chọn "Lật = chưa thuộc" đang bật và thẻ thật sự có phần bị che.
- Màn ≤ 999px: hàng chip preset KHÔNG được cuộn ngang. Thay bằng `<select>` có nhãn "Che:" (Không che / Đoán nghĩa / 読み 問題1 / 表記 問題2 / 言い換え 問題5). Desktop giữ chip, nhưng cho xuống dòng (`flex-wrap: wrap`) thay vì cuộn ngang.

### D. Bỏ vuốt ngang, cho phóng to
- Xóa hẳn xử lý vuốt trái/phải (pointerdown/move/up `swipe`, `.swipe-feedback`, `data-swipe`, CSS liên quan) ở MỌI bố cục. Đánh dấu chỉ bằng nút ✓/✗ và phím tắt như cũ.
- Không còn `touch-action: pan-y` trên dòng/thẻ (để pinch-zoom của trình duyệt hoạt động). `#fast` giữ `touch-action: none`.
- Thêm nút cỡ chữ **A−** / **A+** trên `.study-tools` (cả điện thoại lẫn máy tính): các mức 0.85, 1, 1.15, 1.3, 1.5; lưu `prefs.scale`; áp bằng biến CSS (vd `--tv-scale`) lên nội dung danh sách (cả 3 bố cục). Đổi cỡ chữ → đo lại chiều cao, giữ nguyên từ đang ở vạch đọc.
- Ở chiều rộng 320–430px không phần tử nào gây cuộn ngang trang (`document.documentElement.scrollWidth <= innerWidth`) và `#list.scrollWidth <= #list.clientWidth`. Thanh `.study-tools` nếu chật thì xuống dòng.

### E. Danh sách ảo CHIỀU CAO THAY ĐỔI (giữ lướt mượt cho 5.796 từ)
- Không được bỏ ảo hóa, không phân trang/chia khối (người dùng cấm). Viết lại phần ảo hóa để mỗi hàng có chiều cao riêng:
  - Mảng `heights[]` (ước lượng trước theo độ dài chữ từng mục đang bật × bề rộng cột × cỡ chữ; sau khi hàng được vẽ thì đo thật bằng `offsetHeight`/`getBoundingClientRect`) + mảng cộng dồn `tops[]` (Float64Array, tính lại O(n) khi có thay đổi, gom nhiều thay đổi vào một lần trong rAF).
  - `createGroup` đặt `translateY(tops[n])`; tìm hàng theo vị trí y bằng tìm nhị phân trên `tops`.
  - Khi đo xong mà hàng NẰM TRÊN vạch đọc đổi chiều cao → bù `scrollTop` đúng bằng độ chênh để chữ đang đọc không bị giật/nhảy.
  - Mọi chỗ đang dùng `n * height` / `Math.floor(y / height)` phải chuyển sang `tops`/tìm nhị phân: `virtualWindow` (giữ export thuần trong `N2TVCORE` nhưng thêm bản cho chiều cao thay đổi, vd `virtualWindowVar(tops, scrollTop, viewport, buffer)` + `rowAt(tops, y)`), `firstIndex`, `renderScroll` (vạch đọc 35% → đánh `s=3` "đã lướt" cho mọi từ đi qua, kể cả khi kéo nhanh), `geometry` (spacer, tail để từ cuối chạm vạch đọc, `maxScroll`), `jumpTo`, `moveDetail`, phím j/k/↑/↓, ô "Nhảy tới #", nhớ vị trí `n2tv:pos`, `#resume`.
  - Bảng và Lưới vẫn hoạt động như cũ (có thể coi là mọi hàng cùng chiều cao trong cùng cơ chế).
  - Thanh kéo nhanh `#fast`: kéo theo tỉ lệ vị trí cuộn (dùng `tops`), bong bóng hiện `#số · từ` như cũ.
  - Trượt tự động ▶: mỗi từ đi qua vạch đọc trong đúng `prefs.speed` giây, bất kể thẻ cao hay thấp (tốc độ px/s = chiều cao thẻ hiện tại / speed). Chế độ đọc to và nút ✗ nhanh giữ nguyên.
  - Đổi cửa sổ (resize, xoay máy), đổi cỡ chữ, bật/tắt mục, đổi bố cục, lọc/tìm → ước lượng + đo lại, giữ từ đang ở vạch đọc.
  - Hiệu năng: chỉ vẽ cửa sổ quanh màn hình (buffer ~ 1–1.5 màn mỗi phía); không đo cả 5.796 thẻ một lúc; không layout thrash (đọc hết rồi mới ghi).

### F. Chữ hướng dẫn
`#help`: "Cuộn để lướt · ✗ = chưa thuộc (đỏ), ✓ = thuộc · lọc Từ đỏ để ôn lại · A−/A+ đổi cỡ chữ · thanh bên phải để nhảy nhanh". Cập nhật hộp phím tắt nếu cần. Bỏ mọi câu nhắc "vuốt".

## Kiểm tra (bắt buộc chạy, dán kết quả vào cuối `_kiem\bao_cao.md`)
1. `node "d:\N2\Tu vung N2\_kiem\test_tv.js"` — giữ test cũ đạt; thêm test thuần cho `rowAt` / `virtualWindowVar` / tính `tops` (biên: 0 hàng, 1 hàng, y âm, y vượt cuối) và di trú prefs v2→v3 nếu tách được thành hàm thuần.
2. `node "d:\N2\Tu vung N2\_kiem\chup.js"` (Edge headless, có sẵn) — cập nhật để chụp thêm: `mobile-the.png` (390×844), `mobile-the-360.png` (360×780), `mobile-the-a150.png` (cỡ 1.5), `mobile-the-toi.png` (tối), `desktop-the.png` (1440×900), `mobile-the-giua.png` (sau khi nhảy tới #2500). Trong chup.js thêm kiểm tự động, sai thì báo lỗi:
   - không cuộn ngang ở 360 và 390px (2 điều kiện ở mục D);
   - các thẻ đang vẽ không chồng nhau: thẻ sau `top >= ` thẻ trước `bottom - 1`;
   - chọn 1 từ có đủ syn, ant, rel, use (tìm trong data) → nhảy tới nó → mọi nội dung đó hiển thị nguyên văn trong thẻ (`innerText` chứa đủ) và không phần tử nào trong thẻ có `scrollWidth > clientWidth + 1`;
   - cuộn từ đầu xuống 300 thẻ bằng cách đặt `scrollTop` nhiều bước → từ ở vạch đọc khớp `rowAt`, trạng thái `s=3` được đặt cho các từ đã qua;
   - không còn listener vuốt: mô phỏng pointer kéo ngang 120px trên thẻ → trạng thái từ không đổi;
   - Bảng và Lưới vẫn chụp được như cũ (giữ các ảnh cũ).
3. Tự xem lại các ảnh mobile-the*.png: chữ không bị cắt, nhãn thẳng hàng, không tràn.

## Báo cáo
Ghi vào `d:\N2\_chung\giao_viec\codex_M.last.txt` (qua `-o`): danh sách thay đổi chính, kết quả 2 lệnh kiểm tra, điểm còn chưa ổn. Cập nhật HOP_DONG.md mục 6: `prefs.layout` thêm `'card'` (mặc định), `prefs.fields`, `prefs.scale`, `prefsVersion` 3, bỏ vuốt.
