# Đề bài: viết script DÒ + PHÂN LOẠI bản thu nghe JLPT N2 (chỉ đọc, không cắt)

## Bối cảnh
- Thư mục làm việc: `d:\N2\_xu_ly_nghe` (không phải git). 32 kỳ: 2010-07 … 2026-07 (danh sách: `kiem_moc_cat.list_ky()`).
- Audio gốc cả kỳ (mp3 ~45 phút): `run_ky.inputs(ky)[2]` (nằm ở `raw\<ky>\*.mp3`).
- Cấu trúc câu hỏi mong đợi: `build\items\n2-<ky>.json` (xem hàm `items_in()` trong `scripts\cat_theo_moc.py` để biết cách đếm số câu mỗi 問題1–5).
- Các bản thu khác nhau về khuôn: có kỳ đọc đủ lời mở đầu + 「問題1」+ hướng dẫn + 例 + 「1番」…; có kỳ cũ gần như không có hướng dẫn, chỉ có 「1番」; có kỳ có thêm lời chào kênh YouTube ở cuối/đầu; 問題5 câu 3 có hướng dẫn riêng 「まず話を聞いてください。それから2つの質問を聞いて…」; số câu có khi đọc 「一番」/「いちばん」. Script cắt hiện tại xử lý chung một kiểu nên phải chữa tay từng kỳ. Mục tiêu của bước này: **đo từng bản thu, gán nó vào một "kiểu" (type)** để bước sau cắt theo kiểu.
- Công cụ có sẵn, hãy IMPORT và dùng lại, KHÔNG sửa các file này:
  - `scripts\cat_theo_moc.py`: `detect(source, work)` (silencedetect, cache `build\tmp_I\<ky>\silences.json`), `extract()`, `MARK`, `END`, `INSTRUCTION`, `ANNOTATION`, `normalize()`, `items_in()`.
  - `scripts\kiem_moc_cat.py`: `WHISPER`, `MODEL` (whisper.cpp small, chạy `-l ja -t 2`), `HIRA_NUM`, `kanji_val()`, `norm()`, `read_whisper_json()` (đọc JSON whisper bỏ byte UTF-8 lỗi), `ffmpeg_path()`, `list_ky()`.
- Python: `C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -I -X utf8`.

## Việc phải làm
Viết `scripts\phan_loai_audio.py`, dùng: `python ... scripts\phan_loai_audio.py <ky> [<ky> ...]` hoặc `--all`, tùy chọn `--jobs N` (mặc định 2 kỳ song song; whisper luôn `-t 2`).

Với mỗi kỳ:
1. Lấy khoảng lặng bằng `detect()` (dùng cache sẵn có).
2. Chọn **điểm dò** = điểm kết thúc mọi khoảng lặng ≥ 3.0 s, cộng thêm t=0. Với mỗi điểm cắt 1 clip 7 s (16 kHz mono) và chép bằng whisper. Gom nhiều clip vào 1 lần gọi whisper-cli (nhiều `-f`) để chỉ nạp model 1 lần. Cache clip + JSON ở `build\phan_loai\wav\<ky>\<ms>.wav(.json)`; chạy lại thì dùng cache, không chép lại.
3. Chép thêm **đầu** (0–120 s) và **đuôi** (120 s cuối) của bản thu thành đoạn dài có mốc giờ từng câu (whisper `-oj`, lấy `offsets`).
4. Gắn nhãn cho text mỗi điểm dò (sau `normalize`, chấp nhận số Ả Rập / kanji / hiragana như `kiem_moc_cat`):
   `SO:k` (đọc số câu k番), `MONDAI:n` (問題n), `HD` (lời hướng dẫn, regex `INSTRUCTION`), `VD` (例/例題), `CHUONG` (chú thích chuông/nhạc `ANNOTATION`), `HET` (regex `END`), `HAI_CH` (2つの質問 / 質問1 / 質問2), `NGOAI` (nội dung ngoài đề: チャンネル, 登録, 動画, ご視聴, YouTube, 字幕…), `RONG` (không có chữ).
5. Tính đặc trưng (features) và ghi `build\phan_loai\<ky>.json`:
```json
{
  "ky": "2012-07", "duration": 2650.1,
  "expected": {"1": 5, "2": 6, "3": 5, "4": 12, "5": 4},
  "gaps": {"n_ge_3s": 0, "n_ge_8s": 0, "median_ge_3s": 0.0},
  "head": [{"t": 0.0, "text": "..."}], "tail": [{"t": 2530.0, "text": "..."}],
  "probes": [{"t": 123.4, "gap": 9.1, "text": "...", "tags": ["SO:3"]}],
  "features": {
    "mo_dau": "chuan | vao_thang | ngoai_de",
    "mondai_doc": {"1": true, "2": true, "3": false, "4": false, "5": true},
    "huong_dan": {"1": true, "...": false},
    "vi_du": {"1": true, "...": false},
    "so_cau_doc_ty_le": 0.92,
    "so_cau_thieu": ["m2-3", "m4-7"],
    "so_kanji_hira": false,
    "chuong": false,
    "het_tai": 2600.2,
    "duoi_ngoai_de_s": 0.0,
    "dau_ngoai_de_s": 0.0,
    "m5_hai_cau_hoi": true
  },
  "kieu": "A", "kieu_phu": ["+NGOAI", "+2Q"], "ghi_chu": ["..."]
}
```
   - `mo_dau`: `chuan` nếu 120 s đầu có lời mở đầu thi / 問題1 + hướng dẫn; `vao_thang` nếu vào thẳng 1番; `ngoai_de` nếu trước nội dung đề có ≥ 10 s lời ngoài đề.
   - `so_cau_doc_ty_le`: số câu (theo `expected`) tìm được nhãn `SO:k` ở một điểm dò nằm đúng thứ tự trong đúng 問題 / tổng số câu. Ghép thứ tự đơn giản: đi lần lượt theo thời gian, `MONDAI:n` chuyển sang 問題n, `SO:k` thuộc 問題 hiện tại; nếu không có `MONDAI` thì khi gặp `SO:1` sau `SO:k` lớn hơn thì coi là sang 問題 kế tiếp. `so_cau_thieu` liệt kê câu không tìm thấy.
   - `het_tai`: giờ của nhãn `HET` cuối cùng; `duoi_ngoai_de_s` = thời lượng có tiếng (không phải lặng) sau `het_tai` hoặc sau câu cuối.
6. **Gán kiểu tạm** (quy tắc ghi thành hằng số đầu file để sửa dễ):
   - `A` (đầy đủ): `huong_dan` đúng ở ≥ 4/5 問題 và `so_cau_doc_ty_le` ≥ 0.8.
   - `B` (chỉ đọc số câu): `huong_dan` ≤ 1/5 và `so_cau_doc_ty_le` ≥ 0.6.
   - `C` (thiếu mốc): `so_cau_doc_ty_le` < 0.6.
   - `M` (lai): còn lại.
   - `kieu_phu`: `+NGOAI` (đầu hoặc đuôi ngoài đề ≥ 10 s), `+2Q` (m5 có HAI_CH), `+KANJI` (số đọc kanji/hiragana), `+CHUONG`.
7. Sau khi chạy, ghi/ cập nhật `build\phan_loai\tong_hop.md`: bảng 1 dòng/kỳ (ky | kiểu | kiểu phụ | mo_dau | 問題 có đọc | hướng dẫn | 例 | tỷ lệ số câu | câu thiếu | het_tai | đuôi ngoài đề s) + cuối bảng đếm số kỳ mỗi kiểu. Bảng tổng hợp đọc tất cả `<ky>.json` đang có (không chỉ kỳ vừa chạy).

## Ràng buộc
- CHỈ ĐỌC dữ liệu: không ghi gì ngoài `build\phan_loai\` và file script mới. Không động vào `build\<ky>\segments.json`, `build\items\`, `build\tmp_I\` (trừ cache `silences.json` mà `detect()` tự tạo), audio trên web `Luyen nghe N2\`.
- Không sửa các script có sẵn.
- Comment ngắn bằng tiếng Việt.

## Kiểm thử rồi DỪNG
Chạy thử 3 kỳ: `2025-12` (bản mới, đã cắt đúng), `2012-07` (bản cũ, ít hướng dẫn), `2019-07` (có lời chào kênh YouTube ở cuối). Kiểm tra JSON hợp lệ và bảng `tong_hop.md` có 3 dòng. KHÔNG chạy `--all` (Opus sẽ tự chạy).

## Báo cáo cuối (ngắn)
Lệnh chạy, thời gian chạy mỗi kỳ, bảng 3 dòng của `tong_hop.md`, điểm nào chưa chắc trong quy tắc gán kiểu.
