# Hướng dẫn sửa script nghe bị cụt (25/11/2026)

Đọc kèm `d:\N2\_xu_ly_nghe\build\phan_loai\HUONG_DAN_CHUNG.md` (đường dẫn, cách chép whisper, lệnh Python).

## Dữ liệu web được ghép từ 2 nguồn
1. `build\items\n2-<ky>.json` — `mondai[].items[]`: `id`, `audio` (vd `audio/2018-07/m5-3.mp3`, file thật ở `d:\N2\Luyen nghe N2\<audio>`), `dur`, `question_ja`, `options`, `answer` (đáp án chính thức, 1-based), `script` = list `{"sp": "ナ|男|女|男1|女1…", "ja": "...", "vi": ""}`.
   Sửa script KHÔNG ghi thẳng vào file này mà ghi vào `build\<ky>\overrides.json` = `{"<item id>": {"script": [{"sp": "...", "ja": "..."}, ...], "note": "..."}}` (file đã có thì GỘP thêm, giữ mục cũ), rồi chạy `py -I -X utf8 scripts\apply_overrides.py <ky>`.
2. `build\gemini\n2-<ky>.vi.json` — `{"<item id>": {"script_vi": [...], "options_vi": [...], "explain_vi": "...", "traps_vi": "...", "vocab": [...]}}`. `script_vi[i]` là bản dịch của `script[i]` (cùng độ dài, cùng thứ tự). Sao lưu file thành `.bak_2511` trước khi sửa.
- Xem dữ liệu đã ghép cuối cùng (web đang hiển thị): `d:\N2\Luyen nghe N2\data\n2-<ky>.js` (dòng 2 là `window.N2DATA[...] = {JSON};`).

## Quy trình mỗi item được giao
1. **Xác minh**: chép whisper TOÀN BỘ file audio của item (đổi sang wav 16 kHz mono rồi whisper-cli `-oj`). So với script đang có: nếu whisper nghe được đoạn hội thoại/độc thoại dài mà script không có (script thiếu ý, dừng giữa câu, thiếu lượt nói) → **CỤT**. Nếu script đủ ý, chỉ là gộp nhiều lượt nói vào ít dòng → **ĐỦ** (không sửa, ghi vào báo cáo).
   Lưu ý: audio câu 問題2 có đọc câu hỏi 2 lần + 20 s đọc phương án; 問題5 câu 2 câu hỏi có 質問1/質問2. Câu dùng chung audio (vd m5-3-1, m5-3-2) có chung phần script, chỉ khác dòng câu hỏi cuối.
2. **Dựng lại script tiếng Nhật** (chỉ với item CỤT): nguồn chính là PDF script chính thức `raw\<ky>\` (file có chữ "script" trong tên). PDF là bản scan → đọc bằng mắt: dùng công cụ Read với tham số `pages` (vd `"20-24"`), tìm trang có 「問題n」「k番」 tương ứng. Chép đúng nguyên văn, đúng người nói (sp). Chỗ chữ mờ thì đối chiếu whisper. Giữ cấu trúc giống các item lành cùng 問題 trong cùng kỳ (dòng mở đầu ナ, các lượt nói, dòng câu hỏi ナ cuối; nếu item lành có dòng phương án "1. …" thì cũng giữ). Đồng thời sửa luôn lỗi OCR hiển nhiên trong các dòng cũ của item đó (vd 目籀→目指, ホランティア→ボランティア, 募彙→募集).
3. Ghi `overrides.json` + chạy `apply_overrides.py <ky>`; kiểm items JSON đã có script mới.
4. **Viết lại tiếng Việt** trong `build\gemini\n2-<ky>.vi.json` cho item đó: `script_vi` (dịch tự nhiên từng dòng, đúng số dòng mới), `explain_vi` (vì sao đáp án chính thức `answer` đúng, trích câu then chốt tiếng Nhật 「…」 kèm nghĩa), `traps_vi` (từng phương án sai sai ở đâu), `vocab` (giữ định dạng phần tử như các item khác trong file, 3–6 từ khó). Giữ nguyên `options_vi`. Viết theo văn phong, độ dài của các item khác trong cùng file. KHÔNG tin explain_vi cũ (có thể bịa vì script cụt). Nếu script đầy đủ mâu thuẫn với đáp án chính thức → không đổi đáp án, ghi vào báo cáo.
5. Kiểm: JSON đọc được; `len(script_vi) == len(script)`; chạy `py -I -X utf8 scripts\validate_nghe.py <ky>` (0 lỗi). KHÔNG chạy `build_web.py` (Opus chạy một lần cuối).

## Ràng buộc
- Chỉ đụng các kỳ được giao. Không sửa script Python dùng chung.
- Báo cáo cuối ngắn (tiếng Việt): mỗi item → ĐỦ/CỤT + bằng chứng (số chữ whisper vs script, đoạn thiếu), trang PDF đã dùng, số dòng script cũ → mới, kết quả validate.
