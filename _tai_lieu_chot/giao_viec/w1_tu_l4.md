# W1 [Haiku] — Tủ biểu hiện 即時応答 (nghe 問題4)

Đọc trước `d:\N2\_tai_lieu_chot\giao_viec\chung.md`.

## Nguồn
1. `d:\N2\_du_doan\ket_qua\danh_sach_on.json` → khóa `"L4"`: danh sách 50 mục ĐÃ XẾP theo độ ưu tiên. Mỗi mục: `khoa` (biểu hiện, vd `ばよかったのに`), `nghia` (nghĩa Việt), `so_lan`, `cac_ky` (list `{t, ky, mondai}`, `ky` dạng `2025-07`), `gan_nhat` (kỳ gần nhất).
2. `d:\N2\_du_doan\nhan\nghe_m4.json`: `{ "<id câu>": {"chuc_nang", "bieu_hien", "loai_bh", "kinh_ngu", "bay", "nghia"} }`, id dạng `n2-2025-07-m4-11` (kỳ = ký tự 3–9).
3. Dữ liệu nghe 32 kỳ (xem chung.md) để lấy câu mẫu.

So khớp biểu hiện: chuẩn hóa bằng cách bỏ `〜`, `～`, khoảng trắng ở cả `khoa` và `bieu_hien`, rồi so bằng nhau.

## Chọn mục
- **Nhóm A — "Nhịp 3 kỳ: ưu tiên số 1"**: mọi biểu hiện của các câu kỳ 7/2025 (id bắt đầu `n2-2025-07-m4-`), theo thứ tự số câu.
- **Nhóm B — "Ra nhiều nhất"**: các mục của `L4` theo đúng thứ tự, BỎ mục có `gan_nhat` là `2025-12` hoặc `2026-07`, bỏ mục đã có ở nhóm A. Lấy tối đa 40 mục.
- **Nhóm C — "Vừa ra ở 12/2025 và 7/2026: để cuối"**: biểu hiện của mọi câu kỳ 12/2025 và 7/2026 (từ nghe_m4.json), chỉ liệt kê 1 dòng mỗi kỳ, cách nhau bằng ` · `, kèm nghĩa ngắn trong ngoặc.

## Mỗi mục (nhóm A và B)
Câu mẫu = câu đề thật có biểu hiện đó, lấy kỳ GẦN NHẤT. Dạng:
```
**〜ばよかったのに** — giá mà… thì tốt (tiếc, trách nhẹ) · ra 10 lần, gần nhất 7/2025
    - Đề 7/2025 câu 11: 「<question_ja>」 → đáp đúng: 「<options[answer-1].text>」
    - Dịch: <script[0].vi hoặc bản dịch câu mở đầu> → <options[answer-1].vi>
    - Bẫy hay gặp: <bay đổi sang tiếng Việt>
```
- `nghia`: lấy từ `L4.nghia` (nhóm B) hoặc `nghe_m4.nghia` (nhóm A). Có thể thêm 2–4 chữ trong ngoặc nếu `chuc_nang` cho biết sắc thái.
- `ra N lần`: với nhóm A dùng `so_lan` của mục L4 khớp nếu có, không có thì đếm số câu trong nghe_m4.json có cùng biểu hiện.
- Bẫy: `hieu_nguoc` → "hiểu ngược nghĩa biểu hiện"; `sai_vai` → "đáp như thể mình là người kia (nhầm vai)"; `lac_de` → "đáp lạc đề, chỉ giống từ"; `sai_thoi_diem` → "nhầm thời điểm (đã/chưa xảy ra)"; `lap_tu` → "lặp lại từ của câu nói".
- Câu tiếng Nhật: bỏ khoảng trắng thừa, giữ nguyên chữ.

Đầu mỗi nhóm 1 câu dẫn:
- A: "Biểu hiện 即時応答 hay quay lại đúng sau 3 kỳ (1,5 năm): 16 kỳ gần nhất có 20 lần lấy lại từ kỳ cách 3 lượt, chỉ 2 lần từ kỳ liền trước. Kỳ cách 12/2026 ba lượt là 7/2025."
- B: "Danh sách xếp theo tần suất (đã bỏ biểu hiện vừa ra ở 12/2025, 7/2026). Kiểm ngược trên 5 kỳ gần nhất: danh sách đứng đầu trúng khoảng 40% số câu 問題4."
- C: "Biểu hiện vừa ra ở 2 kỳ gần nhất gần như không lặp lại ngay (12% so với 25% nếu ngẫu nhiên). Học cuối cùng nếu còn giờ."

## Đầu ra
`d:\N2\_tai_lieu_chot\ban_nhap\w1_tu_l4.md` — bắt đầu bằng dòng `### Tủ 即時応答 (nghe 問題4)`, rồi `#### A. …`, `#### B. …`, `#### C. …`.
