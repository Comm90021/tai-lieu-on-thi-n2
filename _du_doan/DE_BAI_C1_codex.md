# Đề bài C1 — Nghiên cứu quy luật ra đề JLPT N2 (32 kỳ) + ghép đề dự đoán 12/2026

Bạn là thợ code. Người dùng thi N2 ngày 06/12/2026. Họ tin đề thi có "quỹ tích và quy luật" và muốn nghiên cứu KỸ, rồi dựa vào quy luật đã kiểm chứng để dựng 3 đề dự đoán + 1 đề chốt cho phần đọc và phần nghe (ghép từ câu thật các kỳ trước). Họ dặn thêm: **"cấm overfitting"**.

## 0. Đọc trước (bắt buộc)
- `d:\N2\_du_doan\HOP_DONG_DU_DOAN.md` — nguồn dữ liệu, định dạng file nhãn (mục 3), định dạng đề dự đoán (mục 4), đầu ra (mục 5). Tuân thủ đúng.
- `d:\N2\_thong_ke\thong_ke.py` — tham khảo cách nạp dữ liệu (không sửa file này).

## 1. Ràng buộc
- Chỉ ghi vào `d:\N2\_du_doan\scripts\`, `d:\N2\_du_doan\ket_qua\`, `d:\N2\_du_doan\tmp\codex\`. KHÔNG chạy cờ `--xuat` (Opus chạy). KHÔNG sửa dữ liệu đề, web, file nhãn.
- Lệnh chạy: `py -I -X utf8 d:\N2\_du_doan\scripts\chay.py [--nhanh] [--xuat]`. Nếu `py` không chạy trong sandbox thì dùng `C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -I -X utf8`. **Chỉ dùng thư viện chuẩn Python** (không numpy/scipy) để chạy được ở cả hai bản Python.
- Được chia nhiều module trong `scripts\` (vd `nap.py`, `khoa.py`, `kiem_dinh.py`, `quy_tich.py`, `phan_bo.py`, `kiem_chung.py`, `ghep_de.py`, `chay.py`). Comment tiếng Việt ngắn.
- `random.seed(20261206)` cố định → chạy lại ra đúng kết quả cũ. Chạy đầy đủ < 10 phút; `--nhanh` (ít hoán vị, vd 200) < 2 phút để thử.
- **File nhãn `d:\N2\_du_doan\nhan\*.json` có thể CHƯA có hoặc chưa đủ** khi bạn làm (5 thợ Haiku đang gắn song song). Code phải chạy được khi thiếu: dùng khóa dự phòng (mục 3), phần phân tích cần nhãn thì ghi `"chua_co_nhan": true`, ghi độ phủ nhãn (số mục có nhãn / tổng) vào `meta`. Tự tạo fixture nhỏ trong `tmp\codex\` để test phần đọc nhãn (có thể trỏ thư mục nhãn bằng biến môi trường `DUDOAN_NHAN`). Nhãn có giá trị ngoài enum → coi như `khac` và đếm số lỗi vào `meta`.

## 2. CHỐNG OVERFITTING — luật bắt buộc
1. **Chỉ kiểm các giả thuyết đăng ký trước ở mục 4.** Thấy gì khác thú vị → ghi vào `kham_pha` với nhãn "chưa kiểm chứng", không dùng để dựng đề.
2. Mỗi giả thuyết: thống kê cố định + mô hình ngẫu nhiên bằng **hoán vị** (mặc định 2000 lần; `--nhanh` 200) → p-value. Hiệu chỉnh **Benjamini–Hochberg (FDR 10%) trên TOÀN BỘ các giả thuyết có p** → q-value.
3. Một "quy luật" chỉ được công nhận khi: q < 0,10 **VÀ** cùng chiều ở cả hai nửa dữ liệu (nửa đầu t = 0–15, nửa sau t = 16–31; tính lại thống kê trên từng nửa) **VÀ** cỡ hiệu ứng đáng kể (ghi rõ ngưỡng đã dùng). Kết luận ghi `"co_quy_luat"` / `"khong_du_bang_chung"` / `"nguoc_lai"`.
4. **Kiểm chứng ngược (backtest)**: chỉ dùng dữ liệu các kỳ < t để dự đoán kỳ t. Kỳ **thẩm định** t = 22–26 (12/2021 → 12/2023) dùng để chọn chiến lược/tham số; kỳ **giữ lại** t = 27–31 (7/2024 → 7/2026) chỉ để chấm, KHÔNG được dùng để chọn hay chỉnh gì. Chiến lược cuối cùng = chiến lược thắng ở kỳ thẩm định; nếu nó hơn S1 (tần suất) < 2 điểm % ở kỳ thẩm định thì dùng S1 (đơn giản nhất). Báo cáo trung thực kết quả trên kỳ giữ lại, kể cả khi tệ.
5. Lưới tham số nhỏ, cố định trước (mục 5). Mô hình kết hợp: ≤ 8 đặc trưng, L2 cố định, không tinh chỉnh theo kỳ giữ lại.
6. Ghép đề dùng phân bố dài hạn (trung bình/mode nhiều kỳ), không bắt chước chi tiết một kỳ riêng lẻ.
7. Kèm khoảng tin cậy 95% cho tỉ lệ trúng (Wilson trên tổng số khóa, hoặc bootstrap theo kỳ).
8. Kiểm tra "máy đo không tự bịa quy luật": chạy toàn bộ bộ kiểm định giả thuyết Q2–Q5 trên 20 bộ dữ liệu giả (xáo thứ tự kỳ ngẫu nhiên) → báo tỉ lệ được công nhận "co_quy_luat" (phải ≈ 0; nếu cao → bộ kiểm định sai, sửa).

## 3. Khóa (dùng để đo "cùng một thứ được hỏi lại")
Chuẩn hóa chuỗi `chuan(x)`: bỏ thẻ HTML, NFKC, bỏ mọi khoảng trắng, bỏ "〜", "～", "・".
- **V (từ vựng, mondai 1–6)**: `chuan(nhan.tu_vung[qid].lemma)`; dự phòng khi thiếu nhãn: m1/m5 = phần `<u>…</u>` trong `s`; m2/m3/m4 = text phương án đúng; m6 = `s`.
- **G (ngữ pháp, mondai 7–9)**: `chuan(nhan.ngu_phap[qid].diem_np)`; dự phòng: m7/m9 = text phương án đúng; m8 = bỏ qua (không có khóa).
- **L4 (nghe 問題4)**: `chuan(nhan.nghe_m4[iid].bieu_hien)`; rỗng → không có khóa.
- Khóa rỗng → không tính vào phân tích lặp. Cùng khóa xuất hiện 2 lần trong 1 kỳ → tính 1 lần cho kỳ đó.
- Dãy kỳ: t = 0…31 theo (y, m). Mỗi lần xuất hiện của khóa: (t, mondai, id câu).

## 4. Giả thuyết và phân tích (đăng ký trước)
### 4.1 Format (mô tả, không kiểm định)
- Bảng số câu theo mondai × kỳ (đọc 1–14, nghe 1–5). Chia "thời kỳ format": các kỳ liên tiếp có cùng véc-tơ số câu; liệt kê điểm đổi (kỳ nào, mondai nào, từ bao nhiêu → bao nhiêu). Sai lệch chỉ ở 1 kỳ rồi trở lại như cũ → đánh dấu "nghi bản phục dựng thiếu câu".
- Nghe: số câu từng mondai, cấu trúc 問題5 (3-1/3-2 hay 2-1/2-2).
### 4.2 Xu hướng (giả thuyết T*, có kiểm định)
Mỗi chỉ số tính theo từng kỳ; thống kê = Spearman ρ với t; p bằng hoán vị thứ tự kỳ. Kèm trung bình giai đoạn đầu (t ≤ 15) và cuối (t ≥ 20).
- Đọc: độ dài TB (ký tự, đã bỏ khoảng trắng) của câu đề m7, m8; độ dài TB phương án mỗi mondai 1–14; độ dài TB bài đọc mỗi mondai 9–14; số chữ Hán / tổng ký tự của bài đọc.
- Nghe: mỗi mondai: `dur` TB; số ký tự script TB (`script[].ja`); tốc độ = ký tự script / (`dur` − `answer_gap`); số lượt thoại (dòng không phải ナ); tỉ lệ câu phương án là hình (`img` khác null) ở 問題1–2.
### 4.3 Lặp nguyên văn (mô tả)
- Câu đọc m1–m8: chữ ký = `chuan(s)` + tập `chuan(phương án)`. Nhóm trùng chính xác giữa các kỳ; gần trùng: cùng mondai, Jaccard 3-gram ký tự của `s` ≥ 0,6 rồi `difflib` ratio ≥ 0,9.
- Bài đọc: Jaccard 5-gram ký tự ≥ 0,5 giữa mọi cặp bài khác kỳ.
- Nghe: script (nối `ja` các dòng không phải ナ; 問題4 = câu mở đầu + phương án) Jaccard 5-gram ≥ 0,5; 問題4: `chuan(question_ja)` trùng chính xác.
- Xuất danh sách nhóm (kỳ, mondai, số câu, đoạn text ngắn 60 ký tự, độ giống), đếm theo mondai, độ trễ (số kỳ) giữa các lần.
### 4.4 Quỹ tích lặp khóa — loại khóa K ∈ {V, G, L4} (thêm V theo từng mondai và G7 chỉ để mô tả)
- **Q1 Kho câu (mô tả + kiểm chứng)**: phổ tần số f_j (số khóa xuất hiện đúng j kỳ); S_obs; ước lượng kích thước kho Chao1 = S_obs + f1²/(2·f2); độ phủ Good–Turing C = 1 − f1/N (= tỉ lệ khóa của kỳ tới đã từng ra). Tỉ lệ lặp r_t (khóa của kỳ t đã ra ở kỳ < t) theo từng kỳ; với t = 22–31 so r_t thật với C dự báo từ dữ liệu < t.
- **Q2 Tránh lặp gần** (thống kê: tỉ lệ lần lặp có độ trễ ≤ 2 kỳ, giữa 2 lần xuất hiện liên tiếp của cùng khóa; null: hoán vị thứ tự 32 kỳ (giữ nguyên tập khóa mỗi kỳ); một phía "thấp hơn").
- **Q3 Hồ sơ độ trễ** (S_ij = số khóa chung giữa kỳ i và j; với mỗi độ trễ L = 1…20: trung bình S theo L; null: hoán vị thứ tự kỳ; p hai phía từng L, đưa vào BH chung). Độ trễ "đỉnh" chỉ công nhận khi đạt luật mục 2 (kể cả lặp lại ở cả hai nửa, với nửa dữ liệu chỉ xét L ≤ 10). Xuất ma trận S 32×32 (cho bản đồ nhiệt) và 15 cặp kỳ giống nhau nhất.
- **Q4 Cùng mùa** (phần dư R_ij = S_ij − trung bình S theo độ trễ của cặp; thống kê = TB R cặp cùng tháng − TB R cặp khác tháng; null: hoán vị nhãn tháng giữa các kỳ).
- **Q5 Chu kỳ đều** (khóa xuất hiện ≥ 3 kỳ: hệ số biến thiên CV của các khoảng cách; thống kê = CV trung bình; null: hoán vị thứ tự kỳ; một phía "thấp hơn").
- **Q6 Nhảy dạng (V, mô tả)**: ma trận chuyển mondai lần trước → mondai lần sau; tỉ lệ lặp mà lần trước ở mondai khác.
- **Q7 Phương án nhiễu thành đáp án** (V: phương án sai m4; G: phương án sai m7, chuẩn hóa bằng `chuan`): với t ≥ 10, tỉ lệ "từng là phương án sai (chưa từng là khóa)" → thành khóa ở kỳ t, so với tỉ lệ "từng là khóa" → lại là khóa ở kỳ t (tính trên mỗi ứng viên). Mô tả + đánh giá qua backtest S6.
- **Q8 Tiếng vọng từ đề cũ (V)**: khóa V (độ dài ≥ 2) của kỳ t có xuất hiện trong văn bản các kỳ < t không (câu đề, phương án, bài đọc, script nghe). Gốc tìm kiếm: lemma kết thúc bằng kana và dài ≥ 3 → bỏ ký tự cuối (構う→構 thì quá ngắn: gốc 1 chữ Hán → "không đo"). So với nhóm đối chứng = phương án sai m4 của cùng kỳ. Thống kê = chênh lệch tỉ lệ; null: hoán vị nhãn đáp án/nhiễu trong từng câu m4 (chỉ dùng câu m4 cho phép so sánh công bằng, và báo thêm tỉ lệ cho mọi khóa V).
- **Q9 Tiếng vọng cùng đề (V)**: như Q8 nhưng tìm trong văn bản các phần KHÁC của cùng kỳ (bài đọc 9–14 + script nghe), loại câu đang xét.
### 4.5 Phân bố nhóm từ / ngữ pháp / chủ đề (cần nhãn)
- Mô tả: phân bố `tu_loai`, `nguon_goc`, `nhom`, `kieu_doc` theo mondai 1–6; `loai`, `nhom`, `cap` của G theo mondai 7–9; `the_loai`, `chu_de` theo mondai 9–14 và `dang_hoi` theo mondai 10–14; nghe: `boi_canh`, `quan_he`, `chu_de`, `loai_cau_hoi`, `so_nguoi` theo mondai 1, 2, 3, 5; 問題4: `chuc_nang`, `loai_bh`, `kinh_ngu`, `bay`. Top khóa (V, G, L4) kèm số lần, các kỳ, lần gần nhất.
- **P1 Hạn ngạch cố định** (mỗi (mondai, tu_loai) của V và mỗi (mondai nghe, boi_canh)): thống kê = phương sai số câu loại đó giữa các kỳ; null = mô phỏng đa thức với tỉ lệ chung; một phía "thấp hơn" (= đề giữ tỉ lệ cố định). Ghi "bộ thành phần" phổ biến nhất mỗi mondai và tỉ lệ kỳ khớp.
- **P2 Hiệu ứng vị trí** (vị trí câu trong mondai × nhóm: tu_loai ở m1, m2, m4, m5, m6; loai ở m7; boi_canh ở nghe m1, m2; chuc_nang ở m4 nghe): thống kê χ²; null: hoán vị vị trí trong từng (kỳ, mondai).
- **P3 Đổi theo thời kỳ** (mỗi bảng phân bố ở trên): thống kê χ² giai đoạn t ≤ 15 vs t ≥ 20; null: hoán vị nhãn giai đoạn theo kỳ.
- Mô tả thêm: 漢字読み — kiểu bẫy của phương án sai so với đáp án (đục/trong ゛゜, trường âm, âm ngắt っ, âm ghép ゃゅょ, kết hợp, khác âm hẳn — so bằng cách rút gọn kana); 表記 — tỉ lệ phương án sai có chung ≥ 1 chữ Hán với đáp án; 語形成 — danh sách phụ tố và số lần, tiền tố/hậu tố.
### 4.6 Quỹ tích đáp án (mỗi mondai đọc 1–14, nghe 1–5, mỗi phần moji/bunpou/dokkai/nghe)
- **A1 Cân bằng**: D = Σ_p (đếm_p − n/k)² mỗi (kỳ, mondai) → TB D; null mô phỏng đáp án ngẫu nhiên đều; một phía "thấp hơn".
- **A2 Đủ mọi ô**: tỉ lệ (kỳ, mondai) có n ≥ k mà mọi vị trí đều có đáp án; null mô phỏng; một phía "cao hơn".
- **A3 Tránh trùng câu liền trước**: tỉ lệ đáp án = đáp án câu liền trước (cùng mondai) so với null (hoán vị đáp án trong từng (kỳ, mondai)).
- **A4 Chuỗi dài nhất** TB so với null.

## 5. Kiểm chứng ngược (backtest) — loại khóa V, G, L4
Với t ∈ 22…31: tập ứng viên C_t = mọi khóa đã ra (là khóa) ở kỳ < t; S6/S7 thêm các phương án sai đã gặp. n_t = số khóa của kỳ t.
Chiến lược (điểm chỉ dùng kỳ < t):
- S0 ngẫu nhiên (kỳ vọng giải tích).
- S1 `tan_suat`: số kỳ đã ra; hòa → lần gần nhất muộn hơn.
- S2 `gan_day`: Σ 0,5^((t − t_i)/h), h ∈ {4, 8, 16}.
- S3 `tranh_gan`: như S1 nhưng khóa ra trong r kỳ gần nhất bị đẩy xuống cuối, r ∈ {1, 2, 3}.
- S4 `do_tre` (quỹ tích độ trễ): w(L) = TB S theo độ trễ L chỉ tính trên các cặp kỳ < t, chia trung bình chung, làm trơn cửa sổ 3; điểm = Σ_i w(t − t_i).
- S5 `cung_mua`: Σ_i (2 nếu tháng kỳ i = tháng kỳ t, ngược lại 1).
- S6 `nhieu_len_dap_an` (V, G): số lần là phương án sai + 2 × số lần là khóa.
- S7 `vong_van_ban` (V): số kỳ < t có văn bản chứa gốc từ + 2 × số lần là khóa.
- S8 `ket_hop`: hồi quy logistic (tự viết, gradient descent, L2 λ = 1 cố định) với ≤ 8 đặc trưng: log(1+số lần là khóa), điểm S2 h=8, cờ ra trong 2 kỳ gần nhất, điểm S4, số lần cùng mùa, số lần là phương án sai, số kỳ có tiếng vọng, đã từng là khóa (0/1). Huấn luyện cuộn: mẫu từ các kỳ s ∈ [8, t−1] (nhãn = khóa có ra ở kỳ s, đặc trưng tính từ kỳ < s).
Chỉ số mỗi (loại khóa, chiến lược, t): Hit@K = |top-K ∩ khóa kỳ t| / n_t với K ∈ {n_t, 2n_t, 4n_t}; trần = |khóa kỳ t ∩ C_t| / n_t; ngẫu nhiên = trần × K / |C_t|; lift = Hit/ngẫu nhiên. Tổng hợp: TB kỳ thẩm định, TB kỳ giữ lại (+ CI 95%), từng kỳ.
Chọn chiến lược theo luật mục 2.4 (theo Hit@4n TB kỳ thẩm định) cho từng loại khóa V, G, L4.
**Mô phỏng đề**: với mỗi t ∈ 27…31, chạy CHÍNH hàm ghép đề (mục 6) chỉ với dữ liệu < t và chiến lược đã chọn → đo tỉ lệ khóa V và G của kỳ t có mặt (làm khóa) trong Đề chốt và trong cả 4 đề; so với (a) ghép bằng S1, (b) ghép ngẫu nhiên đúng format (TB 200 lần). Đây là "tỉ lệ chính xác" của đề dự đoán — báo từng kỳ + TB + CI.
Dự đoán cuối: t = 32 dùng toàn bộ 32 kỳ với chiến lược đã chọn.

## 6. Ghép đề dự đoán (t = 32) — 4 đề đọc + 4 đề nghe
Format = kỳ 2026-07: đọc 1:5 2:5 3:3 4:7 5:5 6:5 7:12 8:5 9:4 10:5 11:8 12:2 13:3 14:2 (71 câu); nghe m1:5 m2:6 m3:5 m4:11 m5: 1 bài 1 câu + 1 bài 2 câu ("1", "2-1", "2-2").
**Đọc mondai 1–8** (từng câu):
- Ứng viên mondai m = câu thật quá khứ của mondai m có khóa; điểm = điểm khóa theo chiến lược đã chọn của loại khóa đó (V cho 1–6, G cho 7–8). Một khóa có nhiều câu trong mondai m → lấy câu mới nhất.
- Mỗi khóa dùng tối đa 1 lần trong cả 4 đề (mọi mondai).
- Hạn ngạch `tu_loai` cho m1, m2, m4, m5, m6: "bộ thành phần" mode của 12 kỳ gần nhất nếu ≥ 40% số kỳ đó khớp, ngược lại làm tròn trung bình. Không đủ ứng viên đúng loại → lấy điểm cao nhất còn lại.
- Phân phối: Đề chốt lấy trước, nhận các câu điểm cao nhất thỏa hạn ngạch; rồi Đề 1, 2, 3 chọn kiểu rắn (1,2,3,3,2,1,…). Mỗi đề, mỗi mondai: ≤ 2 câu cùng kỳ gốc (mềm).
**Đọc mondai 9–14** (theo bộ: 1 bài + các câu của nó, giữ nguyên):
- Ứng viên = bộ có cùng cấu trúc với 2026-07 (m9: bài 4 câu; m10: bài 1 câu; m11: bài 2 câu; m12: bộ A/B 2 câu; m13: bài 3 câu; m14: bộ 2 câu).
- Điểm "điển hình" = cosine giữa véc-tơ bộ (tỉ lệ `dang_hoi` các câu + one-hot `the_loai` + one-hot `chu_de`) và véc-tơ TB của mondai đó trong 12 kỳ gần nhất; m9 cộng thêm TB điểm khóa G các câu. Hòa → kỳ mới hơn.
- m10 (5 bài/đề) và m11 (4 bài/đề): hạn ngạch `the_loai` theo mode/TB 12 kỳ gần nhất; không trùng kỳ gốc trong cùng mondai của 1 đề.
- Phân phối như trên (Đề chốt trước, rồi kiểu rắn); mọi bộ khác nhau giữa 4 đề.
**Nghe**:
- m1, m2, m3: điểm điển hình = TB tần suất (trong 12 kỳ gần nhất, cùng mondai) của `boi_canh`, `quan_he`, `chu_de`, `loai_cau_hoi` của item; hạn ngạch `boi_canh` theo mode/TB 12 kỳ gần nhất; không trùng kỳ gốc trong cùng mondai của 1 đề.
- m4: điểm = điểm khóa L4 (chiến lược đã chọn; không có biểu hiện → 0) + 0,5 × tần suất `chuc_nang` (12 kỳ gần nhất); `bieu_hien` không lặp giữa 4 đề; ≤ 3 item cùng `chuc_nang` mỗi đề; không trùng kỳ gốc trong 1 đề.
- m5: 1 bài 1 câu (item không có "-" trong `no`) + 1 bài 2 câu (cặp "x-1","x-2" cùng audio); điểm điển hình theo `chu_de`; giữ nguyên cặp.
- Ứng viên nghe: mọi kỳ; hòa điểm → kỳ mới hơn.
**Ghi vào mỗi câu/item**: `src`, `ly_do` (vd "〜ものの · ra 5 lần (7/2011, 12/2014, 7/2017, 12/2019, 7/2023) · điểm 0,42", "Bài điển hình 問題11 · tiểu luận · giáo dục (0,93)"). Mỗi đề có `ghi_chu` (chiến lược + tỉ lệ trúng khi kiểm chứng ngược).
Đầu ra đúng mục 4 của hợp đồng: `ket_qua\de_doc\du-doan-{chot,1,2,3}.js` + `ket_qua\de_doc\du_doan.js`; `ket_qua\de_nghe\du-doan-{chot,1,2,3}.json`; thêm `ket_qua\de_tom_tat.json` (mỗi đề: danh sách câu với khóa, điểm, nguồn, lý do). Cờ `--xuat` chép: `de_doc\*.js` → `d:\N2\JLPT N2 - 32 đề web\data\`, `de_nghe\*.json` → `d:\N2\_xu_ly_nghe\build\items\`.

## 7. Đầu ra phân tích — `d:\N2\_du_doan\ket_qua\`
- `phan_tich.json` khóa cấp 1: `meta` (thời gian, số đề, số câu đọc/nghe, độ phủ nhãn, số lỗi enum), `de` (danh sách kỳ theo t), `format`, `xu_huong`, `lap_nguyen_van`, `quy_tich` (theo V/G/L4), `phan_bo`, `dap_an`, `kiem_chung`, `du_doan` (tóm tắt 8 đề), `gia_thuyet` (MỌI giả thuyết: mã, mô tả tiếng Việt, thống kê, giá trị quan sát, TB null, p, q, nửa đầu, nửa sau, cỡ hiệu ứng, kết luận), `kham_pha`.
- `SCHEMA.md`: giải thích từng khóa (để thợ khác dựng trang báo cáo mà không cần đọc code).
- `danh_sach_on.json`: `V` top 150, `G` top 100, `L4` top 50 theo chiến lược đã chọn cho t = 32 (mỗi mục: khóa, cách đọc, nghĩa (từ nhãn, dự phòng trường `m` của phương án / `gn`), loại, số lần, các kỳ + mondai, lần gần nhất, điểm, có câu gốc để luyện không); `nhieu_chua_ra` top 50 (phương án sai hay gặp nhưng chưa từng là khóa, kèm nghĩa từ trường `m`).
- `tom_tat.txt`: tóm tắt số liệu chính + bảng kết luận giả thuyết (mã, kết luận, q, hiệu ứng) + kết quả backtest + tỉ lệ chính xác mô phỏng đề.

## 8. Tự kiểm (in kết quả)
- Đọc 2.347 câu; nghe: tổng item = tổng các mondai; độ phủ từng file nhãn.
- Không rò rỉ tương lai: test giả — thêm khóa giả chỉ xuất hiện ở kỳ t, xác nhận mọi chiến lược ở kỳ t không thấy nó.
- Kiểm tra "máy đo không tự bịa" (mục 2.8).
- Đề dự đoán: đúng số câu từng mondai; khóa không trùng giữa 4 đề; mọi câu có `src`; mọi `p` có trong `passages`; bài 問題9 không còn số ô cũ, có đủ số mới; nghe: file audio tồn tại (`d:\N2\Luyen nghe N2\` + `audio`), `answer` thuộc `options`, id không trùng; JSON/JS parse lại được.

## 9. Báo cáo cuối (ngắn, tiếng Việt)
Lệnh chạy; thời gian chạy; độ phủ nhãn lúc chạy; bảng kết luận giả thuyết (chỉ những cái `co_quy_luat` + vài cái nổi bật bị bác); chiến lược được chọn cho V/G/L4 và Hit@4n ở kỳ thẩm định/giữ lại; tỉ lệ chính xác mô phỏng đề; điểm nào chưa chắc.
