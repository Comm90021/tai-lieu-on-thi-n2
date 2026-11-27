# Hợp đồng dữ liệu · Sách kaiwa v2

Chốt 26/11/2026. Mọi thợ bám đúng file này. Không đổi tên trường.

## Thư mục `d:\N2\Sach kaiwa v2\`

| Đường dẫn | Nội dung | Ai làm |
| --- | --- | --- |
| `muc_luc.json` | 6 phần, 48 bài (id, phan, tieu_de). Nguồn duy nhất của danh sách bài. | Opus (đã xong) |
| `bai\<id>.json` | Một bài, UTF-8, không BOM. `<id>` 2 chữ số: `01`…`48`. | thợ viết bài |
| `kiem_bai.py` | Kiểm bài: `py -I -X utf8 "d:\N2\Sach kaiwa v2\kiem_bai.py" 01 02 03` (không đối số = kiểm hết). | Opus (đã xong) |
| `build.py` → `index.html` | Trang web một file, mở bằng file://. | thợ dựng web |
| `tts.py` → `audio\<id>\*.mp3` | Đọc bằng edge-tts. | thợ audio |

## Người đọc

Người Việt đã học tới khoảng N3–N2, muốn nói như người bản xứ, rồi lịch sự hơn, khéo hơn, dí dỏm hơn. Lời giải thích viết bằng tiếng Việt tự nhiên, ngắn, rõ. Nhân vật chính là người Việt sống, học hoặc làm việc ở Nhật (tên viết katakana trong lời Nhật: リン, ミン, ナム, ハー, トゥアン, ゴック…).

## Cấu trúc một bài (`bai\<id>.json`)

```json
{
  "id": "01",
  "phan": 1,
  "tieu_de": "đúng như muc_luc.json",
  "tieu_de_ja": "tên bài tiếng Nhật ngắn",
  "muc_tieu": "1–2 câu tiếng Việt: học xong nói được gì",
  "canh": "tiếng Việt, 2–4 câu: ở đâu, ai với ai, quan hệ, mỗi người muốn gì",
  "nhan_vat": [
    {"ten": "リン", "ten_vi": "Linh", "vai": "du học sinh năm 2, 21 tuổi", "gioi": "nu"},
    {"ten": "佐藤", "ten_vi": "Sato", "vai": "bạn cùng lớp", "gioi": "nam"}
  ],
  "hoi_thoai": [
    {"nguoi": "リン", "ja": "あ、佐藤くん。おはよう。", "kana": "あ、さとうくん。おはよう。", "vi": "Ơ, Sato. Chào buổi sáng.", "ghi_chu": "tuỳ chọn: 1 câu tiếng Việt về sắc thái"}
  ],
  "ba_tang": [
    {
      "y": "điều muốn nói, tiếng Việt",
      "sgk": "câu đúng nhưng cứng, kiểu sách giáo khoa",
      "tu_nhien": "câu người Nhật thật sự nói trong cảnh này",
      "kheo": "câu lịch sự hơn / khéo hơn / dí dỏm hơn",
      "vi_sgk": "dịch", "vi_tu_nhien": "dịch", "vi_kheo": "dịch",
      "giai_thich": "tiếng Việt, 2–4 câu: khác nhau ở đâu, dùng với ai, khi nào"
    }
  ],
  "mau_cau": [
    {"mau": "〜てもいい？", "nghia": "tiếng Việt", "dung_khi": "tiếng Việt", "vi_du": "câu Nhật ở cảnh khác", "vi_du_vi": "dịch"}
  ],
  "tu_vung": [
    {"tu": "ばったり", "doc": "ばったり", "nghia": "tình cờ (gặp)"}
  ],
  "chuyen_thu_vi": {"tieu_de": "tiếng Việt", "noi_dung": "tiếng Việt, 80–180 chữ"},
  "shadowing": {"luot": [2, 5, 7], "meo": "tiếng Việt: ngắt nhịp, lên xuống giọng, chỗ nuốt âm"},
  "tu_dap": [
    {"tinh_huong": "tiếng Việt: đối phương nói gì / bạn cần làm gì", "loi_doi_phuong": "câu Nhật đối phương nói (có thể rỗng)", "goi_y": "câu Nhật gợi ý", "goi_y_vi": "dịch"}
  ]
}
```

### Số lượng (kiem_bai.py kiểm)

- `nhan_vat` 2–4 người; `gioi` là `"nam"` hoặc `"nu"`; mỗi `hoi_thoai[].nguoi` phải trùng một `nhan_vat[].ten`.
- `hoi_thoai` 10–18 lượt. `ba_tang` đúng 3 mục. `mau_cau` 5 mục. `tu_vung` 8–14 mục. `shadowing.luot` 3–5 số (đánh từ 1, trỏ vào `hoi_thoai`). `tu_dap` 3–4 mục.
- `kana`: đọc toàn câu bằng hiragana (từ ngoại lai giữ katakana, dấu câu giữ nguyên). **Không có chữ Hán**, không romaji. Tên người Nhật cũng viết kana.
- Mọi trường tiếng Nhật (`ja`, `sgk`, `tu_nhien`, `kheo`, `vi_du`, `goi_y`) không chứa chữ Latin trừ khi thật sự cần (LINE, OK…).

## Quy tắc nội dung

1. Hội thoại **tự viết**, không chép sách hay phim. Lời phải đúng vai và đúng quan hệ: bạn bè nói thể thường có rút gọn tự nhiên (〜てる, 〜ちゃう, 〜んだ, じゃん, っけ); người lạ, khách, cấp trên dùng thể lịch sự hoặc kính ngữ đúng chỗ. Có aizuchi, ngập ngừng (あの、えっと), câu bỏ lửng như người thật.
2. Ba tầng phải khác nhau thật: `sgk` đúng ngữ pháp nhưng nghe như học thuộc; `tu_nhien` là câu người Nhật nói thật; `kheo` nâng lên một bậc (lịch sự hơn, tế nhị hơn, hoặc dí dỏm hơn, tùy bài). Phần 1–3 thiên về tự nhiên và dí dỏm, phần 4–5 thiên về lịch sự và kính ngữ, phần 6 thiên về khéo và hay.
3. `giai_thich`, `ghi_chu`, `meo` chỉ ra điều người Việt hay sai (dịch từng chữ từ tiếng Việt, lạm dụng あなた, nói thẳng quá, dùng kính ngữ sai phía).
4. Không bịa số liệu, luật, tên nguồn, khảo sát. Không khẳng định "người Nhật luôn…"; dùng "thường", "nhiều người", "tùy nơi". `chuyen_thu_vi` là chuyện ngôn ngữ / văn hóa có thật và phổ biến, ví dụ nguồn gốc một câu nói, khác biệt vùng miền, cách hiểu lầm hay gặp.
5. Từ vựng và ngữ pháp quanh N3–N2; từ khó hơn thì đưa vào `tu_vung`.
6. JSON hợp lệ, UTF-8, dùng dấu câu Nhật 「」。、？！ trong câu Nhật.

## Phụ lục tra cứu (`phu_luc\pl1.json` … `pl8.json`)

```json
{
  "id": "pl1",
  "tieu_de": "tiếng Việt",
  "gioi_thieu": "tiếng Việt, 2–4 câu: phụ lục này giúp gì, dùng thế nào",
  "nhom": [
    {"ten": "tên nhóm, tiếng Việt", "ghi_chu": "tùy chọn, tiếng Việt",
     "muc": [
       {"ja": "câu/cụm Nhật", "kana": "đọc toàn bộ bằng kana, không chữ Hán", "vi": "nghĩa tiếng Việt", "dung_khi": "tiếng Việt: dùng với ai, khi nào, lỗi hay gặp"}
     ]}
  ]
}
```

3–12 nhóm, mỗi nhóm 3–25 mục, tổng 40–150 mục. Kiểm: `py -I -X utf8 "d:\N2\Sach kaiwa v2\kiem_phu_luc.py" pl1`. build.py hiện phụ lục thành trang riêng (`#pl1`…) trong mục lục, sau 6 phần.

## Tên file audio (tts.py tạo, build.py dùng)

- Lượt hội thoại thứ i (đánh từ 1): `audio\<id>\h<ii>.mp3` (ii 2 chữ số, vd `h01.mp3`).
- Ba tầng mục j (1–3): `audio\<id>\b<j>_sgk.mp3`, `b<j>_tn.mp3`, `b<j>_kheo.mp3`.
- `audio\<id>\manifest.json`: `{ "h01.mp3": "<đúng chuỗi đã đọc>", … }`; tts.py đọc lại nếu chuỗi thay đổi.
- build.py chỉ hiện nút nghe khi file tồn tại; đường dẫn trong HTML là tương đối (`audio/01/h01.mp3`).
