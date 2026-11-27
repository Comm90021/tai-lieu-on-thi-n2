Bạn là thợ G (Codex). Làm tự chủ tới khi xong, KHÔNG hỏi lại. Báo cáo cuối ≤ 40 dòng.

# Bối cảnh
Trang luyện nghe JLPT N2 cho người Việt (thi 06/12). Pipeline ở `d:\N2\_xu_ly_nghe\scripts\` gọi mô hình ngôn ngữ qua CLI `agy` (hàm `call_agy(prompt)` trong `asr_to_script.py` và `gemini_nghe.py`). Tài khoản agy đã bị khóa → **chính bạn đóng vai mô hình đó**: đọc từng prompt mà script tạo ra, viết câu trả lời đúng định dạng prompt yêu cầu, để chính script đó kiểm tra (`check_item`, `parse_json`, `foreign`) và ghi kết quả như bình thường.

Máy Windows, PowerShell 5.1 (không có `&&`). Chạy Python: `py -I -X utf8 <file.py>` (cờ `-I` bỏ thư mục script khỏi sys.path → wrapper phải tự `sys.path.insert(0, thư_mục_scripts)`). Không viết Python nhiều dòng inline trong PowerShell — viết ra file.

# Bước 1 — wrapper `d:\N2\_xu_ly_nghe\scripts\llm_tay.py`
`py -I -X utf8 llm_tay.py <asr_to_script|gemini_nghe> <đối số gốc của script...>`
- Import module tương ứng, thay `module.call_agy` bằng hàm: `h = sha1(prompt)[:16]`; nếu có `d:\N2\_xu_ly_nghe\build\llm_tay\<module>\<h>.out.txt` → trả `(0, nội dung, '')`; nếu chưa → ghi prompt ra `<h>.prompt.md` (UTF-8) rồi trả `(1, '', 'cho tra loi')`.
- Đọc code `run_lot` / `run_chunk` / `main`: tắt mọi `time.sleep`, đặt `WORKERS = 1` (và `--workers 1`), và nếu vòng retry (MAX_RETRY) sinh thêm prompt khác (thêm `extra` báo lỗi) thì chỉ để lại prompt lần đầu khi chưa có câu trả lời (vd. đặt MAX_RETRY = 0 trong wrapper; lần chạy sau nếu câu trả lời của bạn hỏng, script sẽ tạo prompt mới có `extra` báo lỗi → bạn trả lời prompt mới đó).
- Không sửa `asr_to_script.py`, `gemini_nghe.py`.
- Quy trình mỗi lượt: chạy wrapper → các file `.prompt.md` mới xuất hiện → bạn đọc từng prompt và ghi câu trả lời (chỉ JSON đúng định dạng prompt yêu cầu) vào `<h>.out.txt` → chạy lại wrapper → script kiểm tra và ghi kết quả. Lặp tới khi không còn prompt chưa trả lời và không còn câu hỏng.

# Bước 2 — script 問題4, 問題5 kỳ 2025-12 (kỳ này không có PDF script; đã có bản Whisper chép lời)
`py -I -X utf8 llm_tay.py asr_to_script 2025-12`
- Đọc `main()`/`run_lot()` trước: xác nhận `build\asr_script\2025-12\m1.json…m3.json` (đã đạt) được giữ nguyên, không bị gọi lại và không bị ghi đè thành rỗng; các câu m1–m3 trong `build\items\n2-2025-12.json` không bị mất script. Bản sao lưu gốc: `build\items\n2-2025-12.before_asr.json` (đừng xóa). Nếu `main()` sẽ ghi đè items làm mất kết quả m1–m3 thì trong wrapper nạp kết quả cũ từ `m*.json` vào trước khi ghi.
- Lỗi cũ ở `build\asr_script\2025-12\loi.tsv` (m4-1…m4-11, m5-1, m5-2-1, m5-2-2 — do agy hỏng). Xóa/ghi lại file này theo kết quả mới.
- Khi trả lời prompt: sửa lỗi chép tai của Whisper thành tiếng Nhật đúng, chia người nói đúng ký hiệu prompt yêu cầu, giữ đúng nội dung nghe được, không bịa thêm tình tiết. 問題4: câu nói đầu + 3 câu đáp; phương án phải khớp đáp án đã cho.
- Mục tiêu: `status.script = true` cho kỳ 2025-12 (30/30 câu có script).

# Bước 3 — dịch + giải thích mọi câu còn thiếu
Trong `build\gemini\<exam_id>\m<n>.json` (gộp thành `build\gemini\<exam_id>.vi.json`), các câu sau đang thiếu bản dịch: toàn bộ 2025-12 và 2019-07, cùng 29 câu vừa sửa nội dung ở 2023-07, 2019-12, 2018-07, 2018-12, 2013-12, 2012-12, 2011-12, 2010-12.
- Trước tiên viết `scripts\llm_tay_thieu.py` liệt kê, với mọi `build\items\n2-*.json`, các item chưa có mục hợp lệ trong `build\gemini\<id>\m*.json` (dùng `check_item` của gemini_nghe). In bảng theo kỳ. Đây là danh sách việc.
- Thứ tự: 2025-12 → 2023-07 → 2019-12 → 2019-07 → 2018-07 → 2013-12 → 2012-12 → 2010-12 → **2011-12 và 2018-12 làm sau cùng**: một thợ khác đang thêm câu 2011-12 m4-7 và tách 2018-12 m5-3 thành m5-3-1/m5-3-2. Trước khi làm hai kỳ này, chờ file `d:\N2\_xu_ly_nghe\build\tmp_H\XONG.txt` (kiểm mỗi 60 giây, tối đa 30 phút; quá thì làm theo items hiện có), rồi chạy lại `llm_tay_thieu.py`.
- Chạy theo từng kỳ: `py -I -X utf8 llm_tay.py gemini_nghe <exam_id> --workers 1`.
- **Gộp an toàn**: `merge()` của gemini_nghe ghi đè `<exam_id>.vi.json` từ các file `m*.json`, mà một số kỳ (2026-07, 2020-12) có bản sửa QA chỉ nằm trong `.vi.json`. Trong wrapper, thay `merge` bằng hàm: nạp `.vi.json` hiện có, chỉ THÊM/THAY các id có trong `m*.json` mà `.vi.json` chưa có hoặc vừa được làm trong lượt này; không xóa, không ghi đè mục khác.
- Khi trả lời prompt dịch: bạn là giáo viên tiếng Nhật người Việt; làm đúng MỌI yêu cầu trong prompt (số dòng `script_vi` = số dòng script, nêu "đáp án đúng là phương án số N", trích 「」 nguyên văn câu then chốt, `traps_vi` cho từng phương án sai, `vocab` 3–8 từ N2 với cách đọc kana). Dịch tự nhiên, đúng giọng; giải thích phải dựa đúng script và đúng `answer` đã cho, không bịa. Đây là nội dung học viên đọc trực tiếp — không làm qua loa, không chép mẫu lặp lại giữa các câu.
- Làm tới đâu lưu tới đó (mỗi `.out.txt` ghi ngay). Nếu chạm giới hạn sử dụng thì mọi thứ đã ghi vẫn dùng được; lượt sau chạy lại wrapper sẽ tiếp tục.

# Kiểm tra cuối
- `llm_tay_thieu.py` in 0 câu thiếu (hoặc liệt kê câu còn thiếu và lý do).
- Với mỗi kỳ đã làm: `.vi.json` có đủ id của items; json.load được.
- KHÔNG chạy `build_web.py` (người điều phối sẽ chạy).

# Quyền ghi
`d:\N2\_xu_ly_nghe\scripts\llm_tay.py`, `llm_tay_thieu.py`, `d:\N2\_xu_ly_nghe\build\llm_tay\`, `build\asr_script\2025-12\`, `build\items\n2-2025-12.json` (chỉ qua asr_to_script), `build\gemini\` (chỉ các kỳ nêu trên). KHÔNG sửa `raw\`, `build\qa\`, các items khác, script gốc, trang web. Không cài gói, không dùng mạng.

# Báo cáo
Số câu script 2025-12 đã làm; số câu đã dịch theo từng kỳ; câu còn thiếu/hỏng và lý do; số lượt prompt đã trả lời.
