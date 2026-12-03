# W4 [Haiku] — Khẩu ngữ rút gọn: vì sao đọc script hiểu mà nghe không ra

Đọc trước `d:\N2\_tai_lieu_chot\giao_viec\chung.md`.

Người học hiểu được script khi đọc nhưng tai không bắt kịp. Một lý do lớn: hội thoại dùng dạng nói rút gọn khác dạng viết. Bạn làm bảng tra các dạng rút gọn, mỗi dạng kèm câu THẬT lấy từ script nghe 32 kỳ.

## Danh sách dạng cần làm (đúng thứ tự; dạng viết → dạng nói)
1. 〜ている → 〜てる / 〜でる
2. 〜ておく → 〜とく / 〜どく; 〜ておいて → 〜といて
3. 〜てしまう → 〜ちゃう / 〜じゃう; 〜てしまった → 〜ちゃった / 〜じゃった
4. 〜なければ(ならない) → 〜なきゃ; 〜なくては → 〜なくちゃ
5. 〜ては → 〜ちゃ; 〜ではいけない → 〜ちゃいけない / 〜ちゃだめ
6. 〜と(言う) → 〜って (trích dẫn: "nghe nói / bảo là")
7. 〜という(の)は / 〜ということ → 〜って / 〜ってこと
8. 〜のだ / 〜のです → 〜んだ / 〜んです; 〜のではないか → 〜んじゃない
9. 〜ではない → 〜じゃない; 〜じゃん (kéo người nghe đồng ý)
10. 〜っけ (hỏi lại điều mình quên)
11. 〜ので → 〜んで
12. 〜ものだ / 〜ものか → 〜もんだ / 〜もんか
13. 〜ところ → 〜とこ
14. 〜わけではない → 〜わけじゃない
15. 〜でしょう / 〜だろう → 〜でしょ / 〜だろ
16. 何か / 何で / 何て → なんか / なんで / なんて
17. それでは → それじゃ / じゃあ / じゃ
18. 〜てもらえる? / 〜てくれない? / 〜てもらえないかな (nhờ vả)
19. やはり → やっぱり / やっぱ; あまり → あんまり; すごく → すっごく
20. 〜というか → 〜っていうか

## Cách lấy câu thật
Viết script duyệt `script[]` của mọi item nghe 32 kỳ (bỏ dòng `sp == "ナ"`), tìm dòng `ja` chứa dạng nói. Mỗi dạng lấy 2 câu, ưu tiên câu NGẮN (≤ 40 ký tự) và kỳ gần đây, của 2 item khác nhau. Ghi nguồn `kỳ · 問題n câu no`.

## Mỗi mục
```
**〜とく / 〜といて** ← 〜ておく / 〜ておいて — làm sẵn, làm trước
    - 「<ja>」 (7/2025 · 問題1 câu 3) — <vi>
    - 「<ja>」 (12/2024 · 問題4 câu 6) — <vi>
```
Nghĩa ngắn (≤ 8 chữ) do bạn viết, đúng nghĩa phổ thông của mẫu. Phần `vi` lấy nguyên từ dữ liệu (rút gọn nếu > 100 ký tự). Dạng nào không tìm được câu thì vẫn ghi dòng chính, bỏ dòng ví dụ, báo lại.

Câu dẫn đầu file (1 đoạn): "Đọc script thấy dễ nhưng nghe không ra thường vì hội thoại nói dạng rút gọn. Mỗi dạng dưới đây có 2 câu thật trong đề nghe 32 kỳ. Cách luyện: đọc câu, rồi mở đúng câu đó trên trang 32 đề nghe lại 3 lần cho tới khi nghe ra từng âm."

## Đầu ra
`d:\N2\_tai_lieu_chot\ban_nhap\w4_khau_ngu.md` — bắt đầu bằng `### Khẩu ngữ rút gọn trong đề nghe`.
