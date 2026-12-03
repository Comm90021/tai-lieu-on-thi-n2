# Quy ước chung cho mọi thợ (đọc trước đề bài riêng)

Dự án: một tài liệu ôn thi JLPT N2 (thi 06/12/2026) cho một người Việt, viết bằng tiếng Việt. Bạn làm MỘT phần nhỏ theo đề bài riêng. Người đọc ôn trên điện thoại.

## Máy và công cụ
- Windows, PowerShell 5.1. Python 3.14: chạy `py -I -X utf8 <file.py>` (bắt buộc `-X utf8`).
- Viết script ra file trong `d:\N2\_tai_lieu_chot\script\` (đặt tên theo mã thợ, ví dụ `w1_xxx.py`). Không viết Python nhiều dòng inline trong PowerShell.
- Chỉ GHI vào `d:\N2\_tai_lieu_chot\script\` và đúng file đầu ra trong đề bài. Dữ liệu nguồn chỉ ĐỌC, không sửa.

## Đọc file dữ liệu .js
File dạng 2 dòng: `window.N2DATA = window.N2DATA || {};` rồi `window.N2DATA["n2-2026-07"] = {...};` (phần nghe là `window.N2NGHE`). Cách nạp:
```python
s = open(path, encoding='utf-8').read()
i = s.index('= {')            # lần xuất hiện đầu tiên nằm ở dòng 2
obj = json.loads(s.rstrip().rstrip(';')[i + 2:])
```
- Đề đọc: `d:\N2\JLPT N2 - 32 đề web\data\n2-<kỳ>.js` (kỳ dạng `2010-07` … `2026-07`, 32 file; bỏ `index.js`, `du_doan.js`, `du-doan-*.js`). JSON: `sections[]` (`key`: moji | bunpou | dokkai) → `mondai[]` (`n` = số 問題 1–14) → `qs[]`: `id` (vd `n2-2026-07-31`), `no`, `s` (câu đề, có thể có `<u>…</u>`, ô trống là `( )` hoặc `（　）`), `vi` (dịch/giải thích tiếng Việt), `o[]` (4 phương án: `t` chữ Nhật, `m` nghĩa Việt, `r` lý do đúng/sai), `a` (đáp án, đếm từ 1).
- Đề nghe: `d:\N2\JLPT N2 - 32 đề web\data\nghe\n2-<kỳ>.js`. JSON: `mondai[]` (`n` 1–5; 4 = 即時応答) → `items[]`: `id` (vd `n2-2026-07-m4-1`), `question_ja` (với 問題4 đây chính là câu nói mở đầu), `options[]` (`so`, `text`, `vi`), `answer` (từ 1), `script[]` (`sp`, `ja`, `vi`; dòng đầu của 問題4 là câu mở đầu, `vi` là bản dịch), `explain_vi`, `traps_vi`.
- Text đề có thể có khoảng trắng thừa giữa chữ Nhật và thẻ HTML: bỏ thẻ HTML (giữ chữ bên trong), bỏ khoảng trắng nằm giữa hai ký tự Nhật.

## Luật nội dung
- KHÔNG BỊA. Mọi câu tiếng Nhật chép nguyên văn từ dữ liệu. Nghĩa/dịch tiếng Việt lấy từ dữ liệu; chỉ được rút gọn (cắt ở ranh giới câu), không tự dịch lại. Thiếu dữ liệu thì bỏ dòng đó, ghi vào báo cáo.
- Kỳ thi viết dạng `7/2025`, `12/2025` (không viết `2025-07`).
- Định dạng đầu ra: Markdown đọc trên điện thoại. KHÔNG dùng bảng nhiều cột, không emoji, không HTML. Mỗi mục = 1 dòng chính có phần chữ Nhật in đậm, dưới đó tối đa 2–3 dòng gạch đầu dòng con (thụt 4 dấu cách). Câu ngắn, tiếng Việt có dấu, dễ hiểu.
- Không viết lời mở đầu/kết luận dài; chỉ 1–2 câu dẫn ở đầu mỗi nhóm nếu đề bài yêu cầu.

## Báo cáo cuối (ngắn, trả về cho người giao việc)
Số mục đã xuất theo từng nhóm, đường dẫn file đầu ra, những mục bị bỏ vì thiếu/lỗi dữ liệu, chỗ nào chưa chắc.
