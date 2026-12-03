# Chép file markdown vào Claude Docs [Haiku]

Bạn chép NGUYÊN VĂN các file markdown có sẵn vào một tài liệu Claude Docs, rồi kiểm lại bằng script. Bạn KHÔNG viết nội dung mới, KHÔNG sửa chữ, KHÔNG dịch, KHÔNG đổi định dạng, KHÔNG bỏ dòng nào.

## Chuẩn bị
1. Nạp công cụ: gọi ToolSearch với query `select:mcp__claude_ai_Claude_Docs__update,mcp__claude_ai_Claude_Docs__export,mcp__claude_ai_Claude_Docs__read`.
2. Lấy nội dung từng file bằng công cụ Bash: `cat "/d/N2/_tai_lieu_chot/ban_nhap/<tên file>"` (cho ra chữ thô, không có số dòng). Nếu chữ Nhật/Việt bị lỗi thì dùng công cụ Read, nhưng PHẢI bỏ phần số dòng + dấu tab ở đầu mỗi dòng mà Read thêm vào.
3. Nội dung đưa vào tham số `content` phải giống hệt file: đủ mọi dòng, giữ dòng trống, giữ `**`, `- `, 4 dấu cách thụt đầu dòng, `「」`, dấu câu. Gõ thẳng chữ thật, không dùng mã \uXXXX.

Hằng số:
- C = `{"kind":"project","id":"2072e436-80d3-444d-b834-21e0796701eb"}` (tài liệu)
- Tab chính: file id `1234b253-2e23`, thân (node) id `5cbefe57-efad`
- Tab "Tủ 1": file id `a44113d5-a0c3`, node id `e179a515-e570`
- Tab "Tủ 2": file id `ad170f74-3299`, node id `cdfa109c-83fb`
- Tab "Tủ 3": file id `8fa9f04e-02bc`, node id `3bd190c8-6ef1`

## Việc A — 6 mục vào tab chính (thay khối chờ)
Mỗi file một lần gọi, đúng thứ tự:

| File (trong d:\N2\_tai_lieu_chot\ban_nhap\) | Khối chờ |
| --- | --- |
| s2_phong_thi.md | m4hqgx2p1gs.65 |
| s3_tu_vung.md | m4hqgx2p1gs.66 |
| s4_ngu_phap.md | m4hqgx2p1gs.67 |
| s5_doc_hieu.md | m4hqgx2p1gs.68 |
| s6_nghe.md | m4hqgx2p1gs.69 |
| s8_lich.md | m4hqgx2p1gs.71 |

Lệnh gọi (thay <KHỐI> và <NỘI DUNG FILE>):
```
mcp__claude_ai_Claude_Docs__update(
  ref = {"object":"node","id":"5cbefe57-efad"},
  engine = "prose",
  container = C,
  payload = {"ops":[{"op":"replace","target":{"kind":"blocks","ids":["<KHỐI>"]},
             "with":{"as":"markdown","from":{"kind":"inline","content":"<NỘI DUNG FILE>"}}}]}
)
```
Nếu bị từ chối vì quá dài: chia file tại một dòng bắt đầu bằng `### `. Phần 1 dùng lệnh replace như trên. Phần sau dùng op insert ngay sau khối cuối cùng của phần trước: `{"op":"insert","target":{"kind":"blocks","ids":["<id khối cuối>"]},"side":"after","source":{"as":"markdown","from":{"kind":"inline","content":"<phần sau>"}}}`. Id khối cuối lấy trong `xml` của kết quả lần gọi trước (phần tử cấp ngoài cùng cuối cùng; id viết tắt `.2733` nghĩa là `m4hqgx2p1gs.2733`, ghép tiền tố `session` của kết quả vào).

## Việc B — 12 khúc vào 3 tab (nối vào cuối)
Các khúc ở `d:\N2\_tai_lieu_chot\ban_nhap\tab\`. Đúng thứ tự, mỗi khúc một lần gọi:
- t1_01.md, t1_02.md → node `e179a515-e570`
- t2_01.md, t2_02.md, t2_03.md → node `cdfa109c-83fb`
- t3_01.md … t3_07.md → node `3bd190c8-6ef1`

Lệnh gọi:
```
mcp__claude_ai_Claude_Docs__update(
  ref = {"object":"node","id":"<NODE>"},
  engine = "prose",
  container = C,
  payload = {"ops":[{"op":"insert","target":{"kind":"root"},"side":"end",
             "source":{"as":"markdown","from":{"kind":"inline","content":"<NỘI DUNG KHÚC>"}}}]}
)
```
Không gửi lại một khúc đã gửi thành công (sẽ bị trùng). Nếu một lần gọi báo lỗi, đọc lỗi, sửa đúng chỗ lỗi rồi gửi lại khúc đó một lần.

## Kiểm lại (bắt buộc, sau khi chép xong)
Với mỗi tab bạn đã chép, gọi:
`mcp__claude_ai_Claude_Docs__export(container = C, file = "<file id của tab>", format = "markdown")`
- Nếu kết quả quá lớn và được lưu thành file (thông báo có đường dẫn file), chạy:
  `py -I -X utf8 d:\N2\_tai_lieu_chot\script\kiem_xuat.py "<đường dẫn file kết quả>" <các file nguồn của tab đó, đường dẫn đầy đủ>`
  (Việc A: 6 file s*.md; Tủ 1: t1_01.md t1_02.md; Tủ 2: t2_01..03; Tủ 3: t3_01..07.)
- Nếu kết quả hiện thẳng (không thành file), thử lại với `format = "html"`. Vẫn hiện thẳng thì ghi "không kiểm được bằng script" trong báo cáo; KHÔNG tự chép chuỗi base64 ra file.
- Script in `Tong ... thieu N`. Nếu N > 0: xem các dòng THIEU, tìm khối tương ứng trong tài liệu và sửa cho khớp file nguồn (dùng op replace theo id khối, hoặc insert phần thiếu), rồi kiểm lại. Nếu `Dong nghi dinh so dong` > 0: bạn đã chép nhầm số dòng của Read — sửa lại các khối đó.

## Báo cáo cuối (ngắn, tiếng Việt)
Số lần gọi thành công, kết quả `Tong/thieu` của từng tab, chỗ nào chưa sửa được.
