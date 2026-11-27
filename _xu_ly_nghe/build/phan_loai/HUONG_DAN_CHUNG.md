# Hướng dẫn chung cho thợ sửa audio nghe N2 (25/11/2026)

## Đường dẫn
- Gốc: `d:\N2\_xu_ly_nghe` (không phải git). Chạy lệnh từ thư mục này.
- Audio gốc cả kỳ: `raw\<ky>\*.mp3` (file mp3 duy nhất trong thư mục đó).
- Mốc cắt hiện tại: `build\<ky>\segments.json` (`segments[]` có `file`, `start`, `end`, `dur`). Audio đã cắt nằm trên web `d:\N2\Luyen nghe N2\audio\<ky>\m<n>-<no>.mp3`.
- Cấu trúc câu hỏi + script từng câu: `build\items\n2-<ky>.json`.
- Thư mục làm việc của công cụ cắt: `build\tmp_I\<ky>\`.
- Python thường: `py -I -X utf8 <script>`. Riêng `scripts\cat_theo_moc.py` chạy bằng `C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -I -X utf8`.
- Không viết Python nhiều dòng inline trong PowerShell: viết ra file `.py` trong `build\phan_loai\nghe_tay\` rồi chạy.

## Nghe một đoạn bằng whisper (để tìm mốc lời đọc)
1. ffmpeg: lấy đường dẫn bằng `py -I -X utf8 -c "import sys; sys.path.insert(0, r'd:\N2\_xu_ly_nghe\scripts'); import kiem_moc_cat as k; print(k.ffmpeg_path())"`.
2. Cắt wav: `<ffmpeg> -nostdin -y -ss <giây bắt đầu> -t <số giây> -i <mp3> -ar 16000 -ac 1 build\phan_loai\nghe_tay\<ky>\w<giây>.wav`
3. Chép: `d:\N2\_cong_cu\whisper_I\bin\whisper-cli.exe -m d:\N2\_cong_cu\whisper_I\models\ggml-small.bin -l ja -t 2 -oj -f <wav>` → ra `<wav>.json`; mỗi phần tử `transcription[]` có `offsets.from/to` (ms, tính từ đầu wav) và `text`. Giờ thật = giây bắt đầu + offset/1000. Đọc JSON bằng `errors="replace"` (whisper hay cắt đôi ký tự UTF-8).
4. Cửa sổ 30–60 s là vừa. Lời đọc số câu có dạng 「1番」「一番」「いちばん」; đầu mỗi 問題 có 「問題5」 + hướng dẫn; 「では始めます」 đứng trước câu đầu. Cẩn thận: 「1番の電子辞書」 trong phương án KHÔNG phải lời đọc số câu.

## Cắt lại một kỳ bằng mốc tay
1. Mốc tay: `build\tmp_I\<ky>\moc_tay.json` — mảng `[{"time": <giây>, "number": <k>, "kind": "number"|"section", "text": "<k>番<câu đầu tiên của script câu đó>", "note": "<bằng chứng whisper>"}]`. `kind:"section"` dùng cho 「問題n」 (`number` = n, `text` = "問題n"). `time` = lúc bắt đầu nói 「k番」. Ví dụ có sẵn: `build\tmp_I\2010-12\moc_tay.json`, `build\tmp_I\2011-07\moc_tay.json`.
2. Cất kết quả lần trước: trong `build\tmp_I\<ky>\` đổi tên `publication.json`, `result.json`, `plan.json`, `alignment.json`, `verification_started.json` (cái nào có) → thêm đuôi `.lanN` (N = số chưa dùng, vd đã có `.lan1` thì dùng `.lan2`).
3. Chạy: `$env:CAT_EP_CAT='1'; $env:CAT_BO_KIEM_CU='1'; & <python Codex> -I -X utf8 scripts\cat_theo_moc.py <ky>`. Script tự sao lưu audio cũ, cắt, rồi tự chạy kiểm. Dòng in cuối + `build\tmp_I\<ky>\result.json` cho biết trạng thái. Nếu báo "Còn mốc chưa đủ bằng chứng: <file>" → nghe thêm vùng đó, bổ sung mốc tay, cất lại (bước 2), chạy lại.
4. Kiểm sau cắt (cả 3 phải đạt):
   - `py -I -X utf8 scripts\kiem_moc_cat.py <ky>` → báo cáo `build\kiem_moc\<ky>.json`, cần 0 SAI.
   - `py -I -X utf8 scripts\kiem_cuoi.py <ky>` → cần ĐẠT.
   - `py -I -X utf8 scripts\validate_nghe.py <ky>` → 0 lỗi.

## Ràng buộc
- Chỉ đụng vào kỳ được giao (và file được giao). Không sửa `cat_theo_moc.py`, `segment_audio.py`, không xóa thư mục sao lưu (`build\tmp_I\bak_audio`, `bak`).
- Không chạy `build_web.py` (Opus chạy một lần cuối).
- Báo cáo cuối ngắn: mốc đã thêm (giờ + bằng chứng whisper), trạng thái 3 lệnh kiểm, điều gì còn nghi.
