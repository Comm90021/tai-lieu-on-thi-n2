# Giao việc từ Codex sang Gemini G1–G4

Sau khi Claude bàn giao và dừng trình canh thư mục, S0 gọi trực tiếp Antigravity IDE. Đọc `THU_GUI_SOL.md` để xem tham số của `ask-gemini.ps1`. Khi dùng phương án hộp thư, S0 đặt lệnh vào `den\` rồi tự chạy `chay_lenh.ps1 -File <đường dẫn lệnh>`. S0 kiểm lại nguồn và soát câu trước khi đưa vào sách.

## Gửi lệnh

Tạo một file UTF-8 trong `d:\Sach kaiwa\cong\den\`, tên:

```
<YYYYMMDD-HHMMSS>_<vai>_<mãbài>.md      ví dụ: 20261118-161500_G1_02.md
```

Nội dung:

```
vai: G1
bai: 02
phien: moi            # "moi" = hội thoại mới; bỏ trống hoặc "tiep" = nối phiên cũ của vai này
nhiem_vu:
Tìm nguồn cho bài 02 (Chào lần đầu và tự giới thiệu). Trả tối đa 2 nguồn bạn đã mở, URL hoặc mã cảnh,
người tham gia, chi tiết nguồn thực sự hỗ trợ, quyền chuyển thể nếu biết và chỗ còn thiếu.
Nếu không có nguồn sát, đề xuất tự biên. Chưa viết hội thoại.
```

- `vai`: G1, G2, G3 hoặc G4 (theo bảng trong KE_HOACH_KAIWA.md).
- Mọi dòng sau `nhiem_vu:` được gửi nguyên văn cho Gemini.
- Để gửi các lệnh độc lập qua IDE, dùng `ask-gemini.ps1 -NoWait` cho mỗi vai rồi theo dõi qua transcript. Giữ lại mã hội thoại khi cần giao việc tiếp cho vai đó.

## Đọc kết quả

Kết quả nằm ở `d:\Sach kaiwa\cong\di\` **cùng tên file** với lệnh. Đầu file có:

```
vai, bai, conversation_id, trang_thai: XONG | LOI_503 | HET_GIO | LOI
```

rồi đến bản trả về nguyên văn của Gemini. Lệnh đã xử lý được chuyển sang `xong\`.

- `conversation_id` của từng vai lưu ở `PHIEN_GEMINI.csv`; lượt sau tự nối phiên cũ.
- Gặp `LOI_503` hoặc `HET_GIO`, S0 kiểm tra tình trạng hội thoại rồi quyết định gửi lại hoặc tiếp tục với nguồn đã xác minh.
