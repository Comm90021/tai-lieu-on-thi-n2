Bạn là thợ code C0 (Codex). Làm việc tự chủ tới khi xong, KHÔNG hỏi lại; gặp chỗ mơ hồ thì tự chọn phương án hợp lý và ghi vào báo cáo. Cuối cùng in báo cáo ≤ 50 dòng.

# Nhiệm vụ: pipeline gọi Gemini (agy CLI) dịch + giải thích script nghe JLPT N2
Cho trang "Luyện nghe N2". Dữ liệu thật (script tiếng Nhật tách theo câu) sẽ có sau; làm và thử trên mẫu nhỏ tự tạo đúng schema.

Máy Windows, PowerShell 5.1 (KHÔNG có `&&`, dùng `;`). Python 3.14: `py -I -X utf8 <file.py>`; viết script ra file.

## Đọc trước
1. `d:\N2\_chung\HOP_DONG.md` — mục 4: schema câu nghe; phần Gemini điền là `script[].vi`, `options[].vi`, `explain_vi`, `traps_vi`, `vocab[{w,r,vi}]`; đầu ra để riêng ở `build\gemini\<exam_id>.vi.json`.
2. `d:\N2\_xu_ly_v2\scripts\run_gemini.py` và `common.py` — pipeline Gemini đã chạy tốt cho phần đọc (cách gọi agy, chạy song song, retry, lưu kết quả). Học theo.

## Cách gọi Gemini (bắt buộc đúng)
```
C:\Users\user\AppData\Local\agy\bin\agy.exe -p "<prompt>" --model gemini-3.8-flash-medium --print-timeout 300s
```
- Kết quả ở stdout. Prompt qua đối số `-p` (không nhận stdin), **≤ 20.000 ký tự** (giới hạn dòng lệnh Windows) → chia lô.
- KHÔNG dùng `--dangerously-skip-permissions`. Dặn Gemini không dùng công cụ, chỉ trả JSON. Tự lưu stdout ra file.
- Gọi bằng `subprocess.run([...], capture_output=True, text=True, encoding="utf-8")` (list đối số, không qua shell).
- Model: `gemini-3.8-flash-medium` (KHÔNG dùng bản high).
- Nếu sandbox chặn không chạy được agy (lỗi mạng/quyền), KHÔNG cố vượt: hoàn thành code + chạy phần kiểm tra không cần mạng, ghi rõ lệnh để Opus chạy thử ngoài sandbox.

## Quyền ghi (chỉ ở đây)
- `d:\N2\_xu_ly_nghe\scripts\gemini_nghe.py`, `d:\N2\_xu_ly_nghe\scripts\prompt_nghe.md` (mẫu prompt tách riêng để Opus duyệt)
- `d:\N2\_xu_ly_nghe\build\gemini\`, `d:\N2\_xu_ly_nghe\build\sample\`
Không đụng `raw\`, `build\items\`, `build\mock\`, các script khác.

## Thiết kế
- Đầu vào: `build\items\<exam_id>.json` (schema hợp đồng mục 4, trường `vi`… rỗng). Kết quả thô từng lô: `build\gemini\<exam_id>\m<n>[-k].json`; hợp nhất: `build\gemini\<exam_id>.vi.json` = `{item_id: {script_vi: [...], options_vi: [...], explain_vi, traps_vi, vocab: [...]}}`.
- Chia lô theo mondai (1 lô = 1 mondai của 1 kỳ; > 18.000 ký tự thì chia nhỏ). Song song `--workers N` (mặc định 6), retry 2 lần khi lỗi/JSON hỏng, bỏ qua lô đã có kết quả hợp lệ (chạy lại/tiếp tục được).
- CLI: `gemini_nghe.py <exam_id|--all> [--workers 6] [--only m4] [--force] [--input <file.json>]`.
- **Kiểm tra bắt buộc** mỗi item: `script_vi` đúng số dòng bằng `script`; `options_vi` đúng số phương án; `explain_vi` không rỗng và nhắc tới đáp án đúng; `vocab` 3–8 mục có `w`,`r`,`vi`, `r` là kana; không lẫn chữ Hán/Trung trong phần tiếng Việt; JSON parse được (bóc khối ```json nếu có). Hỏng → retry; vẫn hỏng → ghi `build\gemini\<exam_id>\loi.tsv`.

## Prompt (`prompt_nghe.md`, có chỗ chèn dữ liệu)
Cho từng câu (đưa vào: mondai + tên dạng, câu hỏi, phương án, đáp án đúng, script từng dòng có người nói), yêu cầu:
1. `script_vi`: dịch từng dòng sang tiếng Việt tự nhiên, sát nghĩa, giữ giọng nói chuyện; giữ tên riêng.
2. `options_vi`: dịch từng phương án.
3. `explain_vi` (3–6 câu): vì sao đáp án đúng — **trích nguyên văn câu then chốt trong script (tiếng Nhật trong 「」)** rồi giải thích; 問題1/2 nêu rõ việc cần làm trước/lý do chính; 問題4 giải thích sắc thái câu nói đầu và vì sao câu đáp phù hợp.
4. `traps_vi`: mỗi phương án sai một câu vì sao dễ nhầm (đổi ý, đã làm rồi, người khác làm, chưa chắc…).
5. `vocab`: 3–8 từ/cụm N2 đáng học trong script (`w` dạng gốc, `r` kana, `vi` nghĩa ngắn).
Chỉ trả JSON đúng schema, không lời dẫn. Người đọc là người Việt ôn N2, nghe còn yếu.

## Thử
- Tạo `build\sample\n2-sample.json` đúng schema: 4–5 câu ngắn thuộc mondai 1, 2, 4 (script kiểu đề N2 do bạn viết, 4–8 dòng; 問題4 chỉ 1 câu nói + 3 phương án đáp).
- Chạy thật với Gemini (`--input build\sample\n2-sample.json`), xem đầu ra, chỉnh prompt tới khi tốt. Đo thời gian mỗi lô.

## Báo cáo cuối
Cách chạy; tóm tắt prompt cuối; 1 kết quả mẫu đầy đủ của 1 câu (để Opus duyệt chất lượng); thời gian/lô; lỗi gặp phải.
