# Codex L — Trang "Từ vựng N2": bỏ khối, thành MỘT bảng cuộn liền chứa tất cả từ

Thư mục làm việc: `d:\N2\Tu vung N2\`. Bạn (Codex K) vừa viết trang này. Đọc lại `index.html`, `assets\tv.js`, `assets\tv.css`, `_kiem\*` và đặc tả cũ `d:\N2\_chung\giao_viec\codex_K_tu_vung.md`. Dữ liệu `data\tuvung.js` giữ nguyên, KHÔNG sửa (đã có thêm nguồn `DE`, 5.796 từ).

## Người dùng nói
"Để thành bảng trượt cho tao, không để dạng khối kia, tao muốn hết."
→ Bỏ hoàn toàn khái niệm **khối** (Khối 1, cỡ khối, Xong khối, Hoàn tác khối, `n2tv:blk`, `n2tv:undo`). Toàn bộ từ trong phạm vi nằm trong **một danh sách cuộn liền**, từ đầu tới cuối.

## Mô hình mới
- **Phạm vi mặc định: bật CẢ 5 nguồn** (`M2, T25, T30, M1, DE`). Thứ tự mặc định "Đã ra đề trước" (giữ cách sắp hiện tại, ổn định theo thứ tự `words`). Người dùng vẫn bật/tắt sách và đổi thứ tự như cũ. Đổi phạm vi/thứ tự thì dựng lại danh sách ngay, không hỏi xác nhận.
- **Trạng thái** `n2tv:st` `{ "w|r": [s, miss, t] }`:
  - 0 = chưa lướt (không lưu)
  - 1 = thuộc
  - 2 = chưa thuộc (đỏ)
  - **3 = đã lướt** (mới)
  - Pack 2 bit vẫn đủ.
  - Luật merge khi chuyển máy: một bên 0 thì lấy bên kia; cả hai khác 0 mà khác nhau thì ưu tiên theo thứ tự 2 > 1 > 3; `miss` lấy max. Cập nhật test.
- **Tự đánh dấu "đã lướt"**: khi một dòng có `s = 0` đi qua **vạch đọc** thì đặt `s = 3`. Vạch đọc nằm ở khoảng 35% chiều cao khung nhìn, tính từ dưới topbar. Áp dụng cả khi cuộn tay lẫn khi trượt tự động. Gom ghi localStorage, debounce khoảng 500ms. Đếm vào log hôm nay (`n2tv:log` `{q}`).
- **Nhớ vị trí**: lưu chỉ số dòng đầu tiên đang hiện, theo khóa danh sách (phạm vi + thứ tự + bộ lọc), trong `n2tv:pos`. Mở lại trang thì cuộn về đúng chỗ, có dải nhỏ "Tiếp tục từ #1.240 · 才能 — [Về đầu]".
- **Bộ lọc danh sách** (segmented, thay cho 3 tab cũ): **[Tất cả] [Từ đỏ (N)] [Chưa lướt]**, cộng ô tìm kiếm. Gõ tìm thì lọc ngay trên bảng (tìm như cũ), xóa ô tìm thì trở về đúng vị trí trước khi tìm.
  - "Từ đỏ": thứ tự "sai nhiều trước" hoặc "lâu chưa ôn trước" (giữ select cũ). Ở bộ lọc này, vuốt phải hoặc bấm ✓ thì từ thành thuộc nhưng **không biến mất ngay** cho tới khi đổi bộ lọc hoặc tải lại.
  - Giữ các lọc thêm: ≥ 2 sách, Đã ra đề thật, Katakana.
  - Thêm công tắc "Ẩn từ đã thuộc" (mặc định tắt).
- **Đánh dấu** giữ như cũ:
  - Chạm thân dòng = lật ô che + đánh đỏ (theo tùy chọn "Lật = chưa thuộc"); nếu không che gì thì chạm = bật/tắt đỏ.
  - Vuốt trái = đỏ, vuốt phải = thuộc.
  - Nút ✗ / ✓.
  - Phím X / D.
  - Dòng thuộc thì mờ, dòng đỏ thì nền `--bad-soft`, dòng đã lướt giữ bình thường.
  - Bấm lại để bỏ đánh dấu, từ trở về `s = 3`.

## Hiển thị: danh sách ẢO (virtualized), cao dòng cố định
- Chỉ dựng DOM cho các dòng trong khung nhìn ± khoảng 30 dòng đệm. Một phần tử spacer có chiều cao = tổng số dòng × cao dòng; các dòng đặt bằng `transform: translateY(index × H)`. Mục tiêu: lướt mượt 5.796 dòng trên điện thoại, mỗi lần cập nhật dưới 4ms, dùng `requestAnimationFrame`.
- **Cao dòng cố định** H:
  - Máy tính: một dòng khoảng 40px, ô dài cắt bằng ellipsis.
  - Điện thoại: hai dòng khoảng 64px (dòng 1: Từ + Đọc + HV; dòng 2: Nghĩa một dòng, có ellipsis).
  - Mẫu 言い換え trên điện thoại thì H lớn hơn (thêm dòng đồng nghĩa).
  - Đổi kích thước cửa sổ thì tính lại H.
- **Chi tiết từ KHÔNG mở chèn trong dòng nữa** (để giữ cao cố định). Bấm ▾ hoặc Enter thì mở:
  - Máy tính: panel bên phải, dính khi cuộn, rộng khoảng 340px. Khi panel mở, bảng co lại; vẫn giữ thanh bên trái.
  - Điện thoại: bottom sheet.
  - Nội dung giữ nguyên như chi tiết cũ (đồng nghĩa, trái nghĩa, liên quan, cách dùng, nghĩa khác, nguồn, đề thật kèm link, 🔊). Trong panel có nút ✗ / ✓ và ‹ › để sang từ trước/sau.
- **Lưới**: cũng là danh sách ảo, ảo theo hàng ô. Số cột tính theo bề rộng (điện thoại 4, máy tính khoảng 8), ô cao cố định. Chạm ô thì lật ô đó ngay tại chỗ, hiện Đọc + Nghĩa ngắn trong ô (cắt ellipsis); chi tiết đầy đủ xem bằng ▾ / panel.
- **Header cột dính** dưới topbar (chế độ Bảng). Thanh trạng thái nhỏ phía trên bảng: "#1.240 / 5.796 · đã lướt 1.180 · đỏ 96 · hôm nay 340 · còn 7 ngày → ~650 từ/ngày" (K = số từ chưa lướt chia cho số ngày còn lại đến 05/12).
- **Thanh kéo nhanh** (fast scroll) ở mép phải vùng danh sách, cho cả điện thoại lẫn máy tính:
  - Một tay nắm, kéo được bằng chuột hoặc ngón tay; vùng chạm rộng ít nhất 28px trên điện thoại.
  - Khi kéo, hiện bong bóng "#2.150 · 普及" và nhảy ngay tới chỗ đó.
  - Máy tính có thêm ô "Nhảy tới #" (phím G).
- **Vạch đọc**: một vạch mảnh, mờ, ở mức 35%. Dòng nằm trên vạch được tô `--accent-soft` nhẹ, đó là dòng tiêu điểm cho phím J/K, X/D và Space.

## Trượt tự động (giữ, chạy liền)
- Cuộn đều với tốc độ H / S px mỗi giây (S = 1 · 1.5 · 2 · 3 · 5 giây/từ). Dùng rAF để chuyển động mượt, không giật từng nấc.
- Ô che của dòng tiêu điểm tự hiện sau 0.6·S.
- Có nút ✗ to để đánh đỏ dòng tiêu điểm mà không dừng.
- Chạm danh sách hoặc bấm Space để dừng / chạy tiếp. Người dùng cuộn tay thì tạm dừng.
- Hết danh sách thì dừng.
- Đọc to: giữ như cũ.

## Bố cục
- **Topbar**: giữ, nhưng thay 3 tab bằng segmented [Tất cả | Từ đỏ (N) | Chưa lướt].
  - Máy tính: ô tìm ở topbar.
  - Điện thoại: nút 🔍 mở ô tìm.
  - Bỏ dải hướng dẫn cũ, thay bằng: "Cuộn để lướt · chạm hoặc vuốt trái từ chưa chắc → đỏ · lọc Từ đỏ để ôn lại · thanh bên phải để nhảy nhanh" (đóng được, nhớ bằng `n2tv:help2`).
- **Thanh bên trái (máy tính) / ⚙ bottom sheet (điện thoại)**: bỏ "Cỡ khối"; giữ phần còn lại (sách, lọc thêm, thứ tự, che cột, lật = chưa thuộc, ẩn đã thuộc, đọc to, tiến độ, chuyển máy, in từ đỏ).
- **Thanh dưới trên điện thoại**: ▶/⏸ · tốc độ · ✗ (khi đang trượt) · nút "↑ Về đầu". Bỏ nút Xong khối.
- **Chip mẫu che + Bảng/Lưới**: giữ.
- Không cuộn ngang ở mọi kích thước. Chừa `env(safe-area-inset-bottom)`.

## Tương thích dữ liệu đã lưu
- Người dùng có thể đã có `n2tv:st` với s = 1 hoặc 2 thì giữ nguyên.
- Xóa `n2tv:blk` và `n2tv:undo` nếu còn.
- `n2tv:prefs` cũ: bỏ `size`. Riêng `books`: nếu đang đúng bằng giá trị mặc định cũ `["M2","T25","DE"]` thì nâng lên cả 5 nguồn.

## Kiểm thử bắt buộc (sửa `_kiem\test_tv.js` và `_kiem\chup.js` cho mô hình mới)
1. **test_tv**:
   - Hàng đợi / bộ lọc mới (Tất cả, Từ đỏ, Chưa lướt, ẩn thuộc, tìm kiếm).
   - pack/unpack với s = 3.
   - merge theo thứ tự ưu tiên 2 > 1 > 3.
   - K/ngày.
   - Hàm tính cửa sổ ảo: cho scrollTop, H, chiều cao khung nhìn và tổng N thì ra đúng đoạn chỉ số, kể cả ở đầu và cuối danh sách.
2. **chup.js** (Edge headless như cũ):
   - Máy tính 1366×900: đầu danh sách, giữa danh sách (cuộn tới khoảng #2.000), panel chi tiết mở, Lưới, chế độ tối.
   - Điện thoại 390×844: Bảng, Lưới, bottom sheet chi tiết, ngăn cài đặt, đang trượt tự động.
   - Phải kiểm và in ra:
     - Tổng số dòng logic = 5.796 với phạm vi mặc định, trong khi số phần tử dòng trong DOM ≤ 120.
     - Cuộn tới cuối thì thấy đúng từ cuối cùng.
     - Dòng đi qua vạch đọc thì thành s = 3.
     - Tải lại thì quay về đúng vị trí.
     - Vuốt trái / phải vẫn đúng.
     - Thanh kéo nhanh nhảy đúng chỉ số.
     - Lọc Từ đỏ ra đúng số từ đỏ.
     - Không cuộn ngang.
   - **Tự xem lại ảnh** và sửa lỗi bố cục trước khi báo.
3. Cập nhật `_kiem\bao_cao.md`. Báo cáo cuối (file -o): những gì đã đổi, output test dán nguyên, các chỗ khác đặc tả kèm lý do.
