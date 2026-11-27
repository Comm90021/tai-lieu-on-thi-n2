Bạn là thợ D (Codex). Làm tự chủ, KHÔNG hỏi lại. Báo cáo cuối ≤ 25 dòng.

# Nhiệm vụ: tìm script nghe (lời thoại đầy đủ) của đề JLPT N2 tháng 12/2025
PDF script trong `d:\N2\_xu_ly_nghe\raw\2025-12\17 (script) N2 12-2025 _260410.pdf` chỉ có câu hỏi + đáp án, KHÔNG có lời thoại. Cần bản có lời thoại (dạng `男：…` / `女：…`).

Máy Windows, PowerShell 5.1 (không có `&&`). Python: `py -I -X utf8 <file.py>` (pypdf đã cài). Tải bằng `curl.exe -sL -A "Mozilla/5.0" -o <file> <url>`. Đi nhẹ: ≤ 15 request, giãn 1 giây.

1. Trang: https://www.tiengnhatdongian.com/de-thi-jlpt-n2-thang-12-2025-bo-de-chuan-co-dap-an-va-file-nghe/ — tìm link PDF (`wp-content/uploads/...pdf`) và link MediaFire dự phòng nếu có. Tải PDF trực tiếp (không cào MediaFire) vào `d:\N2\_xu_ly_nghe\raw\2025-12\alt\`.
2. Trích chữ bằng pypdf: PDF có phần 聴解 script với lời thoại không (đếm dòng có `男：`/`女：`/`男:`/`女:`), ở trang nào? Có lớp chữ hay là ảnh scan? In 20 dòng mẫu của 問題1 1番 nếu có.
3. Nếu là ảnh scan có script: ghi số trang chứa script (để thợ khác đọc bằng ảnh).

Chỉ ghi vào `d:\N2\_xu_ly_nghe\raw\2025-12\alt\` và file nháp `d:\N2\_xu_ly_nghe\build\tmp_D\`.

Báo cáo: URL đã tải, kích thước, có/không có lời thoại, dạng chữ hay ảnh, trang chứa script, 20 dòng mẫu.
