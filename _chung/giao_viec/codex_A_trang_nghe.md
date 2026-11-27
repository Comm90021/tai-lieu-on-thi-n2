Bạn là thợ code A (Codex). Làm việc tự chủ tới khi xong, KHÔNG hỏi lại; gặp chỗ mơ hồ thì tự chọn phương án hợp lý và ghi vào báo cáo. Cuối cùng in báo cáo ≤ 60 dòng.

# Nhiệm vụ: trình phát dùng chung + trang web tĩnh "Luyện nghe N2"
聴解 đề thật JLPT N2, 32 kỳ 2010–2026. Người dùng thi ngày 06/12/2026, nghe đang yếu, cần xong nhanh để luyện. Dữ liệu thật (audio cắt theo từng câu + script + đáp án + dịch) đang được làm song song — bạn làm trang với **dữ liệu giả (mock)** đúng hợp đồng, khi dữ liệu thật về chỉ cần build lại.

Máy Windows, PowerShell 5.1 (KHÔNG có `&&`, dùng `;`). Python 3.14: `py -I -X utf8 <file.py>`; viết script ra file. Node v24 có sẵn. Không thư viện/CDN ngoài (chạy offline qua `file://`).

Có thể đã có file làm dở của thợ trước trong vùng của bạn — xem qua, dùng lại nếu tốt, không thì ghi đè.

## Đọc trước (bắt buộc)
1. `d:\N2\_chung\HOP_DONG.md` — hợp đồng chung: quyền ghi, dữ liệu dạng `.js` (không fetch), định tuyến hash, localStorage `n2nghe:`, **schema dữ liệu trang nghe ở mục 4** (tuân thủ tuyệt đối, kể cả phần trộn bản dịch Gemini từ `build\gemini\<exam_id>.vi.json`), in PDF `?print=1`.
2. `d:\N2\_chung\base.css` — token màu/chữ + lớp dùng chung. Không sửa; thiếu gì viết trong `player.css`/`app.css`.

## Quyền ghi (chỉ ở đây)
- `d:\N2\_chung\player.js`, `d:\N2\_chung\player.css`
- `d:\N2\_xu_ly_nghe\scripts\build_web.py`, `d:\N2\_xu_ly_nghe\scripts\check_web.js`
- `d:\N2\_xu_ly_nghe\build\mock\`
- `d:\N2\Luyen nghe N2\` (mọi thứ TRỪ `audio\`; ngoại lệ được tạo `audio\mock\`)
Không đụng `d:\N2\_xu_ly_nghe\raw\` và các script khác trong `_xu_ly_nghe\scripts\` (thợ khác đang làm).

## 1. `player.js` — lớp `N2Player` (dùng lại được)
Bọc 1 `<audio>`. API: `load(src, {answerGap})`, `play()`, `pause()`, `toggle()`, `seekBy(sec)`, `setRate(r)` (0.75/0.9/1/1.1/1.25, lưu localStorage), `setA()`, `setB()`, `clearLoop()` (lặp A–B), `skipGap` (bật thì tới `duration - answerGap` sẽ dừng/chuyển tiếp, khỏi chờ khoảng lặng làm bài), `playlist([src…], {onTrack})` (phát nối nhiều file — chế độ nghe liền như thi thật), sự kiện `ontime/onended/onerror`. Giao diện gọn (`player.css`): ▶/⏸, lùi 3s, tới 3s, thanh tiến độ kéo được, thời gian, tốc độ, A–B, "bỏ qua khoảng lặng". Phím tắt (khi không gõ trong ô nhập): Space phát/dừng, ←/→ ±3s, `A` đặt A rồi B, `L` bỏ lặp, `S` đổi tốc độ, `R` nghe lại từ đầu. File thiếu → báo "Chưa có audio cho câu này".

## 2. Trang `d:\N2\Luyen nghe N2\index.html` + `assets\app.js` + `assets\app.css`
- **Trang chủ** `#/`: đếm ngược tới 06/12/2026; danh sách kỳ (mới nhất trước) với trạng thái dữ liệu (`status`: audio/script/đáp án/dịch — kỳ chưa có audio thì làm mờ, ghi "đang chuẩn bị"), tiến độ (đã làm x/y, đúng %); khu "Luyện theo dạng" (課題理解, ポイント理解, 概要理解, 即時応答, 統合理解 kèm tên Việt); lối vào "Câu đã sai".
- **Kỳ** `#/ky/<id>`: các mondai, mỗi mondai là dãy ô số câu (chưa làm / đúng / sai). Nút "Nghe liền như thi thật".
- **Luyện từng câu** `#/ky/<id>/m<n>/<no>` (màn chính, làm kỹ):
  - Trình phát ở trên (dính khi cuộn).
  - `question_ja` + phương án dạng nút lớn (với 問題3/4 phương án nằm trong audio: trước khi trả lời chỉ hiện ①②③④, hiện chữ phương án SAU khi trả lời).
  - Chọn → tô đúng/sai, lưu `n2nghe:ans:<itemId>` = {chọn, đúng, lần, thời gian}; câu sai tự vào "Câu đã sai".
  - **Script khóa tới khi trả lời** (hoặc bấm "Xem script luôn"). Mở: từng dòng nhãn `sp` (màu khác nhau theo người nói) + `ja` (chữ Nhật lớn) + `vi` (ẩn/hiện được). "Vì sao đúng" (`explain_vi`), "Bẫy" (`traps_vi`), "Từ vựng" (bảng `w`/`r`/`vi`) — gấp/mở. Trường rỗng thì ẩn, ghi chú nhỏ "chưa có bản dịch".
  - Câu trước/sau; phím `N`/`P`.
- **Theo dạng** `#/dang/m<n>`: mọi câu dạng đó qua các kỳ có dữ liệu; "Luyện ngẫu nhiên 10 câu", "Luyện các câu chưa làm".
- **Nghe liền như thi thật** `#/thi/<id>`: `playlist` nối `intro_audio` + các câu theo thứ tự (không bỏ khoảng lặng); màn chỉ có phiếu trả lời ô tròn theo mondai; không hiện script. Hết bài hoặc "Nộp" → điểm theo mondai + danh sách câu sai có link sang màn luyện.
- **Câu đã sai** `#/sai`: theo kỳ/dạng; bỏ khỏi danh sách khi làm lại đúng 2 lần liên tiếp.
- **In** `?print=1#/ky/<id>`: toàn kỳ: câu hỏi, phương án, đáp án, script Nhật + dịch, giải thích; mở hết; ngắt trang theo mondai; không có trình phát.
- Nút sáng/tối theo hợp đồng. `<title>`: "Luyện nghe N2".
- Tải chậm: `data/index.js` lúc đầu; `data/<id>.js` khi cần (chèn thẻ script). "Theo dạng"/"Câu đã sai" nạp nhiều kỳ tuần tự, có chỉ báo đang tải.
- Giao diện đẹp, thoáng như app học tốt; chỉ dùng biến màu; 1 cột trên điện thoại.

## 3. `build_web.py`
`py -I -X utf8 d:\N2\_xu_ly_nghe\scripts\build_web.py [--mock]`:
- Đọc mọi `d:\N2\_xu_ly_nghe\build\items\*.json` (hoặc `build\mock\*.json` với `--mock`); trộn `build\gemini\<exam_id>.vi.json` nếu có (theo hợp đồng); kiểm tra schema (cảnh báo rõ, không dừng vì trường tùy chọn rỗng); kiểm tra file audio tồn tại (cảnh báo nếu thiếu).
- Ghi `Luyen nghe N2\data\<id>.js` và `data\index.js`.
- Chép `d:\N2\_chung\base.css`, `player.js`, `player.css` vào `Luyen nghe N2\assets\`.

## 4. Dữ liệu giả
- `build\mock\n2-mock-a.json`, `n2-mock-b.json`: đủ 5 mondai, số câu như đề thật (m1:5, m2:5, m3:5, m4:12, m5:4 với câu 3 là `3-1`,`3-2` chung audio); 1 kỳ đủ dịch, 1 kỳ `status.vi=false`. Script giả phong cách đề N2 (ナ: 会社で男の人と女の人が話しています… / 男 / 女), ngắn.
- Audio giả: Python chuẩn `wave` + `math` tạo WAV 8–15 giây tiếng bíp nhỏ + 4 giây im lặng cuối (`answer_gap: 4`) vào `Luyen nghe N2\audio\mock\`.

## 5. Kiểm tra trước khi báo cáo
1. `build_web.py --mock` chạy sạch.
2. `node d:\N2\_xu_ly_nghe\scripts\check_web.js`: `vm` parse mọi `data\*.js`, `assets\app.js`, `player.js`; tách hàm thuần (chấm điểm, cập nhật danh sách sai) và test bằng Node.
3. Edge headless: `--dump-dom` để chắc trang dựng đúng sau JS; chụp ảnh `--screenshot` (1366×900 và 390×844): trang chủ, màn luyện từng câu (trước/sau trả lời — có thể thêm `?demo=answered` chỉ dùng để thử), màn thi thật. Lưu ở `d:\N2\_xu_ly_nghe\build\mock\shots\`. Lệnh mẫu:
   `& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless --disable-gpu --hide-scrollbars --window-size=1366,900 --virtual-time-budget=6000 --screenshot="<png>" "file:///d:/N2/Luyen%20nghe%20N2/index.html#/ky/n2-mock-a/m1/1"`

## Báo cáo cuối
File đã tạo; API player; cách build; ảnh chụp; điều thợ dữ liệu cần biết; điều chưa làm được.
