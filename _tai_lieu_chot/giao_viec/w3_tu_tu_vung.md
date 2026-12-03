# W3 [Haiku] — Tủ từ vựng (問題1–6)

Đọc trước `d:\N2\_tai_lieu_chot\giao_viec\chung.md`.

## Nguồn
1. `d:\N2\_du_doan\nhan\tu_vung.json`: `{ "<id câu>": {"m", "lemma", "doc", "tu_loai", "nguon_goc", "nhom", "kieu_doc", "nghia", "phu"} }`. Id dạng `n2-2010-07-1` (kỳ = ký tự 3–9, sau dấu `-` cuối là số câu). `m` = số 問題 (1 漢字読み, 2 表記, 3 語形成, 4 文脈規定, 5 言い換え類義, 6 用法). `lemma` = từ đích, `doc` = cách đọc, `nghia` = nghĩa Việt.
2. Đề đọc 32 kỳ (xem chung.md), phần `moji`: câu `s`, phương án `o[].t`, đáp án `a`.

"3 kỳ gần nhất" = 7/2025, 12/2025, 7/2026.

## Năm nhóm cần xuất (đúng thứ tự)

#### A. Tiền tố / hậu tố 語形成 (問題3)
Gom mọi câu `m == 3` theo `lemma`. Mỗi phụ tố 1 mục, xếp theo số lần giảm dần, hòa thì kỳ gần nhất trước:
```
**諸** (しょ) — các, nhiều (tiền tố) · 5 lần: 7/2010, 7/2012, 7/2014, 12/2017, 12/2023
    - Ví dụ: <câu s của lần gần nhất, ô trống điền đáp án, phần điền in đậm>
    - Bẫy cùng câu: <3 phương án sai, cách nhau bằng dấu phẩy>
```
Phụ tố ra trong 3 kỳ gần nhất thì thêm ` · vừa ra, khả năng thấp` vào cuối dòng chính.
Câu dẫn: "問題3 chỉ có 3 câu nhưng phụ tố lặp lại rất nhiều: học hết danh sách này mất khoảng 30 phút."

#### B. Từ đã hỏi ≥ 2 lần, không ra ở 3 kỳ gần nhất (問題1–6)
Gom theo `lemma` trên mọi `m` 1–6; giữ từ xuất hiện ở ≥ 2 kỳ khác nhau VÀ không xuất hiện ở 3 kỳ gần nhất; bỏ các phụ tố đã có ở nhóm A. Xếp số lần giảm dần, hòa thì kỳ gần nhất trước:
```
**油断** (ゆだん) — lơ là, chủ quan · 3 lần: 7/2015 (問題1), 7/2019 (問題4), 7/2023 (問題1)
```
Câu dẫn: "Luật nghỉ 3 kỳ: một từ đã hỏi gần như không bị hỏi lại trong 3 kỳ kế tiếp (chỉ 3 ngoại lệ trong 32 kỳ), sau đó trở lại bình thường. Đây là các từ đủ điều kiện ra lại."

#### C. Cách đọc 漢字読み đã ra (問題1), trừ 3 kỳ gần nhất
Mỗi câu `m == 1` một dòng, kỳ mới trước:
```
**相互** → そうご (sai: そうごう, しょうご, しょうごう) · 7/2010
```
Đáp đúng = `o[a-1].t`; "sai" = 3 phương án còn lại theo thứ tự trong đề. Từ đích lấy từ phần `<u>…</u>` của `s` (nếu không có thì dùng `lemma`).
Câu dẫn: "Đọc lướt để quen kiểu bẫy: thêm/bớt trường âm (う), âm ngắt (っ), hàng đục (゛)."

#### D. Chữ Hán 表記 đã ra (問題2), trừ 3 kỳ gần nhất
Mỗi câu `m == 2` một dòng, kỳ mới trước:
```
**じゅんちょう** → 順調 (sai: 純調, 順張, 純張) · 12/2015
```
Phần kana lấy từ `<u>…</u>` của `s`.
Câu dẫn: "Bẫy là chữ cùng âm hoặc giống hình; nhìn nghĩa từng chữ để chọn."

#### E. Danh sách bỏ qua: từ đích của 3 kỳ gần nhất
Mỗi kỳ 1 đoạn: `7/2025: 濃い (こい), …` (lemma + cách đọc trong ngoặc, cách nhau dấu phẩy).
Câu dẫn: "Khoảng 90 từ này gần như chắc không bị hỏi lại ở 12/2026 (luật nghỉ 3 kỳ: trong 32 kỳ chỉ 3 ngoại lệ). Không cần ôn."

## Đầu ra
`d:\N2\_tai_lieu_chot\ban_nhap\w3_tu_tu_vung.md` — bắt đầu bằng `### Tủ từ vựng (問題1–6)`, rồi 5 nhóm `#### A…E` như trên. Báo cáo số mục mỗi nhóm.
