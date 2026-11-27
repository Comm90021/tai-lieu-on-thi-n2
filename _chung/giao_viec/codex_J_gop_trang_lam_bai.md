# Đề bài Codex J — Gộp trang Đọc + Nghe, thêm chế độ LÀM BÀI và BỐC ĐỀ (27/11/2026)

Bạn là thợ code. Làm đúng đặc tả dưới đây, không tự đổi phạm vi. Viết code JS thuần (ES2020), không thư viện, không CDN, chạy offline bằng `file://` (không `fetch`/XHR, không ES module — chỉ `<script src>` thường). Chữ giao diện tiếng Việt có dấu, nội dung đề giữ tiếng Nhật. Đọc trước: `d:\N2\_chung\HOP_DONG.md` (hợp đồng cũ), `d:\N2\_chung\base.css` (token màu/lớp dùng chung — dùng biến, không viết mã màu cứng).

## 0. Hiện trạng (đọc kỹ trước khi sửa)
- Trang 32 đề (phần ĐỌC): `d:\N2\JLPT N2 - 32 đề web\` — `index.html`, `assets\app.js` (531 dòng, viết tay), `assets\app.css` (viết tay), `assets\base.css` (chép từ `_chung`), `data\index.js` (`window.N2DATA.__index` = {exams, kinds, total, sec, search}), `data\<exam_id>.js` (`window.N2DATA["n2-2026-07"]` = {id,y,m,label,sections:[{key:"moji"|"bunpou"|"dokkai", vi, mondai:[{n,kind,ja,instr,qs:[{id,no,s,vi,o:[{t,m,r}],a,tt,ly_do,cd,gn,ex,nv,can,p,src}]}]}], passages:{pid:{p:[..],vi:[..],v:[..]}}}), `data\du_doan.js` (`window.N2DATA.__dudoan`), `data\du-doan-chot.js`. Dữ liệu sinh bởi `d:\N2\_xu_ly_v2\scripts\render_web.py` (không cần chạy lại; KHÔNG sửa file data đọc).
- Trang Luyện nghe: `d:\N2\Luyen nghe N2\` — `assets\app.js` (638 dòng, viết tay), `assets\app.css`, `assets\player.js/.css` (chép từ `d:\N2\_chung\player.js/.css`), `data\index.js` (`window.N2DATA.__index` = {exams, kinds}), `data\<exam_id>.js` (`window.N2DATA["n2-2026-07"]` = {id,ky,label,status,mondai:[{n,kind,kind_vi,intro_audio,instr_ja,items:[{id,no,audio,dur,answer_gap,question_ja,options:[{so,text,vi,img}],answer,script,explain_vi,traps_vi,vocab,ly_do,src,...}]}]}). Dữ liệu sinh bởi `d:\N2\_xu_ly_nghe\scripts\build_web.py` từ `_xu_ly_nghe\build\items` + `build\gemini`.
- Audio nghe ĐÃ được chép sẵn sang `d:\N2\JLPT N2 - 32 đề web\audio\<kỳ>\m<n>-<no>.mp3` (1.365 file). Đường dẫn audio trong data là tương đối `audio/2026-07/m1-1.mp3` → giữ nguyên.
- Hai trang dùng CHUNG id đề (`n2-2026-07`, `du-doan-chot`…) và cùng biến `window.N2DATA` → khi gộp sẽ đè nhau. Phải tách.
- Dữ liệu thực: đọc có 32 đề thật + `du-doan-chot`; mondai đọc đánh số chuẩn 1–14 (cùng số = cùng dạng ở mọi đề; 語形成 n=3 có 5 câu ở đề cũ, 3 câu ở đề mới; đề `n2-2023-07` có một mondai 14 RỖNG `qs:[]` trước mondai 14 thật → luôn bỏ qua mondai rỗng). Nghe có 32 kỳ + `du-doan-chot`, mondai 1–5 (số câu khác nhau giữa các năm, 問題5 có câu `3-1`/`3-2` hoặc `2-1`/`2-2` dùng chung audio).

## 1. Mục tiêu
Một trang duy nhất `d:\N2\JLPT N2 - 32 đề web\index.html` gồm cả ĐỌC (文字・語彙・文法・読解) và NGHE (聴解), giữ nguyên giao diện đẹp hiện tại của cả hai (người dùng rất hài lòng — chỉ gộp và thêm tính năng, KHÔNG thiết kế lại), cộng hai tính năng mới: **Làm bài** (làm đề có giờ, chấm điểm, xem lại) và **Bốc đề** (mỗi 問題 bốc ngẫu nhiên từ một kỳ thật, cùng dạng).

## 2. Cấu trúc file đích (trong `d:\N2\JLPT N2 - 32 đề web\`)
```
index.html                 (vỏ chung: topbar + <main id="app">, nạp các script bên dưới theo thứ tự)
assets\base.css            (chép từ _chung, không sửa)
assets\player.css, player.js (chép từ _chung, không sửa)
assets\app.css             (CSS gộp: phần đọc + phần nghe + phần làm bài; xử lý trùng tên lớp)
assets\core.js             (dùng chung: h(), esc, store, nạp dữ liệu, tiện ích, đồng hồ đếm ngày thi)
assets\doc.js              (phần đọc: chuyển từ app.js đọc cũ)
assets\nghe.js             (phần nghe: chuyển từ app.js nghe cũ)
assets\lam.js              (làm bài + bốc đề; hàm thuần xuất được cho Node)
assets\app.js              (định tuyến + trang chủ gộp + topbar)
data\index.js, data\<id>.js, data\du_doan.js, data\du-doan-chot.js   (đọc — giữ nguyên)
data\nghe\index.js, data\nghe\<id>.js                                (nghe — sinh lại, biến toàn cục MỚI)
audio\...                  (đã có)
pdf\...                    (giữ nguyên)
```
Các file chia sẻ một không gian tên `window.N2APP = {...}`; không dùng biến toàn cục lẻ khác ngoài `N2DATA`, `N2NGHE`, `N2APP`, `N2Player`.

## 3. Tách dữ liệu nghe
1. Sửa `d:\N2\_xu_ly_nghe\scripts\build_web.py`: `SITE` → `d:\N2\JLPT N2 - 32 đề web`; ghi vào `SITE\data\nghe\` (chỉ xóa `data\nghe\*.js` cũ, TUYỆT ĐỐI không xóa `data\*.js` của phần đọc); biến toàn cục đổi thành `window.N2NGHE = window.N2NGHE || {}; window.N2NGHE["<id>"] = ...;` và `window.N2NGHE.__index = ...;`; kiểm tồn tại audio theo `SITE\<audio>` (đã có); vẫn chép `base.css`, `player.js`, `player.css` vào `SITE\assets\`. Cập nhật docstring.
2. Chạy `py -I -X utf8 d:\N2\_xu_ly_nghe\scripts\build_web.py` → phải 0 cảnh báo. So sánh: nội dung JSON từng `data\nghe\<id>.js` phải trùng với `d:\N2\Luyen nghe N2\data\<id>.js` (chỉ khác tên biến) — viết script so nhanh, báo kết quả.
3. Các script khác đang đọc thư mục/biến nghe cũ — sửa đường dẫn `Luyen nghe N2\data` → `JLPT N2 - 32 đề web\data\nghe`, `Luyen nghe N2\audio` → `JLPT N2 - 32 đề web\audio`, và nếu chúng phân tích chuỗi `window.N2DATA[...]` của file nghe thì cho nhận cả `N2NGHE`: `_xu_ly_nghe\scripts\kiem_cuoi.py`, `kiem_moc_cat.py`, `run_ky.py`, `check_web.js`; `_du_doan\scripts\nap.py`, `_du_doan\scripts\dung_trang.py`, `_du_doan\opus\de_opus.py`, `lap_nguyen_van.py`, `nghien_cuu.py`, `xuat_bao_cao.py`; `_thong_ke\thong_ke.py`, `vi_du.py`; `_chung\xuat_pdf.ps1`. Dùng `rg "Luyen nghe N2|Luyen%20nghe" d:\N2 -g "*.py" -g "*.js" -g "*.ps1"` (bỏ qua thư mục `tmp`, `build\phan_loai`, `build\mock`, file `.bak*`, file `.md`/`.log`). Chỉ sửa đường dẫn/biến, không đổi logic. Không cần chạy lại các script nghiên cứu.
4. Liên kết trong trang Dự đoán: `d:\N2\Du doan N2\assets\app.js` dòng 6–8 và `_du_doan\scripts\dung_trang.py` (nơi sinh ra nó) + `d:\N2\Du doan N2\Bao cao quy luat de N2.html`: link nghe `../Luyen%20nghe%20N2/index.html#/ky/<id>` → `../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/ky/<id>` (route `#/ky/` vẫn chạy trên trang gộp, xem mục 4).
5. KHÔNG xóa, KHÔNG sửa thư mục `d:\N2\Luyen nghe N2\` (Opus tự xóa sau khi duyệt).

## 4. Định tuyến trang gộp (hash)
Giữ MỌI route cũ của cả hai trang (để link cũ/bookmark và `xuat_pdf.ps1` còn chạy), thêm route mới:
| Route | Màn |
|---|---|
| `#/` | Trang chủ gộp (mục 5) |
| `#/de/<id>/<sec>[/<no>]` | Xem một đề — tab `moji` `bunpou` `dokkai` (như cũ) + tab MỚI `choukai` = tổng quan nghe của kỳ đó (lưới ô câu theo mondai như `#/ky/<id>` cũ, nút "▶ Nghe liền như thi thật", "🖨 In nghe") |
| `#/ky/<id>` | = `#/de/<id>/choukai` (chuyển hướng bằng `location.replace`) |
| `#/ky/<id>/m<n>/<no>` | Luyện từng câu nghe (y như cũ: player, phím tắt, script khóa đến khi trả lời) |
| `#/thi/<id>` | Nghe liền như thi thật (y như cũ) |
| `#/dang/<key>` | Dạng bài đọc (key như `kanji-yomi`) — như cũ, thêm nút "🎲 Làm 1 問題 ngẫu nhiên dạng này" (mở `#/lam/<mã chỉ có mondai này>`) |
| `#/dang/m<n>` | Dạng bài nghe (như cũ), thêm nút tương tự cho nghe |
| `#/tim?q=`, `#/sao` | Như cũ (đọc) |
| `#/sai` | Câu đã sai — 2 khối: "聴解" (như cũ) và "Đọc" (câu đọc làm sai trong chế độ Làm bài, mục 7.5) |
| `#/boc` | Bốc đề (mục 6) |
| `#/lam/<set>` | Trang của một bộ đề làm bài: thành phần, nút bắt đầu từng phần, kết quả các lần làm |
| `#/lam/<set>/doc` | Làm phần 言語知識・読解 |
| `#/lam/<set>/nghe` | Làm phần 聴解 |
In: `?print=1#/de/<id>` (in đọc, như cũ — `xuat_pdf.ps1` dùng) và `?print=1#/ky/<id>` (in nghe, như cũ) phải cho kết quả như trước.

## 5. Vỏ chung + trang chủ gộp
- Topbar một hàng: brand "JLPT N2 · 32 đề" → `#/`; ô tìm (như cũ); nút "✍️ Làm bài" → `#/boc`; "⭐ Đã đánh dấu" → `#/sao`; "❌ Câu sai" → `#/sai`; nút đổi sáng/tối. Trên điện thoại (<760px) chữ thu gọn như cũ (lớp `hide-sm`).
- Chủ đề sáng/tối: một khóa chung `n2de:theme` (đọc cả `n2nghe:theme` cũ khi khóa chung chưa có).
- Trang chủ (thứ tự): (1) hero + đếm ngày tới 06/12/2026 + tiến độ (đã đọc x/2.347 câu đọc; đã nghe y/… câu nghe); (2) khối **✍️ Làm bài**: nút lớn "🎲 Bốc đề ngẫu nhiên" (→ `#/boc`), chọn kỳ thật trong `<select>` + nút "Làm nguyên đề này" (→ `#/lam/<id>`), 3 lần làm gần nhất kèm điểm; (3) 🎯 Đề dự đoán 12/2026 (như cũ, mỗi thẻ có cả phần đọc và nghe) + link "📊 Báo cáo quy luật ra đề" `../Du%20doan%20N2/index.html` + link "🃏 Mẹo khoanh khi bí" `../Meo%20khoanh%20N2/index.html`; (4) Theo đề (mới nhất trước): MỘT thẻ cho mỗi kỳ, gồm chip 文字・語彙 / 文法 / 読解 / 聴解 (chip 聴解 → `#/de/<id>/choukai`), thanh "đã đọc %" và "đã nghe x/y · đúng %", link nhỏ "✍ Làm đề"; (5) Học theo dạng: các nhóm 文字・語彙 · 文法 · 読解 (thẻ như cũ) + nhóm 聴解 (5 thẻ dạng nghe như cũ, kèm số câu đã làm / % đúng); (6) ❌ Câu đã sai (thẻ như cũ của trang nghe, đếm cả đọc + nghe).
- Footer nhỏ: link "← Tất cả tài liệu N2" → `../index.html` (trang hub gốc, Opus làm sau).

## 6. Bốc đề (`#/boc`)
Quy chế: một bộ đề gồm 14 問題 đọc + 5 問題 nghe. Với MỖI 問題 số n, bốc ngẫu nhiên một kỳ thật (không lấy đề dự đoán) có 問題 n không rỗng, rồi lấy NGUYÊN 問題 đó của kỳ ấy (mọi câu + bài đọc đi kèm, hoặc mọi câu + intro audio cho nghe). "Cùng trường" = cùng số 問題 (dạng) — tuyệt đối không bốc chéo dạng.
- Tùy chọn (lưu `n2de:boc:opt`): khoảng năm từ–đến (mặc định 2010–2026); ☑ "Ưu tiên 問題 chưa làm" (mặc định bật: chỉ chọn trong các (kỳ, n) chưa có câu nào được trả lời — đọc: không có khóa `n2de:ans:<qid>`; nghe: không có `n2nghe:ans:<itemId>`; nếu không còn thì lấy trong tất cả); ☑ "Hạn chế trùng kỳ" (mặc định bật: trong cùng một bộ, cố không lấy 2 問題 cùng phần (đọc hoặc nghe) từ cùng một kỳ khi còn lựa chọn khác); ☑ "Gồm phần nghe" (mặc định bật).
- Nút "🎲 Bốc đề mới" → hiện bảng thành phần: 問題 n · tên dạng (ja + vi) · lấy từ kỳ "7/2019" · số câu · nút "↻" bốc lại riêng dòng đó. Nút "Bắt đầu làm" → `#/lam/<mã>`.
- Lịch sử: danh sách các bộ đã bốc (`n2de:boc:list` = mảng {code, t}, mới nhất trước, giữ 30) kèm điểm nếu đã làm, link mở lại.
- Mã bộ đề (dùng trong URL, để mở lại đúng bộ đề không cần localStorage): `b~<đọc>~<nghe>`; `<đọc>` = 14 mục, `<nghe>` = 5 mục, mục cách nhau bằng `.`; mỗi mục là `YYMM` của kỳ nguồn (`1007` = `n2-2010-07`, `2612`… ) hoặc `x` = không có 問題 này trong bộ. Ví dụ bộ chỉ có 問題1 đọc lấy từ 7/2019: `b~1907.x.x.x.x.x.x.x.x.x.x.x.x.x~x.x.x.x.x`. `<set>` trong route còn có thể là id đề thật/đề dự đoán (`n2-2026-07`, `du-doan-chot`) = mọi 問題 lấy từ đề đó.
- Hàm thuần trong `lam.js` (xuất qua `module.exports` khi chạy Node, như cách `app.js` nghe cũ làm): `encodeSet(set)`, `decodeSet(code, exams)`, `drawSet(pool, opts, rng)` (pool = danh sách {part:"doc"|"nghe", n, ex, y, done:bool}; rng truyền vào để test), `rerollOne(set, part, n, pool, opts, rng)`, `scoreDoc(...)`, `scoreNghe(...)`, `scaled(...)`. Không phụ thuộc DOM.

## 7. Làm bài (`#/lam/<set>`, `/doc`, `/nghe`)
### 7.1 Trang bộ đề `#/lam/<set>`
Tiêu đề ("Đề bốc ngẫu nhiên" hoặc "Đề 7/2026"), bảng thành phần (như mục 6, không có nút bốc lại với đề thật), 2 nút: "Phần 1 · 言語知識(文字・語彙・文法)・読解 · 105 phút" và "Phần 2 · 聴解 · 50 phút" (ẩn phần nào không có 問題 nào). Nếu đang làm dở thì nút ghi "Làm tiếp (còn mm:ss)". Dưới: các lần làm trước của bộ này + tổng điểm ước tính.
### 7.2 Làm phần đọc `/doc`
- Nạp các đề nguồn cần thiết (tải chậm như cũ, có thanh tiến độ). Hiện lần lượt các 問題 theo n tăng dần: đầu mỗi 問題 như `mondaiHead` cũ (問題 n · ja · kind · số câu) + hướng dẫn `instr`; bài đọc hiện như cũ nhưng KHÔNG có khối dịch/từ vựng; câu hỏi hiện đề + 4 phương án dạng nút chọn (không ✓, không "Vì sao", không dịch `vi`, không `tt`, không "Nguồn", không nút ★ câu then chốt). Số câu đánh lại liên tục 1…N trong bộ đề (giữ `no` gốc để tra).
- Thanh dính (sticky) trên cùng: đồng hồ đếm ngược 105:00 (chỉ khi bộ đủ cả 14 問題 đọc; bộ thiếu thì đếm xuôi), số câu đã chọn x/N, nút "Phiếu" (bật bảng ô số câu, ô đã chọn tô màu, bấm ô để nhảy tới câu), nút "Nộp bài". Hết giờ: đồng hồ đỏ, hiện thông báo "Hết giờ" một lần, vẫn cho làm tiếp (không tự nộp).
- Lưu tiến trình liên tục vào `n2de:lam:<set>:doc` = {picks:{qid:so}, start, elapsed} — tải lại trang hay quay lại vẫn làm tiếp đúng chỗ, đồng hồ tính theo thời gian đã trôi khi trang mở (tạm dừng khi rời trang là được).
- Nộp: hỏi xác nhận nếu còn câu trống. Chấm: theo 問題, theo phần 文字・語彙 (1–6) / 文法 (7–9) / 読解 (10–14); điểm ước tính: 言語知識 = round(60 × đúng(1–9) / tổng(1–9)), 読解 = round(60 × đúng(10–14) / tổng(10–14)) — ghi rõ "ước tính theo tỉ lệ, không phải điểm IRT thật". Ghi kết quả vào `n2de:kq:<set>` (mảng {t, part:"doc", ok, max, per:{n:[ok,max]}, sc:{lk, dk}, sec:thời gian làm giây}), xóa bản làm dở.
- Sau khi nộp: màn kết quả (bảng điểm như trên, thanh theo từng 問題, nút "Xem lại tất cả" / "Chỉ câu sai"), rồi danh sách câu ở chế độ XEM LẠI: tái dùng đúng thẻ câu của phần đọc cũ (`qCard`: có ✓ đáp án đúng, các khối gấp "Vì sao", "Ghi nhớ", "Lời giải của web", dịch, bài đọc có dịch/từ vựng, chip "Nguồn: đề … · câu …" dẫn về đề gốc) + đánh dấu phương án người dùng chọn: đúng → viền `--ok`, sai → nền `--bad-soft` + nhãn "Bạn chọn". Tốt nhất: thêm tham số tùy chọn vào `qCard` thay vì chép mã.
### 7.3 Làm phần nghe `/nghe`
Tổng quát hóa `viewMock` cũ để nhận danh sách 問題 lấy từ nhiều kỳ khác nhau: playlist = với mỗi 問題 n tăng dần: `intro_audio` của 問題 đó ở kỳ nguồn (nếu có) rồi các câu. Phiếu trả lời như cũ (ô tròn ①②③④), thêm: với 問題1, 問題2 và 問題5 hiện chữ các phương án nếu có `text`/`img` (như đề in thật); 問題3, 問題4 chỉ ô tròn. Đánh số câu liên tục theo từng 問題 như đề thật. Đồng hồ đếm xuôi (âm thanh tự quyết thời gian). Lưu tiến trình `n2de:lam:<set>:nghe` = {picks}. Nộp → chấm theo 問題, điểm ước tính 聴解 = round(60 × đúng/tổng); ghi `n2de:kq:<set>` (part:"nghe", sc:{ck}); ghi từng câu vào lịch sử nghe như cũ (`putAns` → `n2nghe:ans:<itemId>`, để "Câu sai" và "Ưu tiên chưa làm" dùng được). Danh sách câu sai/bỏ trống link tới `#/ky/<ex>/m<n>/<no>` (xem script + giải thích).
### 7.4 Tổng điểm
Trên trang bộ đề và trang chủ: nếu bộ có kết quả cả 2 phần (lấy lần mới nhất mỗi phần): tổng = lk + dk + ck trên 180, "Đạt" khi tổng ≥ 90 và mỗi phần ≥ 19 (luật N2 thật), kèm cảnh báo "ước tính".
### 7.5 Lịch sử câu đọc
Khi nộp phần đọc, ghi mỗi câu đã chọn vào `n2de:ans:<qid>` = {sel, ok, n, t, w, s} theo đúng luật `applyAnswer` của trang nghe (sai → w=true; đúng liền 2 lần → w=false). `#/sai` khối "Đọc": danh sách câu `w=true` (dạng thẻ kết quả như `#/sao`, link tới `#/de/<id>/<sec>/<no>`), nút "Làm lại các câu sai (tối đa 30)" → mở một bộ làm bài đặc biệt `#/lam/sai` gồm các câu đó (nhóm theo 問題, chấm như 7.2, không ghi `n2de:kq`).

## 8. Gộp CSS / tránh đè
Hai `app.css` cũ có lớp trùng tên (`.opts`, `.opt`, `.kind`, `.hero`, `.home`, `.loading`, `.grid`, `.row`…). Bọc màn đọc trong phần tử gốc có lớp `.doc`, màn nghe trong `.nghe`, màn làm bài trong `.lam`, và tiền tố các bộ chọn bị trùng bằng các lớp đó (hoặc đổi tên lớp) sao cho MỖI màn cũ trông y như trước. Kiểm bằng ảnh chụp (mục 10).

## 9. Lưu trữ
Giữ nguyên tiền tố cũ để không mất tiến độ của người dùng: đọc `n2de:` (read:, star:, vi, last, theme), nghe `n2nghe:` (ans:, showvi, skipgap, saimode). Khóa mới đặt dưới `n2de:` như mô tả. Mọi lần đọc/ghi `localStorage` bọc try/catch; trang phải chạy được khi localStorage lỗi. Giữ chế độ `?demo=` của phần nghe nếu không tốn công.

## 10. Kiểm tra (bắt buộc, báo kết quả cụ thể)
1. `node` test thuần cho `lam.js`: tạo `d:\N2\_chung\kiem_web\test_lam.js` — mã hóa/giải mã khứ hồi; `drawSet` 1.000 lần với rng cố định: mọi 問題 lấy đúng số n, không lấy đề dự đoán, không lấy mondai rỗng, tôn trọng khoảng năm, "ưu tiên chưa làm" và "hạn chế trùng kỳ" hoạt động; chấm điểm + `scaled` đúng với ví dụ tay.
2. Kiểm DOM headless bằng Edge: `"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless --disable-gpu --virtual-time-budget=8000 --dump-dom "file:///d:/N2/JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/..."` cho các route: `#/`, `#/de/n2-2026-07/moji`, `#/de/n2-2026-07/dokkai`, `#/de/n2-2026-07/choukai`, `#/ky/n2-2019-07/m5/3-1`, `#/thi/n2-2026-07`, `#/dang/kanji-yomi`, `#/dang/m4`, `#/boc`, `#/lam/n2-2026-07`, `#/lam/n2-2026-07/doc`, `#/lam/b~1907.1012.2112.2607.1507.2307.1812.1107.2212.1307.2007.1612.2407.2312~2607.1107.1912.1412.2112/doc` và `/nghe`, `#/sai`, `#/sao`, `#/tim?q=ため`, `?print=1#/de/n2-2026-07`, `?print=1#/ky/n2-2026-07`. Mỗi route: không có chữ "Lỗi"/"Không tải được"/"Không tìm thấy", có đủ phần tử chính (đếm số `.q`/`.qbox`… so với số câu mong đợi). Viết thành script `d:\N2\_chung\kiem_web\check_site.ps1` (hoặc .js gọi Edge) chạy lại được.
3. Ảnh chụp: `msedge --headless --screenshot=<file.png> --window-size=1280,2000` cho `#/`, `#/de/n2-2026-07/dokkai`, `#/de/n2-2026-07/choukai`, `#/ky/n2-2026-07/m1/1`, `#/boc`, `#/lam/n2-2026-07/doc`, `#/lam/<mã bốc ở trên>/nghe`, và bản 390×1800 (điện thoại) cho `#/` và `#/lam/n2-2026-07/doc`. Lưu vào `d:\N2\_chung\kiem_web\shots\`. Để bấm thử chế độ đã nộp trong ảnh chụp, có thể hỗ trợ tham số `?demo=nop` trên route `/doc` và `/nghe` (tự điền đáp án mẫu rồi nộp, không ghi localStorage).
4. `node --check` mọi file JS; trang không có lỗi console (dùng `--enable-logging=stderr --v=0` hoặc bắt `window.onerror` ghi vào DOM khi `?demo`).

## 11. Hợp đồng + báo cáo
- Cập nhật `d:\N2\_chung\HOP_DONG.md`: mục 1 (bảng vùng ghi: trang gộp), mục 2 (route mới, nhiều file JS, biến `N2NGHE`, khóa localStorage mới), mục 4 (đường dẫn `data\nghe`). Giữ văn phong ngắn.
- Không đụng: `d:\N2\Luyen nghe N2\`, `d:\N2\Sach kaiwa v2\`, `d:\N2\Meo khoanh N2\`, data đọc, audio, `_cong_cu`.
- Kết thúc bằng báo cáo ngắn (tiếng Việt): danh sách file đã sửa/tạo, kết quả từng kiểm tra ở mục 10 (số liệu), đường dẫn ảnh chụp, điều chưa làm được/nghi ngờ.
