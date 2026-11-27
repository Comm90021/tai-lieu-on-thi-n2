Bạn là thợ code C (Codex). Làm việc tự chủ tới khi xong, KHÔNG hỏi lại; chỗ mơ hồ thì tự chọn phương án hợp lý và ghi vào báo cáo. Cuối cùng in báo cáo ≤ 70 dòng.

# Nhiệm vụ: tách script + đáp án đề nghe JLPT N2 và băm audio thành file từng câu
Cho trang "Luyện nghe N2" (người dùng thi N2 ngày 06/12/2026, nghe yếu). Làm thử kỳ **2026-07** cho thật chắc, đạt thì chạy tiếp 11 kỳ còn lại đã tải.

Máy Windows, PowerShell 5.1 (KHÔNG có `&&`, dùng `;`). Python 3.14: `py -I -X utf8 <file.py>`; viết script ra file. `pypdf` đã cài. ffmpeg/ffprobe: đường dẫn tuyệt đối trong `d:\N2\_xu_ly_nghe\tools.json` (file có BOM → đọc bằng `encoding="utf-8-sig"`; PATH chưa có ffmpeg).

## Đọc trước (bắt buộc)
1. `d:\N2\_chung\HOP_DONG.md` — **mục 4 là schema đầu ra** (tuân thủ tuyệt đối): `build\items\<exam_id>.json` gồm `id, ky, label, status, mondai[{n, kind, kind_vi, intro_audio, instr_ja, items[{id, no, audio, dur, answer_gap, question_ja, options[{so,text,vi,img}], answer, script[{sp,ja,vi}], explain_vi, traps_vi, vocab}]}]`. Để trống `vi`, `explain_vi`, `traps_vi`, `vocab` (Gemini làm sau).
2. `d:\N2\_xu_ly_nghe\raw\manifest.json` — 32 kỳ (mới nhất trước), tên file mp3/script/đề của từng kỳ. Đã tải 12 kỳ vào `d:\N2\_xu_ly_nghe\raw\<ky>\`: 2026-07, 2025-12, 2025-07, 2024-12, 2024-07, 2023-12, 2023-07, 2022-12, 2022-07, 2021-12, 2021-07, 2020-12. Đáp án tổng: `raw\_dap_an\ĐÁP ÁN JLPT N2 (update 27.10.2026).pdf` (33 trang, mỗi trang 1 kỳ, kỳ 2026-07 ở trang 33; bố cục bảng lẫn khi trích chữ).
3. Script có sẵn để tham khảo: `d:\N2\_xu_ly_nghe\scripts\pdf_probe.py`.

## Hiện trạng dữ liệu (đã dò)
- **PDF script** có lớp chữ sạch. Dạng (2026-07):
  ```
  1番 正解：2
  会社で男の人と女の人が話しています。女の人はこの後まず何をしますか？
  男：ね、来月の…
  女：うん、任せて。
  …
  女の人はこの後まず何をしますか？
  ```
  Đáp án nằm ngay trong script (`正解：x`); người nói `男`/`女` (có thể có nhãn khác: `男1`, `先生`, `アナウンサー`…). Dòng tình huống đầu là người dẫn (`sp: "ナ"`), câu hỏi cuối lặp lại cũng là `ナ`. Các năm có thể khác định dạng chút — viết parser chịu được biến thể, in cảnh báo khi gặp dòng lạ.
- **問題3 (概要理解)**: phương án đọc trong audio, có trong script → lấy làm `options`. **問題4 (即時応答)**: 1 câu nói + 3 câu đáp `1. … 2. … 3. …` trong script → `question_ja` là câu nói đầu, `options` là 3 câu đáp. **問題5**: câu 1, 2 phương án trong script; câu 3 có 質問1/質問2 với phương án in trong đề → 2 item `no:"3-1"`,`"3-2"` dùng chung 1 audio.
- **PDF đề** (`<ky>.pdf`, ưu tiên bản "update"; kỳ 2025-12 dùng `17.N2 12-2025 _260603.pdf`) có lớp chữ, phần 聴解 ở các trang cuối; furigana bị tách thành dòng riêng (vd "祖 / そ / 父 / ふ") → phải lọc. Phương án in sẵn cho 問題1, 問題2, 問題5-3 lấy từ đây. Nếu phương án là **hình** (không có chữ) → render vùng/trang đó thành PNG (dùng `pypdfium2` nếu cài được bằng `py -I -m pip install pypdfium2`, hoặc ảnh nhúng trong PDF) lưu `d:\N2\Luyen nghe N2\audio\<ky>\img\m<n>-<no>.png`, đặt vào `options[].img` (hoặc thêm trường item `img` — ghi rõ trong báo cáo), `text` = "(hình 1)"….
- **Kỳ 2025-12**: PDF script chỉ có câu hỏi + đáp án, KHÔNG có lời thoại → vẫn tách câu hỏi/đáp án/phương án, `script: []`, `status.script=false`, vẫn cắt audio theo số câu.
- **MP3**: 1 file liền ~45–50 phút/kỳ, stereo 44.1/48 kHz.

## Cách cắt audio (phần khó — làm cẩn thận)
- Mỗi câu trong một mondai là một file: `d:\N2\Luyen nghe N2\audio\<ky>\m<n>-<no>.mp3` (`<no>` như `1`, `2`, … `3` cho 問題5-3); lời hướng dẫn + câu ví dụ 例 của mỗi mondai (và phần mở đầu chung trước 問題1 gộp vào `m1-intro`) là `m<n>-intro.mp3`.
- Mỗi file câu bắt đầu ở lời "N番" (hoặc ngay trước) và kết thúc trước lời câu kế tiếp, **giữ khoảng lặng làm bài ở cuối nhưng cắt tối đa 12 giây**; ghi `answer_gap` (giây lặng thực tế giữ lại ở cuối) và `dur`.
- Tìm mốc: `ffmpeg -af silencedetect=noise=-35dB:d=1.5` (thử ngưỡng) → các khoảng lặng; khoảng lặng làm bài (thường 8–20 giây, 問題4 ngắn hơn) là ứng viên ranh giới. Lưu ý trong 問題2 có khoảng lặng đọc phương án **ngay sau câu hỏi đầu** (trước hội thoại) — không phải ranh giới. Kết hợp cấu trúc biết trước (số câu từng mondai, có 例 ở đầu mỗi mondai) + độ dài script mỗi câu (ước lượng thời lượng nói ≈ số ký tự / tốc độ, hiệu chỉnh theo kỳ) → chọn ranh giới bằng quy hoạch động/ghép tối ưu. Xuất `d:\N2\_xu_ly_nghe\build\<ky>\segments.json` (mỗi file: start/end gốc, độ dài, điểm tin cậy) và cảnh báo câu nghi ngờ.
- Nếu tin cậy thấp, có thể dùng thêm nhận dạng giọng nói để bắt lời "番" (vd. `vosk` model tiếng Nhật nhỏ, hoặc `faster-whisper` nếu cài được với Python hiện có) — chỉ khi thật cần, ghi rõ trong báo cáo.
- Cắt + nén trong 1 lệnh ffmpeg: mono, 48 kbps, libmp3lame (`-ac 1 -b:a 48k`).
- KHÔNG xóa mp3 gốc trong `raw\`.

## Đáp án
Lấy từ `正解` trong script; đối chiếu với file đáp án tổng (trang của kỳ đó). Lệch → in danh sách, ưu tiên script nếu file đáp án đọc không chắc. Với 2025-12 lấy `正解` trong PDF câu hỏi.

## Quyền ghi (chỉ ở đây)
- `d:\N2\_xu_ly_nghe\scripts\` — file MỚI của bạn: `parse_script.py`, `parse_options.py`, `segment_audio.py`, `make_items.py`, `validate_nghe.py`, `run_ky.py` (chạy trọn 1 kỳ: `py -I -X utf8 run_ky.py 2026-07` / `--all-downloaded`). KHÔNG sửa các file có sẵn của thợ khác (`build_web.py`, `check_web.js`, `gemini_nghe.py`, `prompt_nghe.md`, `drive_manifest.py`, `download_exams.py`, `pdf_probe.py`).
- `d:\N2\_xu_ly_nghe\build\items\`, `d:\N2\_xu_ly_nghe\build\<ky>\`
- `d:\N2\Luyen nghe N2\audio\<ky>\` (KHÔNG đụng `audio\mock\`)
KHÔNG ghi vào `raw\` (chỉ đọc).

## Kiểm tra (`validate_nghe.py`)
- Số item theo mondai khớp script (thường m1:5, m2:5–6, m3:5, m4:11–12, m5:3 câu → 4 item); mỗi file audio tồn tại, 5 giây–4 phút; mốc trong `segments.json` tăng dần, nằm trong thời lượng gốc; tổng thời lượng các mảnh + phần bỏ đi ≈ bản gốc.
- `answer` 1–4 (問題4: 1–3) và khớp đáp án tổng (in lệch).
- Mỗi item có `question_ja` và `options` (trừ trường hợp hình); script không rỗng (trừ 2025-12).
- Kiểm tra chéo cắt audio: độ dài từng file câu so với độ dài script (tương quan hợp lý); in bảng 10 câu lệch nhất.

## Thứ tự
1. Làm trọn 2026-07, chạy validate, tự nghe-thử bằng cách kiểm tra số liệu (không nghe được thì dựa vào thống kê). In bảng segments của kỳ này vào báo cáo.
2. Đạt thì chạy 11 kỳ còn lại; kỳ nào lỗi thì ghi rõ, không chặn kỳ khác.

## Báo cáo cuối
Cách chạy; bảng tóm tắt từng kỳ (số item/mondai, số file audio, cảnh báo, lệch đáp án, độ tin cậy cắt); bảng segments 2026-07; các biến thể định dạng script đã gặp; việc chưa làm được.
