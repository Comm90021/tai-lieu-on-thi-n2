# Hợp đồng — Nghiên cứu quy luật ra đề N2 + Đề dự đoán 12/2026 (Opus khóa 25/11/2026)

Áp dụng cho mọi thợ (Codex, Haiku). Không tự đổi tên trường/giá trị enum/thư mục. Cần đổi thì ghi đề xuất vào báo cáo cuối.
Python: `py -I -X utf8 <file.py>` (Python 3.14, có numpy). Script viết ra file, không viết Python nhiều dòng inline trong PowerShell.

## 0. Mục tiêu
1. Nghiên cứu kỹ quy luật ra đề 32 kỳ (7/2010 → 7/2026): format qua các năm, câu lặp nguyên văn, "quỹ tích" lặp lại (chu kỳ, độ trễ, mùa thi, cặp đề giống nhau), phân bố nhóm từ / ngữ pháp / chủ đề, quỹ tích đáp án, phần nghe.
2. Mọi "quy luật" phải được kiểm bằng dữ liệu: so với mô hình ngẫu nhiên (hoán vị) và bằng **dự đoán ngược** (backtest) 10 kỳ gần nhất. Quy luật không qua kiểm thì ghi rõ là không có.
3. Dựng **3 đề dự đoán + 1 đề chốt** cho phần đọc (vào web 32 đề) và cho phần nghe (vào web luyện nghe), ghép từ **câu thật** của các kỳ trước theo quy luật tìm được.

## 1. Vùng ghi (ai ghi gì)
| Vùng | Thợ |
|---|---|
| `d:\N2\_du_doan\HOP_DONG_DU_DOAN.md`, `d:\N2\_du_doan\nhan_xet.json` | Opus |
| `d:\N2\_du_doan\nhan\tu_vung.json`, `d:\N2\_du_doan\tmp\tu_vung\` | Haiku H1 |
| `d:\N2\_du_doan\nhan\ngu_phap.json`, `d:\N2\_du_doan\tmp\ngu_phap\` | Haiku H2 |
| `d:\N2\_du_doan\nhan\nghe_m4.json`, `d:\N2\_du_doan\tmp\nghe_m4\` | Haiku H3 |
| `d:\N2\_du_doan\nhan\nghe_chu_de.json`, `d:\N2\_du_doan\tmp\nghe_chu_de\` | Haiku H4 |
| `d:\N2\_du_doan\nhan\bai_doc.json`, `d:\N2\_du_doan\tmp\bai_doc\` | Haiku H5 |
| `d:\N2\_du_doan\scripts\`, `d:\N2\_du_doan\ket_qua\`, `d:\N2\_du_doan\tmp\codex\` | Codex C1 |
| `d:\N2\Luyen nghe N2\assets\app.js`, `app.css`; `d:\N2\_xu_ly_nghe\scripts\build_web.py`; `d:\N2\JLPT N2 - 32 đề web\index.html`, `assets\app.js`, `assets\app.css` | Haiku H6 |
| `d:\N2\Du doan N2\` (trang báo cáo) | Haiku H7 (giao sau) |

**Không ai sửa dữ liệu đề gốc**: `JLPT N2 - 32 đề web\data\n2-*.js`, `Luyen nghe N2\data\n2-*.js`, `_xu_ly_nghe\build\items\n2-*.json`, `_xu_ly_v2\build\final\`.

## 2. Nguồn dữ liệu (chỉ ĐỌC)
Cách đọc file `.js`: dòng `window.N2DATA["<id>"] = {...};` → lấy từ dấu `{` đầu tiên sau `= ` tới hết, bỏ `;` cuối → `json.loads`.

### 2.1 Đọc (文字語彙・文法・読解): `d:\N2\JLPT N2 - 32 đề web\data\n2-YYYY-MM.js` (32 file, bỏ `index.js`)
`{id, y, m, label, sections:[{key: moji|bunpou|dokkai, mondai:[{n, ja, kind, instr, qs:[q]}]}], passages:{pid:{p:[đoạn ja], vi:[đoạn vi], v?}}}`
`q = {id: "<exam_id>-<no>", no, s, vi?, o:[{t, m, r}], a (1-based), p? (pid), tt? (★), gn?, ex?, cd?, can?, nv?, note?}`
- `s` có thể chứa `<u>…</u>` (phần gạch chân). Text có khoảng trắng thừa giữa chữ Nhật (lỗi OCR) → bỏ mọi khoảng trắng khi so khớp.
- Mondai: 1 漢字読み, 2 表記, 3 語形成, 4 文脈規定, 5 言い換え類義, 6 用法 (`s` = từ cần xét, `o` = 4 câu dùng từ), 7 文の文法1, 8 文の文法2 ★ (`o` = 4 mảnh, `a` = mảnh ở ô ★, `tt` = thứ tự đúng), 9 文章の文法 (mọi câu cùng 1 passage; ô trống trong passage ghi "（48）" theo số câu), 10 内容理解(短文), 11 内容理解(中文), 12 統合理解 (A/B), 13 主張理解(長文), 14 情報検索.
- Ghi chú dữ liệu: 2023-07 có một mondai 14 rỗng (bỏ qua mondai không có câu); 2018-12 mondai 4 chỉ 5 câu; 2019-12 mondai 11 chỉ 8 câu (nghi bản phục dựng thiếu).
- Tổng 2.347 câu.

### 2.2 Nghe (聴解): `d:\N2\Luyen nghe N2\data\n2-YYYY-MM.js` (32 file)
`{id, ky, label, status, mondai:[{n, kind, kind_vi, intro_audio, instr_ja, items:[it]}]}`
`it = {id: "<exam_id>-m<n>-<no>", no (chuỗi), audio, dur, answer_gap, question_ja, options:[{so, text, vi, img}], answer, script:[{sp, ja, vi}], explain_vi, traps_vi, vocab:[{w, r, vi}]}`
- Dạng: 1 課題理解, 2 ポイント理解, 3 概要理解, 4 即時応答 (3 phương án, `question_ja` = câu nói mở đầu), 5 統合理解.
- 問題5: `no` "3-1","3-2" (≤ 12/2019) hoặc "2-1","2-2" (≥ 12/2020) là 1 bài 2 câu hỏi dùng chung `audio`.

### 2.3 Thứ tự kỳ
32 kỳ theo thời gian (không có 7/2020): chỉ số t = 0 (2010-07) … 31 (2026-07). Kỳ cần dự đoán: t = 32 (2026-12). Mùa: tháng 7 = "T7", tháng 12 = "T12".

## 3. File nhãn (Haiku viết, Codex đọc) — `d:\N2\_du_doan\nhan\`
Mọi file là JSON UTF-8, khóa = id câu/item gốc. Giá trị enum chỉ được lấy trong danh sách dưới. Câu không xác định được thì vẫn phải có mục, dùng `"khac"` / `""`.

### 3.1 `tu_vung.json` (H1) — mondai 1–6
```json
{"n2-2026-07-1": {"m": 1, "lemma": "濃い", "doc": "こい", "tu_loai": "tinh_tu_i", "nguon_goc": "wago",
                  "nhom": "trang_thai_tinh_chat", "kieu_doc": "kun", "nghia": "đậm, nồng", "phu": ""}}
```
- `lemma`: dạng từ điển của từ được hỏi. m1: từ gạch chân (構わない → 構う). m2: phương án đúng (chữ Hán). m3: phụ tố đúng (vd 各). m4: phương án đúng. m5: từ gạch chân. m6: `s`.
- `doc`: cách đọc hiragana của `lemma`. `kieu_doc` chỉ cho m1, m2: `on|kun|hon_hop|dac_biet`; mondai khác `""`.
- `phu`: m3 = từ ghép tạo thành (vd 各グループ); m5 = phương án đúng (cách nói tương đương); khác `""`.
- `tu_loai`: `danh_tu, danh_tu_suru, dong_tu, tinh_tu_i, tinh_tu_na, pho_tu, tu_tuong_thanh, cum_tu, tien_to, hau_to, khac`
- `nguon_goc`: `kango, wago, gairaigo, hon_hop`
- `nhom`: `cong_viec_kinh_doanh, hoc_tap_giao_duc, doi_song_sinh_hoat, suc_khoe_co_the, cam_xuc_tinh_cach, giao_tiep_ngon_ngu, xa_hoi_hanh_chinh, tu_nhien_moi_truong, khoa_hoc_ky_thuat, van_hoa_giai_tri, giao_thong_dia_diem, hanh_dong_thao_tac, trang_thai_tinh_chat, muc_do_so_luong_thoi_gian, truu_tuong_logic, khac`

### 3.2 `ngu_phap.json` (H2) — mondai 7, 8, 9
```json
{"n2-2026-07-31": {"m": 7, "diem_np": "〜とは", "phu": "", "loai": "mau_cau", "nhom": "dinh_nghia_chu_de", "cap": "N2", "nghia": "… là … (định nghĩa)"}}
```
- `diem_np` (khóa chính để đo lặp lại — phải NHẤT QUÁN): điểm ngữ pháp quyết định đáp án, dạng chuẩn sách giáo khoa, thể từ điển, không chia (〜わけにはいかない, không phải 〜わけにはいかなかった). Gắn vào từ khác thì bắt đầu bằng "〜"; liên từ/phó từ/chỉ thị viết trơn (しかし, いったい, その). Kính ngữ: viết dạng gốc (いただく, おる, お〜になる, ご〜する, 〜させていただく). Hai điểm thì `diem_np` là điểm phân biệt đáp án, điểm kia vào `phu`. Cùng một điểm viết khác nhau phải gộp về một cách viết.
- `loai`: `mau_cau, kinh_ngu, tro_tu, lien_tu, chi_thi, pho_tu, the_dong_tu, tu_vung, khac`
- `nhom`: `thoi_diem_trinh_tu, nguyen_nhan_ly_do, dieu_kien_gia_dinh, nhuong_bo_doi_lap, muc_dich, so_sanh_muc_do, gioi_han_pham_vi, them_vao_lien_quan, quan_diem_danh_gia, ket_luan_ket_qua, kha_nang, nghia_vu_cam_doan_khuyen, y_chi_du_dinh, phong_doan_truyen_dat, cam_xuc_nhan_manh, kinh_ngu, lien_ket_van_ban, dinh_nghia_chu_de, cach_thuc_phuong_tien, khac`
- `cap`: `N1, N2, N3, N4, khac`

### 3.3 `nghe_m4.json` (H3) — nghe 問題4
```json
{"n2-2026-07-m4-1": {"chuc_nang": "thong_bao_ke", "bieu_hien": "〜なしには〜ない", "loai_bh": "ngu_phap", "kinh_ngu": false, "bay": "hieu_nguoc", "nghia": "không thể … nếu không có …"}}
```
- `chuc_nang` (chức năng câu nói mở đầu): `nho_va, xin_phep, moi_ru_de_nghi, xin_loi, cam_on, khen_ngoi, phan_nan_trach, thong_bao_ke, hoi_y_kien, than_tho_cam_than, khuyen_canh_bao, xa_giao, hoi_xac_nhan, khac`
- `bieu_hien`: biểu hiện then chốt phải hiểu để trả lời (mẫu ngữ pháp, thành ngữ, kính ngữ, từ khó), dạng chuẩn như 3.2; không có thì `""`.
- `loai_bh`: `ngu_phap, thanh_ngu, kinh_ngu, tu_vung, khong`
- `bay` (kiểu bẫy của phương án sai hấp dẫn nhất): `lap_tu, hieu_nguoc, sai_vai, sai_thoi_diem, lac_de, khac`

### 3.4 `nghe_chu_de.json` (H4) — nghe 問題1, 2, 3, 5
```json
{"n2-2026-07-m1-1": {"boi_canh": "cong_ty", "quan_he": "dong_nghiep", "chu_de": "su_kien_chuan_bi", "loai_cau_hoi": "lam_gi_truoc", "so_nguoi": 2}}
```
- `boi_canh`: `cong_ty, truong_hoc, cua_hang_dich_vu, nha, dien_thoai, truyen_thong, co_quan_cong, su_kien_ngoai_troi, giao_thong, khac` (`truyen_thong` = TV/radio/loa thông báo/bài giảng/thuyết trình; `co_quan_cong` = tòa thị chính, thư viện, bệnh viện, bảo tàng…)
- `quan_he`: `dong_nghiep, cap_tren_cap_duoi, thay_tro, ban_be, gia_dinh, khach_nhan_vien, nguoi_la, mot_nguoi_noi, khac`
- `chu_de`: `cong_viec, hoc_tap_nghien_cuu, su_kien_chuan_bi, mua_sam_dich_vu, suc_khoe_the_thao, nha_o_sinh_hoat, du_lich_giai_tri, cong_nghe_san_pham, xa_hoi_moi_truong, kinh_doanh_tiep_thi, van_hoa_nghe_thuat, thu_tuc_quy_dinh, quan_he_giao_tiep, khac`
- `loai_cau_hoi`: `lam_gi_truoc, lam_gi_sau, chon_mua_gi, ly_do, van_de_kho_khan, dieu_quan_trong, y_kien_cam_nghi, chu_de_noi_dung, so_luong_thoi_gian, khac`
- `so_nguoi`: 1, 2 hoặc 3 (3 = từ 3 người trở lên)

### 3.5 `bai_doc.json` (H5) — bài đọc mondai 9–14 + dạng câu hỏi mondai 10–14
```json
{"bai": {"n2-2026-07:p4": {"m": 10, "the_loai": "tieu_luan", "chu_de": "ngon_ngu_giao_tiep"}},
 "cau": {"n2-2026-07-52": {"dang_hoi": "y_kien_tac_gia"}}}
```
- Khóa bài: `<exam_id>:p<pid>` (pid = khóa trong `passages`). `m` = mondai của các câu trỏ tới bài đó (trường `p`).
- `the_loai`: `tieu_luan, giai_thich, nghi_luan, thu_email, thong_bao_huong_dan, hoi_dap_tu_van, tu_su, khac`
- `chu_de`: `giao_duc_hoc_tap, cong_viec_kinh_doanh, ngon_ngu_giao_tiep, tam_ly_cam_xuc, xa_hoi_van_hoa, khoa_hoc_cong_nghe, moi_truong_tu_nhien, suc_khoe_doi_song, nghe_thuat_sang_tao, kinh_te_tieu_dung, quan_he_con_nguoi, khac`
- `dang_hoi` (chỉ câu mondai 10–14): `y_kien_tac_gia, ly_do, giai_thich_gach_chan, chi_thi, noi_dung_khop, so_sanh_AB, tim_thong_tin, muc_dich_van_ban, khac`

## 4. Đề dự đoán — định dạng (Codex C1 sinh ra)
Bốn đề mỗi phần: id `du-doan-chot`, `du-doan-1`, `du-doan-2`, `du-doan-3`; nhãn "Đề chốt", "Dự đoán 1", "Dự đoán 2", "Dự đoán 3". Format số câu = format kỳ 2026-07.

### 4.1 Đọc → web 32 đề
Bản làm việc: `d:\N2\_du_doan\ket_qua\de_doc\du-doan-<x>.js` + `du_doan.js`; lệnh `--xuat` chép vào `d:\N2\JLPT N2 - 32 đề web\data\`.
```
window.N2DATA = window.N2DATA || {};
window.N2DATA["du-doan-1"] = {JSON};
```
JSON cùng cấu trúc `n2-*.js` + các trường thêm:
- gốc: `id`, `y: 2026`, `m: 12`, `label`, `du_doan: true`, `ghi_chu` (1–2 câu tiếng Việt: đề này chọn câu theo tiêu chí gì, tỉ lệ trúng kiểm chứng ngược).
- mỗi câu: giữ nguyên mọi trường gốc (`s, vi, o, a, p, tt, gn, ex, cd, can, nv, note`), đổi `id` = `<id đề>-<no mới>`, `no` = số thứ tự mới liên tục 1…71 như đề thật; thêm `src = {"de": "n2-2019-07", "label": "7/2019", "no": 12}` và `ly_do` (chuỗi tiếng Việt ngắn, vd "〜わけにはいかない · đã ra 4 lần (gần nhất 12/2021)").
- `passages`: khóa lại "1", "2", …; với bài 問題9 đổi nhãn ô trống "（48）" → "（<no mới>）" (cả ngoặc nửa/toàn cỡ) cho đúng số câu mới.
`du_doan.js`:
```
window.N2DATA = window.N2DATA || {};
window.N2DATA.__dudoan = {"exams": [{"id", "label", "y", "m", "total", "counts": {"moji","bunpou","dokkai"}, "mondai": {"1": 5, …}, "ghi_chu", "du_doan": true}]};
```
thứ tự: chot, 1, 2, 3.

### 4.2 Nghe → web luyện nghe
Bản làm việc: `d:\N2\_du_doan\ket_qua\de_nghe\du-doan-<x>.json`; `--xuat` chép vào `d:\N2\_xu_ly_nghe\build\items\` (sau đó Opus chạy `build_web.py`).
JSON theo `d:\N2\_chung\HOP_DONG.md` mục 4 + thêm: gốc `du_doan: true`, `ghi_chu`, `ky: "2026-12"`, `label`, `status` {audio, script, answers, vi: true}. `intro_audio`, `instr_ja` mỗi mondai lấy của kỳ 2026-07.
Mỗi item: chép nguyên object từ `Luyen nghe N2\data\n2-*.js` (đã có dịch/giải thích), đổi `id` = `du-doan-<x>-m<n>-<no mới>`, `no` mới ("1"…; 問題5: "1", "2-1", "2-2"); giữ `audio` (đường dẫn file của kỳ gốc); thêm `src = {"id": "<id item gốc>", "ky": "2019-07", "label": "7/2019", "n": 1, "no": "3"}` và `ly_do`.

## 5. Kết quả phân tích (Codex C1) — `d:\N2\_du_doan\ket_qua\`
- `phan_tich.json` (mọi số liệu cho trang báo cáo) + `SCHEMA.md` (giải thích từng khóa) + `danh_sach_on.json` (danh sách từ/ngữ pháp/biểu hiện nên ôn) + `tom_tat.txt` (tóm tắt số liệu chính, dạng text).
- Trang báo cáo `d:\N2\Du doan N2\index.html` dựng sau từ các file này + `d:\N2\_du_doan\nhan_xet.json` (Opus viết nhận xét/kết luận).
