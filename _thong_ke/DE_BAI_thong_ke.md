# Đề bài: thống kê "khi bí thì khoanh gì" từ 32 đề JLPT N2 thật (đọc + nghe)

Mục tiêu: với từng DẠNG câu, đo xem các mẹo khoanh khi không biết có đúng hơn khoanh ngẫu nhiên không, rồi dựng 1 trang `index.html` tiếng Việt. Trung thực: mẹo nào không hơn ngẫu nhiên thì ghi là không hơn.

## Dữ liệu (chỉ ĐỌC, không sửa)
1. **Đọc** (32 file): `d:\N2\JLPT N2 - 32 đề web\data\n2-<ky>.js` (bỏ `index.js`). Dòng 2: `window.N2DATA["n2-<ky>"] = {JSON};` → cắt từ `= {` tới cuối, bỏ `;`.
   JSON: `y`, `m`, `sections[]` (`key`: moji|bunpou|dokkai) → `mondai[]` (`n` 1–14, `ja` tên dạng, `kind` tên Việt) → `qs[]` (`id`, `no`, `s` câu đề có thể chứa `<u>…</u>`, `o[]` phương án `{t: text}`, `a` đáp án 1-based, `p` id đoạn văn nếu có). Đoạn văn: `passages[<p>]` ở gốc JSON (tự xem cấu trúc, lấy toàn bộ text tiếng Nhật).
   Dạng: 1 漢字読み, 2 表記, 3 語形成, 4 文脈規定, 5 言い換え類義, 6 用法, 7 文の文法1, 8 文の文法2 (★ – đáp án là phương án đặt vào ô ★), 9 文章の文法, 10 内容理解(短文), 11 内容理解(中文), 12 統合理解, 13 主張理解(長文), 14 情報検索.
2. **Nghe** (32 file): `d:\N2\Luyen nghe N2\data\n2-<ky>.js`, cùng kiểu `window.N2DATA[...] = {JSON};`.
   JSON: `mondai[]` (`n` 1–5, `kind`) → `items[]` (`id`, `no`, `options[]` `{so, text, img}`, `answer` 1-based, `question_ja`, `script[]` `{sp, ja}`). 問題4 (即時応答) có 3 phương án, còn lại 4. Phương án là hình (`img` khác null) hoặc `text` rỗng → bỏ qua các mẹo dựa trên chữ cho câu đó (vẫn tính mẹo vị trí).
   Dạng nghe: N1 課題理解, N2 ポイント理解, N3 概要理解, N4 即時応答, N5 統合理解.

Mỗi câu chuẩn hóa thành: `nguon` (doc|nghe), `ky`, `dang` (vd "D1 漢字読み", "N4 即時応答"), `k` (số phương án), `opts` (text, bỏ thẻ HTML, bỏ khoảng trắng), `ans` (1-based), `ngu_canh` (đọc: câu `s` + đoạn văn nếu có; nghe: nối `script[].ja`), `loi_mo` (chỉ nghe N4: dòng script đầu tiên không phải ナ — câu người nói đưa ra), `nua` (`dau` nếu ky ≤ 2017-12, `sau` nếu ≥ 2018-07).

## Mẹo cần đo (mỗi mẹo chọn 1 phương án; hòa → tính điểm kỳ vọng = 1/số phương án hòa nếu đáp án nằm trong nhóm hòa, ngược lại 0)
- `VI_TRI_p` (p = 1..k): luôn khoanh vị trí p.
- `IT_NHAT_MONDAI`: trong CÙNG kỳ + cùng mondai, đếm đáp án của các câu KHÁC (bỏ câu đang xét), khoanh vị trí xuất hiện ít nhất.
- `IT_NHAT_PHAN`: như trên nhưng đếm trong cả phần (moji / bunpou / dokkai / cả bài nghe) của kỳ đó, bỏ câu đang xét.
- `KHAC_CAU_TRUOC`: khoanh ngẫu nhiên trong các vị trí ≠ đáp án câu liền trước cùng mondai (câu đầu mondai bỏ qua). Báo thêm tỷ lệ `ans == ans câu trước` so với 1/k.
- `DAI_NHAT`, `NGAN_NHAT`: độ dài text phương án.
- `TRUNG_TAM`: phương án có độ giống trung bình cao nhất với các phương án còn lại (difflib.SequenceMatcher ratio trên text chuẩn hóa); `KHAC_BIET`: thấp nhất.
- `LOAI_TUYET_DOI`: phương án chứa từ tuyệt đối (必ず, 絶対, すべて, 全て, 全く, まったく, 決して, いつも, 常に, だけ, しか, 一番, 最も, 一切, 必ずしも, どんな…も) bị loại, khoanh ngẫu nhiên trong phần còn lại (nếu loại hết thì không loại). Báo thêm: tỷ lệ phương án chứa từ tuyệt đối là đáp án đúng so với 1/k. Chỉ áp dụng D10–D14 và N1, N2, N3, N5.
- `LAP_NHIEU`, `LAP_IT` (D9–D14, N1, N2, N3, N5): độ lặp = tỷ lệ 2-gram ký tự của phương án xuất hiện trong `ngu_canh`; khoanh phương án lặp nhiều nhất / ít nhất.
- `N4_IT_LAP_LOI_MO`, `N4_LAP_NHIEU_LOI_MO` (chỉ N4): độ lặp 2-gram của phương án với `loi_mo`; khoanh ít nhất / nhiều nhất.
- Kết hợp: `IT_NHAT_MONDAI+TRUNG_TAM` (hòa ở IT_NHAT_MONDAI thì phá hòa bằng TRUNG_TAM), `LOAI_TUYET_DOI+IT_NHAT_MONDAI`, `LAP_IT+IT_NHAT_MONDAI` (phá hòa).

## Thống kê
Cho mỗi (dạng, mẹo): `n`, `dung` (tỷ lệ đúng trung bình), `ngau_nhien` (trung bình 1/k), `hon` = dung − ngau_nhien, khoảng tin cậy 95% (xấp xỉ chuẩn), `dung_dau`, `dung_sau` (hai nửa), cờ `dang_tin` = n ≥ 40 VÀ cận dưới CI > ngau_nhien VÀ cả `dung_dau` và `dung_sau` > ngau_nhien + 0.03. Thêm một dòng "TẤT CẢ ĐỌC" và "TẤT CẢ NGHE".
Phân bố vị trí đáp án mỗi dạng: đếm 1..k, kiểm định khi bình phương (df = k−1; p-value: df=2 → exp(−x/2); df=3 → erfc(√(x/2)) + √(2x/π)·exp(−x/2)). Chỉ dùng thư viện chuẩn Python.
Lưu `d:\N2\_thong_ke\ket_qua.json` (cấu trúc tự chọn, rõ ràng) và in bảng tóm tắt ra màn hình.

## Trang web
`d:\N2\Meo khoanh N2\index.html` + `data.js` (`window.MEO = {...}`, sinh từ ket_qua.json bởi chính script) + `assets\` (chép `d:\N2\_chung\base.css` vào `assets\base.css` và dùng nó; xem `d:\N2\_chung\HOP_DONG.md` mục giao diện nếu có). Mở bằng file:// được (không fetch), không dùng thư viện ngoài, có chế độ tối theo hệ thống, vừa màn hình điện thoại.
Nội dung (tiếng Việt):
1. `<section id="tom-tat">` để trống với dòng "(Opus viết tóm tắt)" — Opus sẽ tự viết sau.
2. **Bảng "Khi bí thì khoanh gì"**: mỗi dạng 1 dòng: tên dạng (ja + Việt), mẹo tốt nhất trong các mẹo `dang_tin` (hơn nhiều nhất), tỷ lệ đúng vs ngẫu nhiên (vd "34% vs 25%"), hai nửa; dạng không có mẹo đáng tin → ghi "Không có mẹo nào hơn ngẫu nhiên".
3. **Phân bố vị trí đáp án** mỗi dạng: thanh ngang nhỏ bằng CSS cho 1..k + p-value.
4. **Bảng chi tiết** mọi (dạng, mẹo), lọc theo Đọc/Nghe và "chỉ mẹo đáng tin", sắp được theo cột `hon`. Mẹo đáng tin tô nổi; mẹo tệ hơn ngẫu nhiên tô đỏ nhạt (gợi ý "đừng làm").
5. Chú thích ngắn cách hiểu mỗi mẹo (1 dòng/mẹo, tiếng Việt dễ hiểu).

## Chạy và kiểm
- Script: `d:\N2\_thong_ke\thong_ke.py`, chạy `py -I -X utf8 d:\N2\_thong_ke\thong_ke.py` (nếu `py` không chạy trong sandbox thì dùng `C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -I -X utf8`). Comment tiếng Việt ngắn.
- Tự kiểm: số câu đọc phải là 2347 (báo nếu khác), số câu nghe ~986–1016; `VI_TRI_p` cộng lại theo dạng phải = 1 (trên cùng tập câu); IT_NHAT không được nhìn đáp án câu đang xét (kiểm bằng 1 câu giả).
- Chỉ ghi vào `d:\N2\_thong_ke\` và `d:\N2\Meo khoanh N2\`.

## Báo cáo cuối (ngắn)
Bảng "khi bí thì khoanh gì" dạng text, các mẹo đáng tin, số câu đọc/nghe đã đếm, điểm nào chưa chắc.
