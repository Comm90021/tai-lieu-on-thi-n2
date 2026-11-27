Bạn là thợ I (Codex). Làm tự chủ tới khi xong, KHÔNG hỏi lại. Báo cáo cuối ≤ 40 dòng.

# Bối cảnh
Trang luyện nghe JLPT N2: audio mỗi kỳ (mp3 gốc ~40–50 phút ở `d:\N2\_xu_ly_nghe\raw\<ky>\*.mp3`) được `d:\N2\_xu_ly_nghe\scripts\segment_audio.py` cắt thành file theo câu ở `d:\N2\Luyen nghe N2\audio\<ky>\`: `m<n>-intro.mp3` (hướng dẫn + câu ví dụ 例 của 問題n) và `m<n>-<no>.mp3` (một câu; 問題5 câu "3-1"/"3-2" dùng chung `m5-3.mp3`). Mỗi file câu = lời đọc số câu "k番" … hội thoại … câu hỏi … + khoảng lặng làm bài ở CUỐI. Mốc lưu ở `d:\N2\_xu_ly_nghe\build\<ky>\segments.json` (`segments[]: file,start,end,dur,answer_gap,confidence`), `dur`/`answer_gap` chép vào `build\items\n2-<ky>.json` (schema `d:\N2\_chung\HOP_DONG.md` mục 4). Trình phát dùng `answer_gap` để bỏ qua khoảng lặng cuối.

**Lỗi**: thuật toán cũ khớp khoảng lặng với độ dài script, ở một số kỳ bị lệch một câu (vd kỳ 2018-12: file `m1-5.mp3` thực ra là đầu câu 1 của 問題2; `m2-intro.mp3` chứa hội thoại câu 1 問題2; cả 問題2 lệch 1 câu). `validate_nghe.py` không bắt được.

**Kết quả kiểm** (thợ K, whisper nghe 6 giây đầu mỗi file): `d:\N2\_xu_ly_nghe\build\kiem_moc\<ky>.json` + `tong_hop.tsv` (ket_qua DUNG/SAI/KHONG_RO), script `scripts\kiem_moc_cat.py`.
Thợ K vẫn đang chạy nền cho các kỳ còn lại (để yên, không dừng; file của nó có thể còn được thêm). Đã có 6 kỳ: 2018-12, 2016-12, 2016-07, 2012-12, 2013-12, 2015-07 — rất nhiều SAI. Mẫu thấy được:
- 2018-12: `m1-intro.mp3` mở đầu bằng "1番 会社で…", `m1-2.mp3` = "3番", `m1-3` = "4番", `m1-4` = "5番", `m1-5` = "1番 映画を見た…" (câu 1 問題2); `m3-intro` = "一番 会社で…"; `m4-2` = "1番", `m4-4` = "3番" … `m4-11` = "10番". 2016-12 tương tự (`m1-2` = "3番", `m3-intro` = "1番 ラジオで", `m4-intro` = "5番 …").
- → Ở các bản thu này, phần hướng dẫn/câu ví dụ của mondai có thể RẤT NGẮN hoặc KHÔNG CÓ, nên thuật toán cũ (giả định intro dài) đẩy lệch cả chuỗi. Một số bản có tiếng chuông "(チーン)" ngay trước số câu, một số có nhạc "[音楽]" — ranh giới phải nằm TRƯỚC tiếng chuông.
- 15 kỳ nghi lệch theo tỷ lệ chữ/giây (ưu tiên): 2018-12, 2016-12, 2016-07, 2012-12, 2013-12, 2015-07, 2020-12, 2014-12, 2013-07, 2011-07, 2018-07, 2019-12, 2014-07, 2010-12, 2011-12.

**Phạm vi: cả 32 kỳ**, nhưng chỉ CẮT LẠI kỳ nào lệch: với mỗi kỳ, tìm mốc (bước 1) rồi so `start` hiện có trong segments.json với mốc (sai lệch ≤ 2 s là khớp). Kỳ khớp hết → ghi "khớp", không động vào. Thứ tự: 15 kỳ trên trước, rồi các kỳ còn lại (cũ → mới).

**Cách tìm mốc nhanh (bắt buộc, CPU yếu, đừng chép cả kỳ):** `ffmpeg silencedetect` trên mp3 gốc (vd noise=-35dB:d=0.8). Lượt 1: với mỗi khoảng lặng ≥ 2,5 s, cắt 4 giây ngay sau nó thành wav 16 kHz mono, gom cả kỳ vào MỘT lần gọi whisper (nhiều `-f`, `-oj`) → nhận diện "k番"/"問題n"/"例". Lượt 2: chỉ ở các đoạn còn thiếu mốc, làm tương tự với khoảng lặng ≥ 0,8 s trong đoạn đó. Nếu `build\asr\<ky>\lines.json` đã có (2010-07…2014-07, 2025-12) thì lấy mốc từ đó trước. Thời gian đích: ≤ 5 phút/kỳ.
- Nếu không thấy mốc "問題n" thì intro n = từ hết câu cuối mondai trước tới mốc 1番 của n (có thể rất ngắn; vẫn tạo file intro, tối thiểu 1 s; nếu thực sự không có gì thì cho intro = 1 s lặng và ghi chú).

# Việc
1. Viết `d:\N2\_xu_ly_nghe\scripts\cat_theo_moc.py <ky> [--dry-run]`: cắt lại một kỳ theo **mốc lời đọc**:
   - Lấy thời điểm các mốc "問題n" và "k番" trong mp3 gốc bằng whisper.cpp: `d:\N2\_cong_cu\whisper_I\bin\whisper-cli.exe`, model `d:\N2\_cong_cu\whisper_I\models\ggml-small.bin`, `-l ja -t 4 -ng -oj` (wav 16 kHz mono), theo cách tìm mốc nhanh ở trên (`build\asr\<ky>\lines.json` nếu có: định dạng xem `scripts\asr_to_lines.py`).
   - Chuẩn hóa số (toàn-giác, Hán: 一二三…十一十二, "いちばん"…) như `kiem_moc_cat.py`. Thứ tự mốc phải khớp cấu trúc items (số mondai, số câu mỗi mondai, câu ví dụ 例 nằm trong intro). Dùng script (`question_ja`, dòng đầu `script`) để phân biệt khi whisper nghe sai số.
   - Ranh giới: intro n = [mốc 問題n, mốc 1番 của n); câu k = [mốc k番, mốc kế tiếp) (mốc kế tiếp = (k+1)番, 問題(n+1), hoặc hết hội thoại cuối bài). Kéo mỗi ranh giới về giữa/khởi đầu khoảng lặng gần nhất (±1,5 s, `ffmpeg silencedetect`) để không cắt vào lời. Giữ khoảng lặng làm bài ở cuối file như cách cũ (đọc `segment_audio.py`: giới hạn độ dài lặng cuối, cách tính `answer_gap`, tham số mã hóa mono 48 kbps) — TÁI DÙNG hàm của segment_audio.py nếu được, không viết lại mã hóa khác.
   - Ghi `segments.json` (cùng schema; `confidence` = mức chắc của mốc), cập nhật `dur`/`answer_gap` trong items, mã hóa lại các file audio của kỳ. KHÔNG đổi chữ trong items (script/options/answer) và KHÔNG đụng `build\gemini\`.
   - Trước khi ghi: sao lưu `segments.json` → `segments.before_moc.json`, items → `build\tmp_I\bak\n2-<ky>.json`, thư mục audio của kỳ → `build\tmp_I\bak_audio\<ky>\` (xóa bản sao audio khi kỳ đó đã kiểm đạt).
2. Chạy cho mọi kỳ trong phạm vi. Kỳ không có file SAI thì KHÔNG cắt lại.
3. Kiểm mỗi kỳ đã cắt lại:
   - Xóa `build\kiem_moc\<ky>.json` rồi chạy lại `kiem_moc_cat.py` cho kỳ đó (đọc code để biết cách chạy một kỳ; nếu chỉ chạy được tất cả thì thêm tham số chọn kỳ) → mọi file DUNG (KHONG_RO chấp nhận được nếu tự kiểm bằng cách khác).
   - Tỷ lệ chữ script / giây lời (dur − answer_gap) của mọi câu nằm trong [1,6; 7,5] (mẫu: `scripts\` không có sẵn — viết hàm trong `cat_theo_moc.py`), trừ trường hợp giải thích được.
   - `validate_nghe.py <ky>`: 0 errors (nếu validator so số câu với `build\<ky>\audit.json` mà không khớp vì lý do khác thì ghi lại, không sửa validator).
4. KHÔNG chạy `build_web.py` (người điều phối chạy).

# Môi trường
Windows, PowerShell 5.1 (không có `&&`). Python có pypdf/pypdfium2: `C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe` (lệnh `py` có thể không có trong sandbox; Python 3.11 có sẵn cũng được, luôn `-I -X utf8`). ffmpeg/ffprobe: `d:\N2\_xu_ly_nghe\tools.json` (BOM → `utf-8-sig`). Máy có thể đang chạy tiến trình whisper khác — để yên, không dừng.

# Quyền ghi
`d:\N2\_xu_ly_nghe\scripts\cat_theo_moc.py` (mới), sửa nhỏ `kiem_moc_cat.py` (chỉ để chạy một kỳ), `d:\N2\_xu_ly_nghe\build\<ky>\` và `build\items\n2-<ky>.json` (chỉ dur/answer_gap) của các kỳ trong phạm vi, `d:\N2\Luyen nghe N2\audio\<ky>\`, `build\kiem_moc\`, nháp `build\tmp_I\`. KHÔNG sửa `raw\`, `build\gemini\`, `build\qa\`, `segment_audio.py`, validator, trang web. Không dùng mạng.

# Báo cáo
Bảng theo kỳ: số file cắt lại, kết quả kiểm lại (DUNG/SAI/KHONG_RO), tỷ lệ chữ/giây ngoài khoảng, validate. Kỳ nào bỏ dở và lý do.
