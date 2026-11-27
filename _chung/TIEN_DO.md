# Tiến độ — Luyện nghe N2 + 32 đề web

## 25/11/2026 ~20:00 — DỰ ĐOÁN ĐỀ 12/2026 (thư mục `d:\N2\_du_doan\`)
- Hợp đồng `_du_doan\HOP_DONG_DU_DOAN.md`; đề bài Codex `DE_BAI_C1_codex.md`; nhãn `nhan\` (H1–H5 Haiku, đủ 100%; Opus gộp 9 biến thể ngữ pháp `tmp\ngu_phap\gop_opus.py`); câu hỏng không đưa vào đề: `nhan\loai_tru.json` (ghi tay, script chưa đọc file này — kiểm thủ công: 8 đề không dính câu nào).
- Chạy lại: `py -I -X utf8 d:\N2\_du_doan\scripts\chay.py --xuat` (~5 phút, seed cố định) → rồi `py -I -X utf8 d:\N2\_xu_ly_nghe\scripts\build_web.py` + 2 `check_web.js`.
- 4 đề đọc vào `JLPT N2 - 32 đề web\data\du-doan-*.js` + `du_doan.js`; 4 đề nghe vào `_xu_ly_nghe\build\items\du-doan-*.json` (web nghe 36 kỳ). Web 2 trang có khu "🎯 Đề dự đoán 12/2026" (H6 Haiku; bản lưu app.js gốc ở `_du_doan\tmp\web_bak\`).
- Trang báo cáo `d:\N2\Du doan N2\` (H7 Haiku, script `_du_doan\scripts\dung_trang.py`) đọc `ket_qua\*.json` + `_du_doan\nhan_xet.json` (Opus viết nhận xét).
- Kết quả chính: tránh lặp gần (V, L4), 問題4 cách 3 kỳ, hạn ngạch loại từ, đáp án dàn đều; kiểm chứng ngược giữ lại: L4 40%, G 18%, V 9% (Hit@4n); 4 đề chứa ~19% ngữ pháp, ~7% từ vựng đề thật.
- **XONG ~21:30 — Opus tự nghiên cứu lại** (`d:\N2\_du_doan\opus\`: `nghien_cuu.py` → `ket_qua.json`, `nhip_l4.py` → `nhip.json`, `kiem_nhip.py`, `lap_nguyen_van.py`, `viet_nghien_cuu.py` → `nhan_xet.json["nghien_cuu"]`, rồi `scripts\dung_trang.py`). Trang báo cáo có mục "Nghiên cứu & chứng minh" (11 khối). Khớp Codex mọi số chính; sửa: bỏ kèo "cách 11 kỳ/7/2021" (không lặp ở 2018–2026), thêm luật nhịp 問題4 (đẩy xuống biểu hiện của 1–2 kỳ trước) vào `ghep_de.py` → đề nghe dự đoán đã xuất lại. Luật "Opus tự nghiên cứu, Codex chỉ viết code" đã ghi vào `C:\Users\user\.claude\CLAUDE.md` (luật cứng 5).
- **~22:00 — 1 đề do Opus tự chọn** (`_du_doan\opus\de_opus.py --ghi`): id `du-doan-chot`, nhãn "Đề dự đoán (Opus)", thay 4 đề máy ghép (đã cất ở `_du_doan\ket_qua\de_codex_cu\`). LƯU Ý: chạy lại `chay.py --xuat` sẽ chép đè 4 đề cũ vào web → sau đó phải chạy lại `de_opus.py --ghi` + `build_web.py`. Báo cáo xuất riêng: `d:\N2\Du doan N2\Bao cao quy luat de N2.html` + `.pdf` (`_du_doan\opus\xuat_bao_cao.py`).
- (cũ) **VIỆC CHỜ (người dùng dặn note lại, 25/11 ~20:30):** người dùng muốn **Opus tự làm đầu não nghiên cứu** — tự tính số liệu cụ thể và chứng minh (so với xác suất ngẫu nhiên, ví dụ thật từng kỳ, kiểm chứng ngược từng kỳ kèm từ/biểu hiện trúng), không để Codex nghiên cứu; thợ chỉ việc vặt (dựng trang, chạy lệnh). Kế hoạch đã nghĩ: script nghiên cứu riêng của Opus đọc dữ liệu gốc + nhãn → bảng độ trễ (thực tế vs ngẫu nhiên, ví dụ từ), xác suất chính xác cho quỹ tích đáp án (vd đủ 4 ô trong 5 câu: ngẫu nhiên 240/1024 = 23,4%), hạn ngạch loại từ (phương sai thực vs nhị thức), độ phủ "ôn cái cũ" từng kỳ, kiểm chứng ngược từng kỳ có liệt kê câu trúng; đối chiếu chéo với số của Codex; viết thành mục "Nghiên cứu & chứng minh" trên trang báo cáo (app.js trang báo cáo render chuỗi bằng innerHTML nên chèn bảng HTML được).
- Lỗi dữ liệu cũ phát hiện thêm (chưa sửa, người dùng chưa yêu cầu): nghe 2011-07 m4-8, 2013-12 m4-3, 2022-07 m4-5; đọc 2021-07 c48–51, 2024-12 c50–51 (ô trống 問題9 không thấy trong bài), 2018-07 c46, 2024-07 c37, 2013-07 c45.

## CẬP NHẬT 25/11/2026 ~12:30 — AUDIO 32/32 KỲ ĐẠT
- Đã sửa xong 7 kỳ còn lại (thợ Haiku, mốc tay + `sua_ranh_gioi.py`): 2012-07 (cắt lại, có audio 5-1), 2018-07 (cắt lại m4-11→m5-3; kỳ này 問題4 chỉ 11 câu là đúng), 2017-12 (m5-3 bắt đầu từ 「3番」 đầu tiên 2703.4 s), 2021-12 (m5-2 kéo tới hết bản thu, đủ 質問2), 2019-12 + 2010-12 (chỉ kiểm lại), 2019-07 + 2021-07 (báo nhầm → `kiem_cuoi.py` thêm luật: đuôi có lời kết thúc/lời ngoài đề = cảnh báo; m5 mở đầu 「2つの質問」 = hợp lệ; danh sách `DA_NGHE_TAY`).
- `sua_ranh_gioi.py` có thêm chế độ `end <file> <giay>` (đổi end file cuối).
- Lưu ý: `kiem_moc_cat.py <ky>` bỏ qua nếu đã có `build\kiem_moc\<ky>.json` → muốn kiểm lại phải đổi tên báo cáo cũ.
- Web build lại + `check_web.js` TẤT CẢ ĐẠT (12:21).
- `scripts\phan_loai_audio.py` (Codex luna viết, dò kiểu bản thu): chạy được nhưng quy tắc gán kiểu chưa đúng (2025-12 bị xếp B), chậm (~40 phút/kỳ) → để đó, không dùng.
- **XONG ~13:40**: script cụt đã sửa 2 câu (2018-07 m5-3 dựng lại từ PDF tr.13–14, 2023-12 m5-2 từ PDF tr.13; dịch + giải thích viết lại), 9 câu nghi còn lại whisper xác nhận ĐỦ (chỉ lỗi chính tả OCR nhỏ, chưa dọn: 2020-12 m2-5, 2013-07 m2-4, 2021-07 m2-6, 2011-12 m2-4/m2-6, 2010-12 m3-5). 2010-12: lời hướng dẫn 問題3/4/5 đã chuyển từ đuôi m2-6/m3-5/m4-12 sang file intro (kiem_moc 0 SAI, kiem_cuoi ĐẠT). Web build lại 32 kỳ 0 cảnh báo, check_web TẤT CẢ ĐẠT. "answer_differences" 2010-12 chỉ là nhật ký (web dùng đáp án chính thức qua overrides).
- **Dọn dẹp CHƯA làm** (lệnh xóa bị bộ phân loại auto mode chặn, chờ người dùng): `d:\N2\_cong_cu\whisper_I` 488 MB, `build\tmp_I\bak_audio` 86 MB, `tmp_I\bak`, `tmp_I\sua_tay`, các `tmp_I\*\stage`, `build\kiem_moc\wav`, `build\phan_loai\wav|nghe_tay|sua_script` (~716 MB). Xóa whisper_I thì `kiem_moc_cat.py`/`kiem_cuoi.py` không chạy được nữa.
- (Cũ) ĐANG LÀM: script tiếng Nhật bị cụt do OCR (đo chữ/giây trên data web, `build\phan_loai\nghe_tay\do_script_cut.py`): chắc chắn cụt 2018-07 m5-3 (giải thích cũ bịa); nghi cụt 2023-12 m5-2, 2011-12 m2-4/m2-6, 2011-07 m2-6, 2020-12 m2-5, 2010-07 m2-5, 2013-07 m2-4, 2021-07 m2-6, 2010-12 m3-5; 2010-12 m2-6/m3-5/m4-12 đuôi dính hướng dẫn 問題 sau. Quy trình: `build\phan_loai\HUONG_DAN_SUA_SCRIPT.md` (overrides.json → apply_overrides → sửa `build\gemini\n2-<ky>.vi.json` → build_web).

---
# (Bản ghi lúc DỪNG 25/11/2026 ~09:00)

## Dùng được ngay
- **32 đề (đọc)**: `d:\N2\JLPT N2 - 32 đề web\index.html` — xong, 2.347 câu.
- **Luyện nghe**: `d:\N2\Luyen nghe N2\index.html` — 32 kỳ đủ script + dịch + giải thích. Đã build lại lúc dừng (dữ liệu thời lượng khớp audio mới). Audio **chắc chắn đúng** ở 24 kỳ ĐẠT bên dưới.

## Sửa lệch audio (cắt lại theo mốc lời đọc "k番"/"問題n")
Nguyên nhân: script cắt cũ (`segment_audio.py`) đoán theo khoảng lặng; bản thu các kỳ cũ gần như không có phần hướng dẫn → lệch 1 câu cả chuỗi. Validator cũ không bắt được.
Cổng "đạt" = `scripts\kiem_cuoi.py <ky>` (đủ file; đầu mỗi file nghe đúng "k番"/"問題n" bằng whisper; câu nghe không rõ đối chiếu 12 s với script; khoảng hở giữa file là lặng; tỷ lệ chữ/giây) + `validate_nghe.py <ky>` 0 lỗi.

**ĐẠT (24 kỳ)**: 2010-07, 2010-12*, 2011-07, 2011-12, 2012-12, 2013-07, 2013-12, 2014-07, 2014-12, 2015-07, 2015-12, 2016-07, 2016-12, 2017-07, 2018-12, 2020-12, 2022-07, 2022-12, 2023-07, 2023-12, 2024-07, 2024-12, 2025-07, 2025-12, 2026-07.
(*2010-12: cắt lần 3 có mốc tay m5-3 = 2635 s; nên chạy lại `kiem_moc_cat.py 2010-12` + `kiem_cuoi.py 2010-12` để chắc kết quả ĐẠT là của lần cắt cuối.)

**CHƯA XONG (8 kỳ) — việc tiếp theo:**
1. **2012-07** (lỗi thật, ưu tiên): bản cắt cũ lệch 問題1–2 (+1 câu) và **dữ liệu thiếu câu 問題5-1** → Sonnet đã thêm item `n2-2012-07-m5-1` (学生はどの授業を取りますか, đáp án 3 教育, đã dịch + giải thích), `audit.json` m5=4, `segments.json` có dòng giữ chỗ m5-1. **Còn phải cắt lại**: tạo `build\tmp_I\2012-07\moc_tay.json` với mốc "1番 留学生…" ≈ đầu m5-intro cũ (1837.7 s + ~1 s) và "2番" (nghe whisper quanh 1919 s), rồi chạy `cat_theo_moc.py 2012-07` (lines.json đã để riêng). Hiện tại trên trang: 問題1–2 kỳ này audio lệch, câu 5-1 chưa có audio.
2. **2018-07**: đã cắt lại (0 SAI, mốc tay m5 1番 2095 s / 2番 2231.5 s) nhưng tỷ lệ chữ/giây báo **m5-3-1 = 27 (file m5-3 quá ngắn → cụt)** và m4-11 = 0.98 (quá dài). Cần nghe whisper vùng m4-11→hết bài, thêm mốc tay "問題5"/"3番", cắt lại (đặt `CAT_EP_CAT=1`, cất publication/result/plan/alignment sang .lanN).
3. **2019-12**: đã sửa tay intro 問題1 bắt đầu từ 0 s (giữ lời mở đầu + "問題1"); validate 0 lỗi. Còn chạy `kiem_moc_cat.py 2019-12` + `kiem_cuoi.py 2019-12`.
4. **2021-12**: đã sửa tay ranh giới m1-intro|m1-1 = 35.25 s (trước 「一番」); validate 0 lỗi. Còn chạy `kiem_moc_cat.py 2021-12` + `kiem_cuoi.py 2021-12`.
5. **2019-07**: chỉ báo 103 s có tiếng sau câu cuối — đã nghe whisper: 「聴解試験を終わります」 + lời chào kênh YouTube → **không phải lỗi**; cần cho `kiem_cuoi.py` chấp nhận (vd danh sách đã nghe tay).
6. **2021-07**: m5-2 mở đầu 「まず話を聞いてください。それから2つの質問を聞いて…」 = hướng dẫn của chính câu 2 câu hỏi → **báo nhầm**; cần thêm luật chấp nhận "2つの質問" vào `kiem_cuoi.py`.
7. **2017-12**: kiểm đầu-file 0 SAI nhưng `kiem_cuoi` báo LỖI — chưa xem (thợ K báo whisper lỗi exit 11 lúc chạy; nên chạy lại `kiem_moc_cat.py 2017-12` rồi `kiem_cuoi.py 2017-12`).
8. Cảnh báo nhỏ (không sai câu): ở vài kỳ cắt lại, cuối file câu trước có lẫn lời hướng dẫn mondai sau (tỷ lệ chữ/giây < 1,6, vd 2010-12 m2-6, m4-12) vì bản thu không có "問題n" rõ → intro thành 1 s lặng giữ chỗ.

## Công cụ / đường dẫn (để làm tiếp)
- `scripts\cat_theo_moc.py <ky>` (Codex viết, Opus sửa): biến môi trường `CAT_BO_KIEM_CU=1` (bỏ kiểm bản cũ), `CAT_EP_CAT=1` (ép cắt lại); mốc tay `build\tmp_I\<ky>\moc_tay.json` `[{"time","number","kind":"number|section","text"}]`; khóa `DANG_CHAY.lock`; nhật ký `publication.json` (muốn cắt lại: đổi tên publication/result/plan/alignment/verification_started → `.lanN`). Chạy bằng Python Codex: `C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -I -X utf8`.
- `scripts\kiem_moc_cat.py <ky>` (kiểm 6 s đầu mỗi file), `scripts\kiem_cuoi.py <ky>` (cổng đạt), `scripts\sua_ranh_gioi.py <ky> bien|start …` (sửa tay 1 ranh giới), `scripts\validate_nghe.py <ky>` (đã nới: intro ≥ 0,5 s; intro lặng nhân tạo start=end).
- `lines.json` chép bằng whisper chế độ VAD bị **lệch giờ** → đã đổi tên `lines.vad_lech.json` ở 2010-12, 2011-07, 2012-07, 2013-07.
- Sao lưu audio gốc trước khi cắt lại: `_xu_ly_nghe\build\tmp_I\bak_audio\<ky>\` (+ `bak\`, `<ky>\segments.before_moc.json`).
- Sau mọi sửa: `py -I -X utf8 _xu_ly_nghe\scripts\build_web.py` + `node check_web.js`.

## Dọn dẹp còn nợ (theo yêu cầu "xây xong test xong thì xóa")
- `d:\N2\_cong_cu\whisper_I\` (488 MB) — giữ tới khi xong 8 kỳ trên, rồi xóa.
- `_xu_ly_nghe\build\tmp_I\bak_audio\` + `stage\`, `build\kiem_moc\wav\`, `build\kiem_cuoi\wav\` — xóa khi xong.
- (Đã xóa: bộ whisper gốc 1 GB, 12 file full.wav 938 MB.)

## Hạn mức
- Codex: cửa sổ 5 giờ hết (0%), đặt lại 25/11 09:45; tuần còn ~53% (đặt lại 30/11 18:13).
- agy: vẫn TẠM NGỪNG (403 ToS) — chưa gọi lại.

## Bài học (đã gặp)
- Không tin validator "tương quan" — phải nghe thử đầu file (whisper) mới bắt được lệch.
- Whisper chép cả kỳ ở chế độ VAD có thể lệch giờ; "k番の…" trong phương án (vd 「1番の電子辞書」) dễ bị nhận nhầm là lời đọc số câu.
- Nhiều tiến trình whisper × 4 luồng trên 8 luồng CPU → chậm 3×; dùng `-t 2` khi chạy song song.
