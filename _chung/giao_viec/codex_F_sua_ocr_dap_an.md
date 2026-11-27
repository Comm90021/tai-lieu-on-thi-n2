Bạn là thợ F (Codex, model nhìn ảnh). Làm tự chủ tới khi xong, KHÔNG hỏi lại. Báo cáo cuối ≤ 50 dòng.

# Nhiệm vụ: sửa các câu nghe JLPT N2 bị lỗi OCR / thiếu đáp án / lệch đáp án bằng cách ĐỌC ẢNH trang PDF

Máy Windows, PowerShell 5.1 (không có `&&`). Python của dự án: `py -I -X utf8 <file.py>`; Python có `pypdfium2` + `pypdf`: `C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`. ffmpeg trong `d:\N2\_xu_ly_nghe\tools.json` (BOM → `utf-8-sig`).

## Dữ liệu
- Items: `d:\N2\_xu_ly_nghe\build\items\n2-<ky>.json` (schema `d:\N2\_chung\HOP_DONG.md` mục 4). Item lỗi OCR có `"ocr_loi": true` và chữ giữ chỗ `"(chữ phương án lỗi OCR — nghe audio, xem script)"` / `"(câu hỏi lỗi OCR — xem script)"`.
- PDF gốc: `d:\N2\_xu_ly_nghe\raw\<ky>\` (`*(script)*.pdf` = lời thoại + `正解`; `<ky>.pdf` = đề, phần 聴解 ở các trang cuối), đáp án tổng `d:\N2\_xu_ly_nghe\raw\_dap_an\ĐÁP ÁN JLPT N2 (update 27.10.2026).pdf` (mỗi trang 1 kỳ).
- Pipeline: `d:\N2\_xu_ly_nghe\scripts\` (`run_ky.py`, `parse_script.py`, `parse_options.py`, `segment_audio.py`, `make_items.py`, `validate_nghe.py`).

## Việc
1. **Câu `ocr_loi`** (24 câu): 2019-12 (1), 2018-12 (1), 2018-07 (1), 2011-12 (2), 2013-12 (9, 問題4), 2012-12 (9, 問題4), 2010-12 (1, m5-3-2). Render trang PDF liên quan thành PNG (pypdfium2, scale 2), XEM ẢNH, chép đúng chữ phương án / câu hỏi / dòng script bị hỏng (問題4: 3 câu đáp nằm trong script).
2. **Đáp án chưa đọc được** ("key unread"): 2018-12 m5-1…m5-3; 2011-12 nhiều câu m4 → đọc `正解` trong ảnh script hoặc trang đáp án tổng của kỳ đó.
3. **Lệch đáp án** script ↔ đáp án tổng: 2010-12 (m5 câu 2, câu 3-1), 2018-07 (4番 câu 10), 2023-07 (問題1 câu 5) → xem cả hai ảnh, xét logic hội thoại, kết luận đáp án đúng.
4. Ghi mọi sửa vào `d:\N2\_xu_ly_nghe\build\<ky>\overrides.json` = `{item_id: {"options": ["…","…",…]?, "question_ja": "…"?, "script": [{"sp","ja"}]?, "answer": n?, "note": "nguồn/lý do"}}` và viết `d:\N2\_xu_ly_nghe\scripts\apply_overrides.py <ky|--all>`: vá trực tiếp `build\items\n2-<ky>.json` (giữ `vi` cũ nếu không đổi), xóa cờ `ocr_loi` khi đã đủ chữ, in danh sách item đã đổi ra `build\<ky>\overrides_applied.txt` (để chạy dịch lại đúng câu đó).
5. **2019-07**: `run_ky.py 2019-07` lỗi `ValueError: no silence path at m5-3` (cắt audio). Sửa `segment_audio.py` tổng quát (vd. nới ngưỡng silencedetect / cap cho riêng đoạn cuối) để kỳ này qua validate mà KHÔNG làm thay đổi kết quả các kỳ đã đạt (chạy `validate_nghe.py` cho 2026-07, 2015-07, 2010-07 sau khi sửa — chỉ validate, không run_ky lại).
6. Chạy `validate_nghe.py` cho 7 kỳ trên + 2023-07 + 2019-07: 0 errors.

## Quyền ghi
`d:\N2\_xu_ly_nghe\scripts\apply_overrides.py`, `segment_audio.py`, `d:\N2\_xu_ly_nghe\build\<ky>\`, `d:\N2\_xu_ly_nghe\build\items\` (chỉ các kỳ nêu trên), `d:\N2\Luyen nghe N2\audio\2019-07\`, nháp `d:\N2\_xu_ly_nghe\build\tmp_F\`. KHÔNG sửa `raw\`, `build\gemini\`, `build\qa\`, `build\asr\`, trang web, các script khác. KHÔNG chạy build_web.py.

## Báo cáo
Bảng từng câu đã sửa (item, trường, cũ → mới, nguồn ảnh trang nào); kết luận 4 câu lệch đáp án; tình trạng 2019-07; kết quả validate.
