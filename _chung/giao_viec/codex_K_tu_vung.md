# Codex K — Trang "Từ vựng N2" (ôn quét dạng bảng/lưới, KHÔNG flashcard)

## Bối cảnh
Người dùng thi JLPT N2 ngày 06/12/2026 (còn khoảng 6 ngày). Cần một trang web ôn khoảng 6.000 từ vựng từ 4 sách. Họ **không muốn flashcard từng từ**. Họ muốn xem dạng bảng/lưới, lướt mắt cả khối, chỉ đánh dấu từ chưa thuộc, và lượt sau chỉ ôn từ chưa thuộc. Trang dùng trên cả máy tính lẫn điện thoại (GitHub Pages và mở bằng `file://`).

## Thư mục làm việc: `d:\N2\Tu vung N2\` (chỉ ghi trong đây)
```
index.html
assets\base.css      ĐÃ CHÉP sẵn từ d:\N2\_chung\base.css. KHÔNG sửa; đọc để biết biến và lớp có sẵn.
assets\tv.css        bạn viết
assets\tv.js         bạn viết
data\tuvung.js       Thợ khác đang sinh. KHÔNG sửa, KHÔNG tạo. Nếu chưa có thì cứ viết code trước, đến lúc cần chạy thử thì kiểm lại (Start-Sleep 60 giữa các lần).
_kiem\test_tv.js     bạn viết (node, kiểm hàm thuần)
_kiem\chup.js        bạn viết (node + Edge headless, chụp ảnh)
_kiem\shots\         ảnh chụp
```
Tham khảo (chỉ đọc): trang cổng `d:\N2\index.html` (topbar, brand, nút chủ đề ◐, cách lưu chủ đề). Làm topbar cho thống nhất với trang này.

## Quy ước kỹ thuật (bắt buộc)
- JS thuần ES2020 nạp bằng thẻ `<script>` thường. Không ES module, CDN, thư viện hay fetch/XHR. Thứ tự nạp: `data/tuvung.js` rồi `assets/tv.js`.
- Dùng token trong `base.css` (`--bg --surface --surface-2 --text --muted --border --accent --accent-soft --ok --ok-soft --bad --bad-soft --warn --warn-soft --font-ja --fs-ja --fs-small --radius`…) và các lớp `.wrap .card .btn .btn.primary .btn.ghost .chip .chip.on .ja .muted .small .topbar .kbd`. Không viết mã màu cứng (chỉ được dùng rgba trong suốt cho bóng).
- Chủ đề sáng/tối: script inline đầu `<head>` đọc `localStorage['n2de:theme']` ('light'|'dark') rồi gán `document.documentElement.dataset.theme`, giống trang cổng. Nút ◐ đổi và lưu lại khóa này.
- Mọi thao tác localStorage bọc try/catch. Khóa mới dùng tiền tố `n2tv:`.
- Giao diện tiếng Việt. Chữ Nhật dùng `.ja` / `var(--font-ja)`. Viết dạng số kiểu Việt (1.240).
- Hàm thuần (chuẩn hóa tìm kiếm, dựng hàng đợi, kế hoạch, pack/unpack/merge) gom vào `window.N2TVCORE`. Không chạm DOM khi định nghĩa, để `_kiem\test_tv.js` nạp được bằng `vm`.

## Dữ liệu `data\tuvung.js` (định dạng đã khóa)
```js
window.N2TV = {
  v: "a1b2c3d4",            // phiên bản dữ liệu (8 hex)
  built: "2026-11-29",
  books: [{key:"M2",name:"Mimikara N2",lv:"N2",n:1160}, {key:"T25",name:"Tango 2500 N2",lv:"N2",n:1940},
          {key:"T30",name:"Tango 3000 N1",lv:"N1",n:1852}, {key:"M1",name:"Mimikara N1",lv:"N1",n:1170}],
  exams: {"n2-2026-07":"7/2026", ...},
  cols: ["w","r","hv","m","syn","ant","rel","use","mx","src","de"],
  words: [[w,r,hv,m,syn,ant,rel,use,mx,src,de], ...]   // khoảng 5.000 mục, mỗi mục 1 từ duy nhất (đã gộp trùng giữa các sách)
}
```
- `w`: từ hiển thị (kanji nếu có, không thì kana). `r`: cách đọc. Có thể trùng `w`; khi trùng thì không hiện ô đọc riêng.
- `hv`: Hán Việt IN HOA, có thể rỗng. `m`: nghĩa tiếng Việt. `syn`/`ant`/`rel`: chuỗi phân cách ", ", có thể rỗng. `use`: cách sử dụng.
- `mx`: mảng nghĩa khác lấy từ các sách khác. `src`: mảng `[bookKey, stt]`, ví dụ `[["M2",15],["T25",340]]`.
- `de`: mảng `[examId, qno, mondai(1–6), "a"|"o"]`, là các lần từ xuất hiện trong phần 文字・語彙 của 32 đề thật. "a" nghĩa là từ được hỏi hoặc là đáp án, "o" là phương án khác. Link: `../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/de/<examId>/moji/<qno>`, nhãn "Đề 7/2019 · 問題1" (lấy nhãn kỳ từ `exams`).
- **Khóa ổn định của từ = `w + "|" + r`** dùng cho localStorage, để vẫn giữ được tiến độ khi dữ liệu sinh lại. Chỉ số trong `words` chỉ dùng cho mã chuyển máy, kèm `v`.

## Mô hình học (phần quan trọng nhất)
- Trạng thái lưu trong `n2tv:st` = `{ "<w|r>": [s, miss, t] }`:
  - `s`: 0 = chưa quét (mặc định, không lưu), 1 = thuộc, 2 = chưa thuộc.
  - `miss`: số lần bị đánh chưa thuộc. Mỗi khối chỉ cộng tối đa 1 lần cho mỗi từ.
  - `t`: thời điểm đổi gần nhất (ms).
- **3 tab:**
  1. **Quét mới**: hàng đợi gồm các từ `s=0` trong phạm vi sách đang chọn, theo thứ tự đang chọn.
  2. **Ôn từ sai (N)**: hàng đợi gồm các từ `s=2`. Thứ tự mặc định "lâu chưa ôn trước" (`t` tăng dần); tùy chọn "sai nhiều trước" (`miss` giảm dần, rồi đến `t`).
  3. **Tra cứu**: mọi từ trong phạm vi. Lọc theo trạng thái (tất cả / chưa quét / chưa thuộc / thuộc) và theo ô tìm. Phân trang theo khối, không có nút "Xong khối".
- **Khối**: lấy N từ đầu hàng đợi (N = 30 / 50 / 100, mặc định 50).
  - Danh sách khối **chốt lúc vào khối**. Đổi trạng thái trong khối không làm từ biến mất hay nhảy chỗ.
  - Khối đang dở lưu trong `n2tv:blk`, nên tải lại trang vẫn còn.
- **Cách dùng trong khối:** người dùng lướt mắt cả khối và chỉ chạm vào từ KHÔNG chắc, từ đó chuyển đỏ.
  - Nút lớn **"Xong khối →"**: mọi từ trong khối không bị đánh đỏ thành `s=1`. Từ đỏ giữ `s=2` và cập nhật `t`. Sau đó nạp khối kế tiếp.
  - Nút **"Hoàn tác"** khôi phục trạng thái trước lần "Xong khối" gần nhất (lưu ảnh chụp trong `n2tv:undo`).
- **Đánh dấu từng từ** (cả 3 tab):
  - **Điện thoại**: vuốt ngang trên dòng. Vuốt trái = chưa thuộc (khi kéo, nền `--bad-soft` lộ ra kèm ✗); vuốt phải = thuộc (`--ok-soft`, ✓).
    - Ngưỡng 70px hoặc 25% chiều rộng.
    - Chỉ bắt vuốt khi |dx| > |dy| và |dx| > 10px. Đặt `touch-action: pan-y` để cuộn dọc vẫn mượt.
    - Rung nhẹ bằng `navigator.vibrate?.(10)`.
  - **Chạm vào thân dòng**: nếu đang che cột thì lật (hiện) các ô bị che của dòng đó. Nếu tùy chọn **"Lật = chưa thuộc"** đang bật (mặc định bật) thì đánh đỏ luôn. Nếu không che cột nào thì chạm = bật/tắt đỏ.
  - **Nút nhỏ cuối dòng**: ✗ (bật/tắt đỏ), ▾ (chi tiết). Trên máy tính, khi rê chuột thì hiện thêm ✓.
  - **Chi tiết** mở ngay dưới dòng, gồm: Đồng nghĩa, Trái nghĩa, Liên quan, Cách dùng, Nghĩa khác (`mx`), Nguồn (tên sách + STT), Đã ra đề (các chip link) và nút 🔊.
  - **Hiển thị trạng thái**: dòng thuộc mờ đi (opacity khoảng .5) và có vạch trái `--ok`. Dòng đỏ có nền `--bad-soft`, vạch trái `--bad` và huy hiệu "×miss" khi miss ≥ 2. Từ có `de` loại "a" có một nhãn nhỏ "đề" (title liệt kê các kỳ).

## Che cột (tự kiểm khi quét)
- 4 công tắc **Che: [Kanji] [Đọc] [Hán Việt] [Nghĩa]**, kèm các chip mẫu nhanh:
  - "Xem hết": không che gì.
  - **"Đoán nghĩa"** (mặc định): che Nghĩa + Hán Việt.
  - "読み 問題1": che Đọc + Hán Việt + Nghĩa.
  - "表記 問題2": che Kanji + Hán Việt. Với từ chỉ có kana thì vẫn hiện `w`.
  - "言い換え 問題5": che Nghĩa + Hán Việt và hiện dòng/cột Đồng nghĩa.
- Ô bị che hiển thị thành thanh mờ (nền `--surface-2`, chữ ẩn) và giữ nguyên bố cục.
  - Máy tính: rê chuột vào ô thì hiện tạm, không tính đỏ.
  - Điện thoại: chạm dòng như mục trên.

## Bố cục hiển thị: [Bảng] [Lưới]
- **Bảng, máy tính (≥ 1000px):**
  - Cột: Từ (chữ lớn, khoảng 1.35rem, `.ja`) | Đọc | Hán Việt (nhỏ, `--muted`) | Nghĩa | Đồng nghĩa (chỉ khi rộng ≥ 1200px hoặc mẫu 言い換え) | các nút.
  - Header dính ngay dưới topbar.
  - Dòng gọn (padding dọc khoảng 6px), một màn hình thấy khoảng 15–20 từ.
- **Bảng, điện thoại (< 760px):**
  - Mỗi từ là một khối 2 dòng: dòng 1 = Từ (lớn) + Đọc + HV (nhỏ); dòng 2 = Nghĩa (tối đa 2 dòng, có ellipsis).
  - Mẫu 言い換え thêm một dòng đồng nghĩa.
  - Tuyệt đối không cuộn ngang.
- **Lưới:**
  - Mỗi ô chỉ hiện "mặt trước" = trường đầu tiên không bị che trong `[w, r, m]`.
  - Số cột: điện thoại 3–4 cột (tự co theo độ dài chữ), máy tính khoảng 8 cột.
  - Chạm ô: ô mở rộng hiện các trường còn lại, và đánh đỏ nếu "Lật = chưa thuộc" bật. Chạm lần nữa thì đóng.
  - Màu đỏ/thuộc giống dòng của Bảng.

## Trượt tự động (quét thụ động; nút ▶ hoặc phím A; chỉ ở Bảng)
- Lần lượt từng dòng được làm tiêu điểm trong S giây. S chọn trong 1 · 1.5 · 2 · 3 · 5, mặc định 2, lưu lại.
- Trang cuộn mượt để dòng tiêu điểm nằm ở khoảng 35% chiều cao khung nhìn. Dòng tiêu điểm nổi bật bằng `--accent-soft`.
- Nếu đang che: các ô che của dòng tiêu điểm tự hiện sau 0.6·S giây, để người dùng kịp tự nhớ trước.
- Khi đang chạy:
  - Nút lớn ✗ trên thanh dưới (hoặc phím X) đánh đỏ dòng tiêu điểm mà không dừng.
  - Chạm vào danh sách hoặc bấm Space để tạm dừng / chạy tiếp.
- Cuối khối: dừng lại và làm nút "Xong khối" nổi bật lên.
- Tùy chọn 🔊 "Đọc to": dùng `speechSynthesis`, `lang ja-JP`, đọc `r`. Chỉ hiện tùy chọn khi có giọng ja. Nút 🔊 trong chi tiết dùng chung hàm này.
- Có `prefers-reduced-motion` thì cuộn không smooth.

## Phạm vi, lọc, thứ tự (thanh bên trên máy tính; ngăn cài đặt trên điện thoại)
- **Sách**: chip bật/tắt, chọn được nhiều; hiện số từ.
  - Mặc định bật M2 + T25 (sách N2). T30 và M1 tắt, ghi chú "N1 – nâng cao".
  - Trạng thái thuộc/chưa thuộc dùng chung cho mọi sách.
- **Lọc thêm** (Quét mới và Tra cứu): "Có trong ≥ 2 sách", "Đã ra đề thật" (`de` có loại "a"), "Katakana" (`w` toàn katakana/ー).
- **Thứ tự** (Quét mới và Tra cứu):
  - "Theo sách": thứ tự trong `words`.
  - "Trộn": xáo cố định theo hạt giống `n2tv:seed`, có nút đổi hạt giống.
  - "Nhiều sách trước".
  - "Đã ra đề trước".
- **Cỡ khối**: 30 / 50 / 100.
- Đổi phạm vi, lọc hoặc thứ tự thì hỏi xác nhận nếu khối hiện tại đã có đánh dấu, rồi dựng lại khối.

## Tiến độ và kế hoạch
- Thanh bên, hoặc trên điện thoại là một dòng tóm tắt nhỏ, có chi tiết trong ngăn cài đặt.
- Trong phạm vi đang chọn: Đã quét x / y (thanh tiến độ), Thuộc, Chưa thuộc.
- Hôm nay: số từ đã quét, số từ đã ôn. Log trong `n2tv:log` = `{"YYYY-MM-DD": {q, o}}`, tính theo giờ máy.
- Kế hoạch:
  - Ngày thi 06/12/2026 (giờ địa phương).
  - D = số ngày từ hôm nay đến 05/12 tính cả hôm nay (tối thiểu 1).
  - Hiện "Còn X ngày · nên quét ~K từ/ngày", với K = ceil(số từ chưa quét / D).
  - Sau ngày thi thì hiện "Đã qua kỳ thi".

## Tìm kiếm
- Ô tìm trên topbar. Trên điện thoại là nút 🔍, bấm mới mở ô.
- Gõ vào thì chuyển sang tab Tra cứu và lọc theo `w`, `r`, `hv`, `m`, `syn`.
- Không phân biệt dấu tiếng Việt (NFD bỏ dấu, đ→d, chữ thường). Coi katakana và hiragana như nhau.
- Debounce 150ms. Phím "/" để vào ô tìm.

## Phím tắt (máy tính; nút "?" mở bảng phím tắt)
| Phím | Tác dụng |
| --- | --- |
| ↓ / J, ↑ / K | Di chuyển dòng tiêu điểm |
| Space | Lật dòng tiêu điểm; khi đang trượt thì dừng / chạy tiếp |
| X hoặc 2 | Đánh chưa thuộc |
| D hoặc 1 | Đánh thuộc |
| Enter | Mở chi tiết |
| N | Xong khối |
| A | Bật/tắt trượt tự động |
| [ ] | Đổi tốc độ trượt |
| / | Vào ô tìm |
| Esc | Đóng |

## Chuyển tiến độ máy tính ↔ điện thoại (localStorage không tự đồng bộ)
Mục "Chuyển máy" trong cài đặt:
- **"Tạo link"**:
  - Mã hóa trạng thái theo thứ tự `words`: mỗi từ 1 byte = `s | (min(miss,63) << 2)`.
  - Nén RLE cho các đoạn byte lặp, rồi đổi sang base64url.
  - Link = URL trang (bỏ hash) + `#nhap=<v>.<mã>`.
  - Nút "Chép" dùng `navigator.clipboard`, có dự phòng textarea chọn sẵn. Có thêm nút "Chia sẻ" (`navigator.share`) nếu trình duyệt hỗ trợ.
- **Mở link có `#nhap=`**: hiện hộp chọn "Gộp" / "Thay hẳn" / "Hủy".
  - Luật Gộp cho từng từ: nếu một bên là 0 thì lấy bên kia; nếu cả hai khác 0 và khác nhau thì lấy 2; `miss` lấy max; `t` = bây giờ.
  - Nếu sai `v` thì báo "Dữ liệu từ vựng khác phiên bản — tải lại trang ở cả hai máy rồi tạo link mới".
  - Xử lý xong thì xóa hash.
- **"Tải file sao lưu"** (.json qua Blob) và **"Nhập file"**. File này chứa nguyên `n2tv:st`.
- Mọi hàm pack/unpack/merge là hàm thuần, nằm trong `N2TVCORE`.

## Điều hướng và bố cục
- **Máy tính (≥ 1000px):**
  - Topbar: brand "Ôn thi N2" (link `../index.html`) · "Từ vựng" · 3 tab · ô tìm · ◐.
  - Thanh bên trái khoảng 270px, dính khi cuộn: phạm vi, lọc, thứ tự, che cột, cỡ khối, "Lật = chưa thuộc", tiến độ, chuyển máy.
  - Phần chính:
    - Đầu khối: "Khối 3 · 50 từ · còn 1.240 từ chưa quét", chip mẫu che, công tắc Bảng/Lưới, nút ▶.
    - Danh sách từ.
    - Chân khối: nút lớn "Xong khối →" và nút "Hoàn tác".
- **Điện thoại (< 760px):**
  - Topbar gọn: ← (về cổng) · 3 tab dạng segmented · 🔍 · ⚙.
  - Ngay dưới topbar: một hàng chip cuộn ngang (mẫu che + Bảng/Lưới).
  - Thanh dưới cố định, chừa `env(safe-area-inset-bottom)`: ▶/⏸ · tốc độ · ✗ (to, chỉ hiện khi đang trượt) · "Xong khối →" (primary).
  - ⚙ mở bottom sheet chứa toàn bộ nội dung thanh bên.
  - Vùng chạm ≥ 40px. Không cuộn ngang.
- **760–999px**: giống điện thoại nhưng danh sách dạng bảng; cài đặt nằm trong ngăn kéo.
- **Lần đầu vào trang**: hiện một dải hướng dẫn ngắn, đóng được (nhớ bằng `n2tv:help`): "Lướt mắt cả khối · chạm hoặc vuốt trái từ chưa chắc · bấm Xong khối: còn lại tính là thuộc · tab Ôn từ sai chỉ còn từ đỏ."
- **In**: nút "In từ chưa thuộc" gọi `window.print()`. CSS `@media print` in danh sách `s=2` trong phạm vi thành bảng gọn (w, r, hv, m) và ẩn điều hướng.

## Hiệu năng
- Chỉ dựng DOM cho khối hiện tại (≤ 100 dòng). Riêng tab Tra cứu cũng phân trang theo khối.
- Lọc và sắp xếp 6.000 từ phải dưới 50ms. Dùng ủy quyền sự kiện (event delegation) trên vùng danh sách.
- Không dựng lại cả danh sách khi chỉ đổi trạng thái một từ.

## Thứ tự ưu tiên (mỗi bước chạy được rồi mới sang bước sau)
1. Bảng + khối + đánh dấu + Xong khối/Hoàn tác + tab Ôn từ sai + che cột + bố cục điện thoại + vuốt.
2. Phạm vi / lọc / thứ tự / tìm kiếm / tiến độ và kế hoạch.
3. Trượt tự động.
4. Lưới.
5. Chuyển máy.
6. Phím tắt, in, đọc to.

## Kiểm thử bắt buộc trước khi báo xong
1. `node "_kiem\test_tv.js"`: nạp `data\tuvung.js` + `assets\tv.js` bằng `vm` (window/document giả tối thiểu, hoặc tv.js chỉ chạm DOM khi `document` có thật). Các phần phải kiểm:
   - Chuẩn hóa tìm kiếm: bỏ dấu, coi kata và hira như nhau.
   - pack → unpack ra đúng như cũ, trên trạng thái ngẫu nhiên cho toàn bộ từ.
   - merge đúng luật.
   - Hàng đợi Quét mới / Ôn từ sai đúng phạm vi, lọc và thứ tự.
   - K/ngày đúng khi giả ngày 29/11, 05/12, 06/12 và 07/12.
2. `node "_kiem\chup.js"`: chạy Edge headless.
   - Đường dẫn Edge: `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`. Cờ: `--headless=new --disable-gpu --hide-scrollbars --user-data-dir=<_kiem\.edge_tmp>`. Chụp xong thì xóa thư mục tạm.
   - Lưu ảnh vào `_kiem\shots\`:
     - máy tính 1366×900: Quét mới (mẫu "Đoán nghĩa"), một dòng mở chi tiết, Lưới, tab Ôn từ sai;
     - điện thoại 390×844: Bảng, Lưới, ngăn cài đặt đang mở;
     - máy tính chế độ tối.
   - Được thêm tham số demo, ví dụ `?demo=chitiet`, `?demo=caidat`, `?demo=sai` (tạo vài trạng thái giả), để mở sẵn trạng thái khi chụp. Ở chế độ demo không ghi localStorage.
   - **Tự xem lại ảnh** và sửa lỗi bố cục (chữ tràn, chồng lấn, cuộn ngang, nút bị che) trước khi báo.
   - Dùng thêm `--dump-dom` để chắc trang dựng được số dòng đúng bằng cỡ khối.
   - Nếu sandbox không chạy được Edge thì ghi rõ trong báo cáo; Opus sẽ chạy.

## Báo cáo cuối (file -o)
Liệt kê file đã tạo, phần đã làm và phần chưa làm, output test (dán nguyên), danh sách ảnh đã chụp, và các chỗ làm khác spec kèm lý do.
