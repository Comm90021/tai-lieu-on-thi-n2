Bạn là thợ E (Codex). Làm tự chủ tới khi xong, KHÔNG hỏi lại. Báo cáo cuối ≤ 40 dòng.

# Nhiệm vụ: chép lời (ASR) audio đề nghe JLPT N2 kỳ 12/2025 bằng whisper.cpp chạy CPU
Kỳ 12/2025 không có script lời thoại ở bất kỳ nguồn nào → cần máy nghe chép lại để làm script.

Máy Windows, PowerShell 5.1 (không có `&&`). CPU Intel i7-8650U 4 nhân, RAM 16 GB, KHÔNG có GPU NVIDIA. Python `py -I -X utf8 <file.py>`. ffmpeg/ffprobe: đường dẫn tuyệt đối trong `d:\N2\_xu_ly_nghe\tools.json` (có BOM → `utf-8-sig`).

## Bước
1. Tải bản build Windows CPU mới nhất của whisper.cpp từ GitHub releases (`https://github.com/ggml-org/whisper.cpp/releases`, gói kiểu `whisper-bin-x64.zip`; KHÔNG cần bản CUDA) vào `d:\N2\_cong_cu\whisper\bin\`. Tìm exe CLI (`whisper-cli.exe` hoặc `main.exe`).
2. Tải model `ggml-large-v3-turbo-q5_0.bin` từ `https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin` vào `d:\N2\_cong_cu\whisper\models\`. (Nếu chạy quá chậm > 1,5× thời lượng audio, đổi sang `ggml-small.bin`.)
3. Chuyển audio sang WAV 16 kHz mono: nguồn `d:\N2\_xu_ly_nghe\raw\2025-12\JLPT N2 12.2025 Choukai.mp3` → `d:\N2\_xu_ly_nghe\build\asr\2025-12\full.wav`.
4. Chạy thử 60 giây đầu để đo tốc độ, rồi chạy cả file: tiếng Nhật (`-l ja`), 4 luồng (`-t 4`), xuất JSON có timestamp từng đoạn (`-oj` hoặc `--output-json-full`) và SRT, vào `d:\N2\_xu_ly_nghe\build\asr\2025-12\`. Chạy nền được thì chạy nền, chờ xong.
5. Viết `d:\N2\_xu_ly_nghe\scripts\asr_to_lines.py`: đọc JSON whisper → `build\asr\2025-12\lines.json` = `[{start, end, text}]` (gộp đoạn quá ngắn, bỏ đoạn rỗng/lặp ảo giác kiểu "ご視聴ありがとうございました"), và in vị trí các mốc "問題1…5", "N番" tìm thấy (thời gian) để thợ cắt audio dùng đối chiếu.
6. Viết script chung để chạy lại cho kỳ khác: `asr_ky.py <ky>` (bước 3–5).

## Phạm vi: mọi kỳ thiếu lời thoại
- Trước bước 1: với mọi kỳ đã tải trong `d:\N2\_xu_ly_nghe\raw\<ky>\` (đọc `raw\manifest.json` + `raw\download_log.tsv`; 20 kỳ cũ có thể còn đang tải — kỳ nào mp3 chưa đủ thì chờ/kiểm lại sau), đếm số dòng lời thoại (`男：`, `女：`, `男:`, `女:`) trong PDF script bằng pypdf. Kỳ nào < 50 dòng thoại → coi là thiếu lời thoại, đưa vào danh sách ASR (chắc chắn có 2025-12).
- Chạy bước 3–5 cho mọi kỳ trong danh sách (`build\asr\<ky>\`).

## Dọn dẹp (người dùng yêu cầu — bắt buộc)
Sau khi chạy xong và kiểm tra `lines.json` của mọi kỳ trong danh sách đạt (có nội dung, có mốc 問題/番): **xóa** `d:\N2\_cong_cu\whisper\` (exe + model) và các file `full.wav` trong `build\asr\`. Giữ lại `lines.json`, JSON/SRT của whisper và các script `.py`. Ghi vào báo cáo dung lượng đã xóa.

## Quyền ghi
- `d:\N2\_cong_cu\whisper\` (công cụ + model)
- `d:\N2\_xu_ly_nghe\build\asr\`
- `d:\N2\_xu_ly_nghe\scripts\asr_to_lines.py`, `asr_ky.py`
Không đụng file khác.

## Báo cáo
Đường dẫn exe + model; tốc độ (giây xử lý / giây audio); tổng thời gian; số dòng; bảng mốc 問題/番 tìm thấy; 15 dòng mẫu đầu 問題1 1番; nhận xét chất lượng nhận dạng.
