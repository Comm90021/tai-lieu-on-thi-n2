# W2 [Haiku] — Tủ ngữ pháp (問題7–9)

Đọc trước `d:\N2\_tai_lieu_chot\giao_viec\chung.md`.

## Nguồn
1. `d:\N2\_du_doan\ket_qua\danh_sach_on.json` → khóa `"G"`: 100 mục ĐÃ XẾP theo tần suất. Mỗi mục: `khoa` (vd `によって`), `nghia`, `so_lan`, `cac_ky` (list `{t, ky, mondai}`), `gan_nhat`. BỎ QUA trường `cach_doc` (bị lẫn nội dung khác).
2. `d:\N2\_du_doan\nhan\ngu_phap.json`: `{ "<id câu>": {"m", "diem_np", "phu", "loai", "nhom", "cap", "nghia"} }`, id dạng `n2-2015-07-33` (kỳ = ký tự 3–9), `m` = số 問題 (7, 8, 9).
3. Đề đọc 32 kỳ (xem chung.md), phần `bunpou`.

So khớp: chuẩn hóa bỏ `〜`, `～`, khoảng trắng ở `khoa` và `diem_np`, rồi so bằng nhau.

## Mỗi mục (giữ đúng thứ tự 100 mục)
Câu ví dụ = một câu 問題7 thật có điểm ngữ pháp đó (ưu tiên kỳ gần nhất). Điền đáp án đúng vào ô trống `( )`/`（　）` của `s`, in đậm phần điền bằng `**…**`. Nếu điểm đó chỉ xuất hiện ở 問題8/9 thì bỏ dòng ví dụ.
```
**〜によって** — do, nhờ vào… · ra 5 lần, gần nhất 7/2026
    - Ví dụ (問題7, 7/2015): 雨**によって**試合が中止になった。
    - Dịch: <vi của câu đó, rút gọn ≤ 120 ký tự>
```
- `ra N lần` = `so_lan`; `gần nhất` = `gan_nhat` đổi sang dạng `7/2026`.
- Chia 100 mục thành 4 nhóm theo thứ tự: `#### Hạng 1–25 (học kỹ)`, `#### Hạng 26–50`, `#### Hạng 51–75`, `#### Hạng 76–100 (lướt)`.

Câu dẫn ở đầu file (1 đoạn): "Ngữ pháp không có nhịp lặp theo kỳ; chỉ tần suất là có ích. Kiểm ngược trên 5 kỳ gần nhất: danh sách điểm ngữ pháp ra nhiều nhất trúng 18% số câu ngữ pháp, gấp đôi chọn ngẫu nhiên (10%). Khoảng một nửa số câu ngữ pháp của một kỳ là điểm đã từng hỏi trong 32 đề."

## Đầu ra
`d:\N2\_tai_lieu_chot\ban_nhap\w2_tu_ngu_phap.md` — bắt đầu bằng `### Tủ ngữ pháp (問題7–9)`.
