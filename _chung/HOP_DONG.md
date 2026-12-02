# Hợp đồng chung — JLPT N2 · 32 đề web (gộp 27/11/2026)

Áp dụng cho mọi thợ (Sonnet, Haiku, Gemini, Codex). Giữ tên trường, token và thư mục. Ghi đề xuất thay đổi vào báo cáo.

## 1. Thư mục và quyền ghi

| Vùng | Ai ghi |
|---|---|
| `d:\N2\_chung\base.css` | Opus (khóa) |
| `d:\N2\_chung\player.js`, `player.css` | Sonnet A |
| `d:\N2\_chung\xuat_pdf.ps1` | Sonnet B |
| `d:\N2\Luyen nghe N2\` | Lưu nguyên bản cũ để Opus duyệt |
| `d:\N2\_xu_ly_nghe\scripts\build_web.py` | Sonnet A |
| `d:\N2\_xu_ly_nghe\scripts\` (còn lại), `build\` | Sonnet C / Haiku |
| `d:\N2\_xu_ly_nghe\raw\` | Haiku |
| `d:\N2\_xu_ly_v2\scripts\render_web.py` | Sonnet B |
| `d:\N2\JLPT N2 - 32 đề web\` | Trang gộp. `render_web.py` sinh dữ liệu đọc, `build_web.py` sinh `data\nghe\`. |

Trang gộp mở trực tiếp bằng `file://`:

```
index.html
assets\base.css, player.js, player.css (chép từ _chung khi build)
assets\core.js, doc.js, nghe.js, lam.js, app.js, app.css
data\index.js, <id>.js, du_doan.js    (đọc)
data\nghe\index.js, <id>.js          (nghe)
audio\…, pdf\…
```

## 2. Quy ước kỹ thuật

- JS thuần ES2020, chạy offline bằng script thường. Không fetch/XHR, CDN, thư viện hoặc ES module.
- Đọc dùng `window.N2DATA`, nghe dùng `window.N2NGHE`. Mỗi index gán `__index`, mỗi file kỳ gán `[exam_id]`. Nạp chậm bằng thẻ script. Mã dùng chung qua `N2APP`, trình phát qua `N2Player`.
- Hash đọc `#/de/<id>/<sec>[/<no>]` (gồm tab `choukai`), `#/dang/<kind>`, `#/tim?q=...`, `#/sao`. Hash nghe `#/ky/<id>/m<n>/<no>`, `#/dang/m<n>`, `#/thi/<id>`. `#/ky/<id>` chuyển sang tab nghe, giữ route cũ khi in.
- Hash chung `#/`, `#/sai`, `#/boc`, `#/lam/<set>[/doc|/nghe]`. Mã bốc `b~<14 mục đọc>~<5 mục nghe>` dùng YYMM hoặc x, phân cách bằng dấu chấm.
- Bọc mọi thao tác localStorage trong try/catch. Giữ các khóa `n2de:` và `n2nghe:` cũ. Chủ đề dùng `n2de:theme`, đọc khóa nghe cũ khi cần.
- Khóa mới `n2de:boc:opt`, `n2de:boc:list` (30 bộ), `n2de:lam:<set>:doc|nghe` (bài dở), `n2de:kq:<set>` (các lần nộp), `n2de:ans:<qid>` (lịch sử câu đọc, cùng định dạng với nghe).
- Vòng luyện nghe có điểm (28/11/2026, `nghe.js`): `n2nghe:vong:<examId>` = `{t0, picks:{itemId: so}, logged}` (lần chọn đầu trong vòng mới tính; tạo lần đầu thì seed từ `ans:`), `n2nghe:vonglog:<examId>` = mảng ≤ 20 `{t, ok, done, max, sc, partial}` mới nhất trước. Điểm /60 = `round(ok/max*60)`, nhãn điểm liệt 19 chỉ hiện khi xong vòng. Hàm thuần `scaled60`, `roundScore` (test: `_chung\kiem_web\test_nghe_vong.js`).
- `exam_id` dạng `n2-YYYY-MM` (trùng Super Shiken). Kỳ hiển thị “7/2026”. Giao diện tiếng Việt, nội dung đề giữ tiếng Nhật.
- In/PDF qua `xuat_pdf.ps1` và Edge headless. Dùng `?print=1#/de/<id>` cho đọc và `?print=1#/ky/<id>` cho nghe. Hiện toàn bộ đề, mở hết lời giải, ẩn điều hướng và ngắt trang theo phần đọc hoặc 問題 nghe.

### Bổ sung route và lưu tiến độ (02/12/2026)

- `#/lamlai/<id>` mở kết quả lần nộp đọc hoặc nghe, gồm cả đề bốc. Khóa hiện có `n2de:kq:<set>` chứa mảng mới nhất trước. Mỗi lần nộp bổ sung `id` duy nhất và `picks: { [qid]: so }` vào các trường `t, part, ok, max, per, sc, sec`. Mã bộ đề nằm ở hậu tố khóa. Khi nộp, giữ tổng cộng 30 lần mới nhất trên mọi bộ đề. Bản ghi cũ thiếu picks chỉ hiện điểm.
- `#/luyen/<exam_id>/<qid>` luyện một câu đọc. Tham số `?sai=1` di chuyển trong danh sách câu sai. Trường `lastWrong` trong `n2de:ans:<qid>` và `n2nghe:ans:<itemId>` lưu lựa chọn sai gần nhất, kể cả sau lần trả lời đúng đầu tiên. Một lần trả lời đúng đặt ngay `w=false, s=0` và giữ `lastWrong`. Trả lời sai đặt `w=true` và cập nhật `lastWrong`. Luyện đọc, nghe, ngẫu nhiên và nộp bài dùng cùng hàm `applyAnswer`. Câu bỏ trống khi nộp giữ lịch sử cũ.
- Lần nộp qua route cũ `#/lam/sai` lưu thêm `qids` trong `n2de:kq:sai` để dựng lại đúng bộ câu ban đầu, kể cả câu bỏ trống và câu đã luyện đúng sau đó.
- `#/luyen` chọn phần để bốc câu. `#/luyen/ngau-nhien/<phần>` bắt đầu phiên và chuyển sang route câu đọc hoặc nghe kèm `?nn=<phần>`. Mã phần gồm `doc`, `moji`, `bunpou`, `dokkai`, `ngon-ngu` (moji + bunpou), `nghe`, `m1`–`m5` và `tron` (đọc + nghe). Dùng số câu theo phần từ hai chỉ mục, nạp đề chứa câu vừa bốc và chỉ dùng kỳ thật. Lịch câu và lần trả lời đầu của từng câu nằm trong bộ nhớ phiên. Luyện nghe ngẫu nhiên cập nhật `ans:` và điểm phiên.
- `#/sai` chỉ dựng tab đang chọn, lưu ở `n2de:sai:tab` (`doc` hoặc `nghe`). Thẻ thu gọn và lọc theo phần. “Đã hiểu” đặt `w=false, s=0` trên bản ghi `ans:` hiện có, giữ lựa chọn và lịch sử điểm. Trang câu sai giữ dấu trong phiên trang để có thể bỏ đánh dấu, rồi ghi khi đổi route hoặc rời tài liệu. Màn luyện ghi ngay và cho phép bỏ đánh dấu tại kết quả.

### Điều hướng và luyện lại câu sai (02/12/2026, lượt 3)

- Route con giữ nguồn theo từng mục lịch sử trình duyệt. `history.state.n2nav` nhận diện mục hiện hành. `sessionStorage` với tiền tố `n2de:nav:` lưu hash đầy đủ, nhãn, vị trí cuộn và trạng thái danh sách. Mỗi lần vào `#/sai` giữ riêng tab và bộ lọc. Tab mặc định cho lần mở mới vẫn đọc từ `n2de:sai:tab`.
- Nút quay lại trên câu, bài thi và kết quả dùng nguồn đã mở màn đó. Link trực tiếp dùng trang kỳ hoặc tổng quan bộ đề. Quay về danh sách sử dụng mục lịch sử đã có. Bốc câu và chuyển bài vừa nộp sang kết quả thay mục trung gian để Back không bốc lại hay mở lại bài đã nộp.
- `?sai=1` áp dụng cho cả câu đọc và nghe. Phiên lấy các câu đang hiển thị theo tab và bộ lọc. Câu trước/tiếp kiểm tra cờ sai hiện tại, vòng qua cuối danh sách nếu còn câu chưa sửa. Đúng câu cuối mở `#/luyen/het-sai`, có đường về đúng tab và trang chủ. Việc xem lại lời giải hoặc mở lại kết quả không ghi thêm đáp án.
- Phiên bản tài nguyên giao diện là `20261202d`. Kiểm thử luồng bằng `node _chung/kiem_web/test_luong.js` với `N2_EDGE_NO_SANDBOX=1`.

## 3. Giao diện (token trong `base.css` — dùng biến, không viết mã màu cứng)

- Màu: `--bg --surface --surface-2 --text --muted --border --accent --accent-soft --ok --ok-soft --bad --bad-soft --warn --warn-soft --mark` (nền tô từ khóa).
- Chữ: `--font-ui` (Segoe UI/hệ thống, cho tiếng Việt), `--font-ja` (Yu Gothic/Meiryo, cho tiếng Nhật), cỡ `--fs-ja` (lớn hơn chữ Việt), `--fs-small`.
- Khác: `--radius`, `--gap`, `--shadow`, `--maxw`.
- Sáng/tối theo hệ thống; nút đổi chủ đề gán `document.documentElement.dataset.theme = "light"|"dark"` và lưu `localStorage`.
- Lớp dùng chung có sẵn trong `base.css`: `.wrap` (khung giữa trang), `.card`, `.btn`, `.btn.primary`, `.btn.ghost`, `.chip`, `.chip.on`, `.ja` (chữ Nhật), `.vi` (dịch), `.muted`, `.ok`, `.bad`, `.grid`, `.row`, `.stack`, `.topbar`, `.sidebar`, `.kbd`, `details.fold` (khối gấp/mở).
- Nguyên tắc: thoáng, ít viền, nội dung là chính; đáp án đúng nổi bật bằng `--ok`; phần giải thích gấp lại mặc định; bố cục 1 cột trên điện thoại (< 760px), có thanh bên trên màn rộng.

## 4. Dữ liệu trang nghe (`_xu_ly_nghe\build\items\<exam_id>.json` → `JLPT N2 - 32 đề web\data\nghe\<exam_id>.js`)
```json
{
  "id": "n2-2026-07", "ky": "2026-07", "label": "7/2026",
  "status": {"audio": true, "script": true, "answers": true, "vi": false},
  "mondai": [
    {"n": 1, "kind": "課題理解", "kind_vi": "Hiểu vấn đề",
     "intro_audio": "audio/2026-07/m1-intro.mp3",
     "instr_ja": "問題1では、まず質問を聞いてください。…",
     "items": [
       {"id": "n2-2026-07-m1-1", "no": "1",
        "audio": "audio/2026-07/m1-1.mp3", "dur": 95.2, "answer_gap": 12.0,
        "question_ja": "女の人はこのあと何をしなければなりませんか。",
        "options": [{"so": 1, "text": "…", "vi": "…", "img": null}],
        "answer": 3,
        "script": [{"sp": "ナ", "ja": "会社で男の人と女の人が話しています。…", "vi": "…"},
                   {"sp": "男", "ja": "…", "vi": "…"}],
        "explain_vi": "…", "traps_vi": "…",
        "vocab": [{"w": "締め切り", "r": "しめきり", "vi": "hạn chót"}]}
     ]}
  ]
}
```
- `sp`: `ナ` (người dẫn), `男`, `女`, hoặc tên/nhãn khác đúng như script (`男1`, `女2`…).
- `answer_gap`: số giây khoảng lặng làm bài ở cuối file (để nút "bỏ qua khoảng lặng").
- 問題4 (即時応答): `options` lấy từ script (3 phương án đọc trong audio), `question_ja` là câu nói đầu. 問題3/問題4 thường không in phương án trong đề — phương án nằm trong audio/script.
- 問題5 câu 3 có 2 câu hỏi dùng chung 1 audio: `no` = `"3-1"`, `"3-2"`, cùng `audio`.
- Trường `vi`, `explain_vi`, `traps_vi`, `vocab` có thể rỗng khi chưa làm (`status.vi=false`) — giao diện phải hiển thị được.
- `data/nghe/index.js`: `{exams: [{id, ky, label, counts: {m1:5, m2:6, ...}, status}], kinds: [{n, kind, kind_vi}]}`.
- **Bản dịch/giải thích của Gemini** nằm riêng ở `d:\N2\_xu_ly_nghe\build\gemini\<exam_id>.vi.json` dạng `{item_id: {script_vi: [...], options_vi: [...], explain_vi, traps_vi, vocab: [...]}}`. `build_web.py` trộn vào items khi dựng (khớp theo `item_id`, `script_vi[i]` → `script[i].vi`, `options_vi[i]` → `options[i].vi`), rồi đặt `status.vi = true` nếu mọi item có `explain_vi`.

## 5. Dữ liệu trang 32 đề
Nguồn `d:\N2\_xu_ly_v2\build\final\<exam_id>.json` (sections → mondai → qs → phuong_an). `render_web.py` giữ nguyên nội dung, chỉ chuyển định dạng + sửa lỗi đã biết; sinh thêm `data/index.js` (danh sách đề, danh sách dạng bài, chỉ mục tìm kiếm gọn).

## 6. Trang từ vựng `d:\N2\Tu vung N2\` (29/11/2026)
- Nguồn: 4 bảng markdown 9 cột trong `d:\N2\tu vung\` (Mimikara_N2.md = M2, 2500TANGO_N2.md = T25, TANGO_3000.md = T30 [はじめての N1 単語3000], 1170_MIMIKARA_N1.md = M1). PDF gốc không đẩy lên git (.gitignore).
- Dựng: `py -I -X utf8 d:\N2\_xu_ly_tuvung\build_tuvung.py` → `Tu vung N2\data\tuvung.js` = `window.N2TV = {v, built, books[{key,name,lv,n}], exams{id:label}, cols, words[[w,r,hv,m,syn,ant,rel,use,mx,src,de]]}`. Gộp trùng theo khóa `w|r` (ưu tiên M2 > T25 > T30 > M1). `de` = `[examId, qno, mondai 1–6, "a"|"o"]` khớp tuyệt đối với từ được hỏi / phương án trong 文字・語彙 của 32 đề (`data\*.js` trang 32 đề). Link câu gốc `../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/de/<id>/moji/<qno>`.
- Trang: `index.html`, `assets\base.css` (chép từ `_chung`), `assets\tv.css`, `assets\tv.js` (hàm thuần trong `window.N2TVCORE`). Kiểm: `node "Tu vung N2\_kiem\test_tv.js"`, `node "Tu vung N2\_kiem\chup.js"`. `_kiem\` không đăng lên Pages.
- Bản 2 (29/11 tối, người dùng bỏ chia khối): MỘT danh sách cuộn liền, dựng ảo (cao dòng cố định), mặc định bật cả 5 nguồn; lọc Tất cả / Từ đỏ / Chưa lướt; chi tiết ở panel phải (máy tính) / bottom sheet (điện thoại); thanh kéo nhanh; trượt tự động liền mạch.
- Bản 3 (30/11, Codex M — người dùng chê cắt chữ, phải bấm mới thấy mục, vuốt ngang, không phóng to): bố cục **Thẻ** mặc định = mỗi từ một thẻ cao theo nội dung, hiện đủ Đồng nghĩa/Trái nghĩa/Liên quan/Cách dùng/Nghĩa khác/Đã ra đề/Nguồn, chữ xuống dòng; dựng ảo theo chiều cao từng hàng (ước lượng → đo → mảng cộng dồn `tops`, tìm nhị phân; bù `scrollTop` khi hàng trên vạch đọc đổi cao). Bảng và Lưới giữ panel chi tiết. Bỏ hẳn vuốt ngang (đánh dấu bằng ✓/✗/phím). `prefs.layout` `'card'` (mặc định) | `'table'` | `'grid'`; `prefs.fields` bitmask (Hán Việt, Đồng nghĩa, Trái nghĩa, Liên quan, Cách dùng, Nghĩa khác, Đã ra đề, Nguồn; mặc định bật hết; nút Đầy đủ/Gọn); `prefs.scale` 0.85 | 1 | 1.15 | 1.3 | 1.5 (A−/A+). `prefsVersion < 3` → đặt một lần `layout='card'`, `preset='all'`, `mask=0`, giữ sách/thứ tự/tiến độ. Điện thoại: preset che là `<select>`, không phần tử nào cuộn ngang. `index.html` gắn `?v=` vào base.css/tv.css/tv.js (ngày sửa) và tuvung.js (= `N2TV.v`): sửa file nào thì đổi `?v=` của file đó, nếu không điện thoại dùng bản cũ trong bộ nhớ đệm.
- localStorage tiền tố `n2tv:`: `st` = `{"w|r": [s, miss, t]}` (s 0 chưa lướt · 1 thuộc · 2 chưa thuộc · 3 đã lướt — tự đặt khi dòng đi qua vạch đọc 35%), `pos` (vị trí theo khóa danh sách), `log` = `{"YYYY-MM-DD": {q, o}}`, `seed`, `help2`, `prefs`. Bỏ `blk`, `undo`. Chủ đề dùng chung `n2de:theme`. Link chuyển máy `#nhap=<v>.<mã>` (1 byte/từ theo thứ tự `words`, RLE + base64url; chỉ hợp lệ khi cùng `v`; gộp ưu tiên 2 > 1 > 3).
- Trắc nghiệm (02/12/2026). Route `#tn` mở màn luyện trong trang Từ vựng. Thoát về vị trí quét trước đó. Dùng chung `prefs.scale` và `st`; trả lời sai đặt `s=2`, “Đã hiểu” đặt `s=1`. “Ưu tiên” lấy từ thuộc sách N2, từng là đáp án đề thật (`de` có loại `"a"`) hoặc đang đỏ. Trọng số cơ sở 1, nhân 3 nếu đã ra đề và nhân 3 nếu đỏ. Nguồn khác dùng riêng từ đỏ, từ đã ra đề hoặc các sách đang bật.
- Dựng ngân hàng bằng `py -I -X utf8 d:\N2\_xu_ly_tuvung\build_tracnghiem.py` sau mỗi lần đổi `N2TV.v`. Script chỉ dùng `data/tuvung.js` làm nguồn từ và cập nhật thẻ script `data/tracnghiem.js?v=<N2TN.v>` trong `index.html`. `window.N2TN = {v, src_v, doc, nghia, dong, trai}`, với `src_v = N2TV.v`. Trang báo lỗi và ẩn nút trắc nghiệm khi dữ liệu thiếu hoặc lệch phiên bản. Mỗi mảng gồm các câu `[i, đáp án, [nhiễu1, nhiễu2, nhiễu3]]`, `i` là chỉ số 0-based trong `N2TV.words`. Cách đọc lưu chuỗi kana, Nghĩa lưu chỉ số từ (đáp án là `i`), Đồng/Trái nghĩa lưu chỉ số từ khi có hoặc chuỗi tiếng Nhật khi ngoài kho.
- Sửa tay trong `_xu_ly_tuvung/tn_sua.json` với khóa `<loại>|<w>|<r>`. Giá trị `null` bỏ câu, hoặc `{"đáp án": ..., "nhiễu": [..., ..., ...]}` thay câu. Dùng khóa `w|r` cho lựa chọn trong kho để script tra lại chỉ số hiện hành. Kiểm tra tính hợp lệ chạy sau khi áp sửa tay. Số nhiễu bị loại lúc dựng được tính theo luật đầu tiên khớp của mỗi ứng viên đã xét.
- `n2tv:tn` lưu `{d:{doc:[làm,đúng], nghia:[làm,đúng], dong:[làm,đúng], trai:[làm,đúng]}, seen:[...]}`. `seen` ghi các khóa `<loại>|<w>|<r>` đã trả lời. Phiên trang giữ riêng lịch câu, lựa chọn đã xáo và đáp án người dùng để lùi/tiến không cộng lại điểm. Kiểm tra giao diện bằng `node "Tu vung N2\_kiem\test_tn.js"`.
