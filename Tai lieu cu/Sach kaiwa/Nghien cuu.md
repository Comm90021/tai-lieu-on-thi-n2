# BLUEPRINT.md — Sách chuyên khảo kết hợp luyện phản xạ tiếng Nhật cho người Việt “Biết chữ N1 – Nói như người Nhật có học”

Cuốn sách nên được thiết kế như một **chương trình chuyển hóa tri thức tuyên bố thành kỹ năng tự động**, không phải một cuốn ngữ pháp thứ 101: người học N2–N1 đã giàu từ vựng (vốn được lưu ở trí nhớ tuyên bố) nhưng chưa có “động cơ” chia thể và lắp trợ từ trong trí nhớ thủ tục, nên 1.000 trang phải dành gần một nửa (≈47%) cho luyện phản xạ có đồng hồ và lấy chính kho Kanji N2–N1 làm nguyên liệu luyện tập. Bản đặc tả dưới đây chia sách thành 9 Phần, 66 chương, đúng 1.000 trang A4 và 420.000 từ. Mỗi chương có mã, định lượng, phạm vi và ranh giới riêng để Codex viết rời từng file mà không chồng lấn.

## TL;DR

- **Chẩn đoán:** “Lệch pha N1–N5” không phải do lười học ngữ pháp mà do *lệch hệ lưu trữ*. Từ vựng nằm ở trí nhớ tuyên bố, còn ngữ pháp phải chạy bằng trí nhớ thủ tục (Ullman). Kỹ năng lại mang tính đặc thù: luyện đọc/nhận diện không tự chuyển thành nói (DeKeyser). Thêm vào đó là khoảng cách loại hình Việt (đơn lập, SVO, hậu bổ nghĩa) – Nhật (chắp dính, SOV, tiền bổ nghĩa) mà Matsuda (2016) chỉ ra. Vì vậy cuốn sách phải là một cỗ máy *proceduralization*.
- **Kiến trúc:** 9 Phần / 66 chương / 1.000 trang / 420.000 từ (quy ước 420 từ/trang). Tỷ lệ toàn sách: Lý thuyết bản chất 31,4% – Bảng đối chiếu lỗi Việt-Nhật 21,65% – Bài tập phản xạ 46,95%. Lộ trình đi từ động cơ chia thể → trợ từ & dòng thông tin → góc nhìn (態・視点・授受) → thì/tình thái → văn phong & 敬語 → ngữ dụng → lập luận, thuyết phục bằng từ Hán-Nhật N1 → tích hợp.
- **Quy chuẩn cho Codex:** mọi chương dùng chung một khuôn 10 mục, hệ bài tập 7 tầng có giới hạn thời gian (≤3 giây/biến đổi đơn) và tiêu chí đạt ≥90% đúng ở 2 phiên cách nhau ≥48 giờ. Có sổ đăng ký lỗi (mỗi lỗi chỉ thuộc một chương chủ). Cấm Romaji, furigana chỉ dùng cho chữ hiếm theo cú pháp 漢字《よみ》. Đích đo lường là OPI 超級 / CEFR C1–C2, thay cho khái niệm mơ hồ “như người bản xứ”.

---

## 0. HẰNG SỐ KỸ THUẬT (Codex phải đọc trước mọi chương)

| Hằng số | Giá trị | Ghi chú thực thi |
|---|---|---|
| Quy ước số từ/trang A4 | **420 từ/trang** | Lề 2,5 cm, cỡ 11pt, có bảng & ví dụ song ngữ |
| Cách đếm từ | Tiếng Việt: 1 token cách bởi khoảng trắng = 1 từ. Tiếng Nhật: 2 ký tự (Kanji/Kana) = 1 từ | Codex tự kiểm bằng script đếm trước khi nộp file |
| Tổng trang / tổng từ mục tiêu | 1.000 trang / 420.000 từ | Nằm trong biên 380.000–450.000 |
| Dung sai mỗi chương | ±5% số từ mục tiêu | Tổng toàn sách vì thế dao động trong khoảng 399.000–441.000 từ |
| Phần không tính trang | Bìa, lời nói đầu (≤4 trang), mục lục, đáp án tổng hợp đặt trong từng chương đã tính | — |
| Tên file | `chapters/P{n}-C{nn}.md` (ví dụ `chapters/P3-C05.md`) | Mỗi chương 1 file |
| Mã lỗi | `E-P{n}C{nn}-{xx}` (ví dụ `E-P3C03-07`) | Lỗi chỉ được *định nghĩa* tại chương chủ |
| Mã bài tập | `D-P{n}C{nn}-T{tầng}-{xxx}` | Dùng cho đáp án & app luyện |
| Chữ viết | Kanji + Kana chuẩn hiện đại; **cấm Romaji tuyệt đối** | Kể cả trong chú thích, tiêu đề, bảng |
| Furigana | Chỉ cho chữ ngoài 常用漢字 hoặc dễ đọc nhầm, cú pháp `漢字《よみ》`, ≤3 lần/trang | Ví dụ: 齟齬《そご》, 忖度《そんたく》 |

---

## PHẦN 1: CHẨN ĐOÁN NGÔN NGỮ HỌC & CƠ CHẾ CHUYỂN HÓA (PEDAGOGICAL ENGINE)

### 1.1. Giải mã hiện tượng “Lệch pha N2/N1 – N5”

**Kết luận chẩn đoán:** người học không thiếu *kiến thức* mà thiếu *thủ tục*. Họ biết 「検討する」 nghĩa là gì, thậm chí biết quy tắc 「させられる」, nhưng không thể sinh ra 「検討させられました」 trong 3 giây giữa một cuộc họp. Có bảy cơ chế chồng lên nhau gây ra hiện tượng này:

**(1) Lệch hệ trí nhớ — mô hình Tuyên bố/Thủ tục (Ullman).** Mô hình Declarative/Procedural của Ullman gắn *từ vựng* với trí nhớ tuyên bố (thùy thái dương) và *ngữ pháp quy tắc* với trí nhớ thủ tục (mạch trán–hạch nền). Mô hình dự đoán rằng ở người học L2 trưởng thành, ngữ pháp ban đầu cũng bị “gửi nhờ” vào trí nhớ tuyên bố, và chỉ khi có đủ trải nghiệm thì mới chuyển dần sang trí nhớ thủ tục. Người học mục tiêu đã đầu tư gần như toàn bộ vào hệ tuyên bố (Kanji, từ Hán-Nhật). Hệ quả là khi nói, họ phải “tra bảng chia thể” một cách có ý thức, như người đọc thuộc lòng luật giao thông nhưng chưa từng cầm lái.

**(2) Kỹ năng mang tính đặc thù — Lý thuyết Thụ đắc kỹ năng (DeKeyser).** Lý thuyết Thụ đắc kỹ năng mô tả ba giai đoạn: tri thức tuyên bố → tri thức thủ tục → tự động hóa. Ở giai đoạn đầu, tiến bộ thể hiện chủ yếu qua *độ chính xác*. Ở giai đoạn sau, tiến bộ thể hiện qua *tốc độ*. DeKeyser định nghĩa luyện tập là “các hoạt động cụ thể trong ngôn ngữ thứ hai, được thực hiện một cách có hệ thống và có chủ đích, nhằm phát triển tri thức và kỹ năng” (DeKeyser 2007, tr. 1). Bài tổng quan của Suzuki, Maie & Hui (2025, *Language Teaching*) tóm tắt quan điểm của nhóm DeKeyser rằng “mere exposure to language is insufficient for automatization” (chỉ tiếp xúc với ngôn ngữ thôi không đủ để tự động hóa), dựa trên Suzuki, Nakata & DeKeyser (2019, “Optimizing second language practice in the classroom”, *Modern Language Journal* 103(3), 551–561). Lý thuyết còn dự đoán *tính đặc thù kỹ năng*: luyện nhận diện (trắc nghiệm JLPT) tạo ra kỹ năng nhận diện, không tạo ra kỹ năng sản sinh. Đây chính là lời giải thích cho người “đọc N1, nói N5”.

**(3) Bằng chứng định lượng về hồ sơ lệch.** Matsuda (2016) phân tích điểm thành phần của người Việt đỗ N2 tại điểm thi Hà Nội. Kết quả: 言語知識 (kiến thức ngôn ngữ) mạnh tương đối, còn đọc hiểu và nghe yếu tương đối (ANOVA, p<.05). Ở cấp độ nói, thông cáo báo chí của 株式会社アルク (ALC) ngày 2/12/2014 (đăng trên PR TIMES) công bố dữ liệu kỳ thi nói JSST thu từ tháng 1/2009 đến tháng 9/2014 trên 626 thí sinh có điểm JLPT, kết luận rằng “日本語能力試験と日本語会話力には中程度の相関（相関係数：r=0.543）が見られる”. Trong 397 người có N1, năng lực nói trải từ cấp 4 đến cấp 10, và 67% chỉ đạt cấp 8 trở xuống (“レベル8…以下が67％”). Lưu ý: đây là dữ liệu doanh nghiệp, chưa qua bình duyệt và gồm nhiều quốc tịch. Trong nghiên cứu học thuật, Yokoyama, Kida & Kubota (2004) đối chiếu JLPT với OPI và mô tả sự cân bằng kỹ năng không đồng đều giữa hai thước đo.

**(4) Nút thắt ở “Bộ lập công thức” (Formulator) — Levelt & Segalowitz.** Trong mô hình sản sinh lời nói của Levelt, khi nói tiếng mẹ đẻ thì khâu mã hóa ngữ pháp và mã hóa âm vị gần như tự động, song song. Segalowitz (2010, *Cognitive Bases of Second Language Fluency*) mở rộng mô hình cho người nói L2 và xác định 7 “điểm gãy lưu loát” (fluency vulnerability points): (f1) lập kế hoạch vi mô, (f2) mã hóa ngữ pháp, (f3) truy xuất lemma, (f4) mã hóa hình thái-âm vị, (f5) mã hóa ngữ âm, (f6) phát âm, (f7) tự cảm nhận (theo tổng quan của Đỗ Thị Huyền Thanh & Đặng Thị Minh Tâm, *Vietnam Social Sciences* 6(212), 2022). Ở L2, khâu mã hóa diễn ra tuần tự và tốn chú ý, nên lời nói bị ngắt quãng. Ông cũng nhấn mạnh nguyên tắc *xử lý phù hợp chuyển giao* (transfer-appropriate processing): truy xuất khi cần sẽ nhanh hơn nếu lúc học, người học đã phải xử lý áp lực chú ý tương tự lúc dùng. Với tiếng Nhật, áp lực này đặc biệt nặng: động từ và toàn bộ chuỗi đuôi thể (態・アスペクト・否定・テンス・丁寧・モダリティ) dồn ở *cuối câu*. Người nói phải “gánh” chuỗi lựa chọn hình thái trong lúc vẫn đang nói phần đầu câu.

**(5) Chuyển di loại hình Việt → Nhật (Selinker; Matsuda).** Selinker (1972) xác định *chuyển di ngôn ngữ mẹ đẻ* là một trong năm quá trình tạo nên **ngôn ngữ trung gian** (interlanguage), và mô tả hiện tượng **hóa thạch** (fossilization). Matsuda (2016) đối chiếu: tiếng Việt là ngôn ngữ đơn lập, không biến hình, trật tự cố định SVO, bổ ngữ đứng sau. Tiếng Nhật là ngôn ngữ chắp dính, có 活用, trật tự SOV, bổ ngữ đứng trước. Bà kết luận rằng hai ngôn ngữ “xa nhau về ngữ pháp” nên việc thụ đắc ngữ pháp của người Việt khó khăn. Các lỗi điển hình bà ghi nhận:
- Người Việt mắc *đủ mọi loại* lỗi danh ngữ, nhiều hơn người học châu Á khác. Đặc biệt, 「N1のN2」 bị nói thành 「N1N2」 ở mọi trình độ, dù lỗi giảm dần khi trình độ tăng.
- Người học dùng 「シナカッタ」 ở những chỗ người Nhật dùng 「シテイナイ」. Bà quy nguyên nhân cho “ảnh hưởng tiếng mẹ đẻ cộng với ảnh hưởng của cách dạy”.
- Trong dữ liệu OPI, người Việt ít dùng chỉ thị từ hệ ソ và ít dùng 「のだ」, khiến liên kết văn bản yếu.

**(6) Từ Hán-Việt: tài sản kèm bẫy.**
- Theo bảng đối chiếu của Matsuda và cộng sự (2008), chỉ khoảng 1/4 từ vựng khớp hoàn toàn hoặc khớp một phần giữa hai ngôn ngữ. Riêng với từ hai chữ Hán, kiểu khớp hoàn toàn AB/AB (会談 ↔ hội đàm) chiếm 36%. Kiểu ứng với từ thuần Việt AB/cd (大人 ↔ người lớn) chiếm 38%.
- Từ vựng cấp 1–2 (tương đương N1–N2) có độ khớp *cao hơn* từ vựng cấp 4. Đây là lợi thế đúng với hồ sơ người học mục tiêu.
- Than Thị Kim Tuyến khảo sát 10.086 từ Hán thuộc 常用漢字. Kết quả: chỉ 28,92% được kiến thức Hán-Việt hỗ trợ, còn 71,06% không được hỗ trợ hoặc bị giao thoa.
- Hệ quả sư phạm: người học hiểu nghĩa từ nhờ Hán-Việt, nhưng lại chọn *khung cách* (trợ từ) theo động từ tiếng Việt. Ví dụ “tham gia cuộc họp” → ❌「会議を参加する」.

**(7) Thiếu “đầu ra bị đẩy” (pushed output) — Swain.** Giả thuyết Đầu ra của Swain gán cho việc nói/viết ba chức năng:
- **Chú ý (noticing):** phát hiện khoảng trống giữa điều muốn nói và điều nói được.
- **Kiểm định giả thuyết:** thử một cách nói và nhận phản hồi.
- **Siêu ngôn ngữ:** suy ngẫm về chính ngôn ngữ mình dùng.

Người học “câm lặng” chưa bao giờ kích hoạt ba chức năng này với ngữ pháp. Họ lại có xu hướng *né tránh*: nghiên cứu ngữ liệu I-JAS của Phạm Thị Thanh Thảo cho thấy người Việt dùng động từ ghép ít hơn hẳn người bản xứ cả về tần suất lẫn chủng loại. Né tránh kéo dài dẫn đến hóa thạch.

**Bằng chứng trực tiếp trên người N1/N2.** Lưu Ngân Tú Uyên khảo sát thí điểm 8 người Việt đã đỗ N1/N2 (quy mô nhỏ):
- Với câu bị động gián tiếp 「彼は奥さんに死なれた」, chỉ 2/8 người chọn đúng.
- 5/8 người chọn câu sai 「石に突然落ちられて痛かった」.
- Nguyên nhân: phần lớn tự động từ có cặp trong tiếng Nhật lại tương ứng với câu bị động trong tiếng Việt. Ví dụ 「写真が見つかった」 ↔ “được tìm thấy”. Vì vậy người Việt dùng bị động ở những chỗ người Nhật dùng tự động từ.

Ngữ liệu I-JAS (Yoshioka 2019, nhiều tiếng mẹ đẻ) ghi nhận 「続く」 bị dùng nhầm tự/tha ở 7/8 lần xuất hiện (87,5%). Trong đó có ví dụ của người Việt: 「話を続いて」「奥さんを、目を覚めて」.

> **Hệ quả thiết kế (Pedagogical Engine):** Mỗi điểm ngữ pháp đi qua chu trình **Hiểu bản chất (tuyên bố) → Quyết định có quy trình (thủ tục hóa) → Biến đổi có đồng hồ (tự động hóa) → Dùng trong tình huống có áp lực chú ý (chuyển giao) → Nói ra – so mẫu – sửa (Swain)**, và **từ vựng N2–N1 luôn là nguyên liệu**. Như vậy lợi thế lớn nhất của người học vừa được tận dụng, vừa được “nối dây” vào hệ thủ tục.

### 1.2. Hệ thống các mảng năng lực bản xứ cần tái tạo (và cách người học vượt lên)

Đích đến được định nghĩa bằng thước đo, không bằng cảm giác. Mốc là **ACTFL-OPI 超級**:
- Nêu được ý kiến có luận cứ, đặt được giả thuyết.
- Bàn được cả chủ đề cụ thể lẫn trừu tượng, xử lý được tình huống ngôn ngữ xa lạ, nói theo dạng **đa đoạn** (複段落).
- Về độ chính xác: các cấu trúc cơ bản gần như không có lỗi mang tính quy luật, từ vựng phong phú, *đặc biệt là từ Hán trừu tượng*.

Mốc tương đương CEFR C1–C2 được nhận diện qua JF日本語教育スタンダード (6 bậc, 493 Can-do của CEFR và 552 Can-do của JF) và 「日本語教育の参照枠」 (文化審議会 2021). JF Standard nêu rõ: *tiếng Nhật của người bản xứ không phải là mô hình lý tưởng*. Đây là cơ sở để cuốn sách nhắm tới việc **vượt** người bản xứ trung bình về độ sắc bén lập luận và khả năng chuyển tầng văn phong có chủ đích.

| Mảng năng lực | Người bản xứ có học sở hữu gì | Điểm gãy của người học mục tiêu | Lợi thế để vượt lên | Phần phụ trách |
|---|---|---|---|---|
| A. Phản xạ chia thể vô thức | Chuỗi 「書かせられなかった」 sinh ra trong một nhịp | Tra bảng có ý thức; sai âm tiện, sai nhóm động từ | Biết sẵn hàng nghìn động từ Hán-Nhật 「〜する」 (chia đều, ít bất quy tắc), dùng làm “bãi tập” an toàn | P2, P4 |
| A’. Biến âm hội thoại tốc độ cao | 「〜ちゃう・〜とく・〜なきゃ・〜んだ・〜って」 | Biết mà không dùng: theo Higashi (2008), người học cao cấp chọn dạng rút gọn khi làm bài viết nhiều hơn khi nói | Theo Wu (2014), chỉ 5 dạng rút gọn hàng đầu đã chiếm >80% dạng rút gọn trong phim truyền hình và đề nghe JLPT, nên học tập trung sẽ hiệu quả | P2-C09 |
| B. Tư duy trợ từ | Trợ từ là “khớp nối” do khung cách của động từ quy định | Chọn trợ từ theo động từ tiếng Việt; nhầm に/で/を | Kho động từ Hán-Nhật cho phép học khung cách theo cụm (「〜に参加する」「〜を実施する」) | P3 |
| B’. Thông tin cũ – mới, は/が, lược chủ ngữ | 「は」 đánh dấu chủ đề (thông tin cũ), 「が」 dùng cho tổng kê / trần thuật trung tính (Kuno; Noda) | Dùng 「は」 mặc định cho mọi “chủ ngữ”; lặp chủ ngữ; liên kết yếu (Matsuda) | Đọc hiểu tốt nên nhận ra mẫu trong văn bản thật | P3-C05/06/09 |
| C. Phân tầng văn phong | Tự chuyển giữa 話し言葉 và 書き言葉 | Nói như văn viết: câu Hán-Nhật dày đặc, cứng | Có sẵn tầng từ vựng cao nhất, chỉ thiếu tầng thấp và tầng trung | P6, P8-C01/02 |
| C’. 敬語 theo ウチ・ソト | 5 loại kính ngữ theo 「敬語の指針」 (2007): 尊敬語・謙譲語Ⅰ・謙譲語Ⅱ（丁重語）・丁寧語・美化語 | Kính ngữ theo trục trên–dưới kiểu Việt; nâng sếp mình trước khách | Dễ nắm hệ thống hóa 5 loại nhờ tư duy phân tích | P6-C03/04/08 |
| D. Ngữ dụng: 相槌 | Maynard (1986, *Linguistics* 24(6): 1079–1108, phân tích các đoạn hội thoại thân mật 3 phút của 12 cặp) kết luận 相槌 của người Nhật xuất hiện “far more frequently” (thường xuyên hơn nhiều) so với tình huống tương đương của người Mỹ; con số “khoảng 3 lần” chỉ xuất hiện ở các nguồn thứ cấp (ví dụ VietTESOL 2020: “three times as frequently”) | Nghe im lặng → bị cho là không quan tâm | Học được “bản đồ vị trí” 相槌 (sau ranh giới ngữ đoạn, sau 「ね」) | P7-C01 |
| D’. Từ chối, đàm phán, phản biện | Lý do mơ hồ (「用事があって…」), xin lỗi và cảm ơn dày đặc | Theo khảo sát DCT 200 sinh viên (Ngô Hương Lan), người Việt đưa lý do chi tiết, mang tính cá nhân, và dùng chiến lược “chặn yêu cầu” (「自分でやってください」) mà văn hóa Nhật xem là thất lễ | Biết trước bản đồ chiến lược nên có thể chọn chiến lược có chủ đích | P7 |
| E. Đưa từ Hán-Nhật N1 vào văn nói | Chen 漢語 đúng liều vào khung câu 和語 | Hoặc né hẳn, hoặc dùng cứng như văn bản hành chính | Đây là “vũ khí” OPI 超級 mà người bản xứ trung bình ít dùng sắc bén | P8 |

---

## PHẦN 2: PHÂN BỔ KIẾN TRÚC 1.000 TRANG A4 (MACRO ARCHITECTURE)

### 2.1. Lộ trình 9 Phần

P1 Chẩn đoán → P2 Động cơ chia thể → P3 Trợ từ & dòng thông tin → P4 Góc nhìn (態・自他・授受) → P5 Thì, tình thái & nối câu → P6 Văn phong & 敬語 → P7 Ngữ dụng hội thoại → P8 Lập luận & thuyết phục → P9 Tích hợp & duy trì.

Logic sắp xếp: phải *có hình thái* (P2) mới lắp được *khung câu* (P3). Có khung câu mới chọn được *góc nhìn* (P4). Có góc nhìn mới tinh chỉnh được *thời gian và thái độ* (P5). Sau đó điều chỉnh *quan hệ người nói* (P6) và *hành vi lời nói* (P7). Cuối cùng là *thuyết phục* (P8) và *tự động hóa tổng hợp* (P9).

### 2.2. Bảng định lượng theo Phần

| Phần | Tên | Số chương | Trang A4 | Số từ mục tiêu | % Lý thuyết | % Bảng lỗi Việt-Nhật | % Bài tập phản xạ | Trang LT / Lỗi / BT |
|---|---|---|---|---|---|---|---|---|
| P1 | Chẩn đoán & cài đặt lại hệ điều hành | 5 | 60 | 25.200 | 60 | 20 | 20 | 36 / 12 / 12 |
| P2 | Động cơ chia thể (活用エンジン) | 9 | 140 | 58.800 | 25 | 15 | 60 | 35 / 21 / 84 |
| P3 | Trợ từ & dòng chảy thông tin | 10 | 150 | 63.000 | 35 | 25 | 40 | 52,5 / 37,5 / 60 |
| P4 | Góc nhìn: 態・自他・授受 | 7 | 105 | 44.100 | 30 | 25 | 45 | 31,5 / 26,25 / 47,25 |
| P5 | Thì, thể, tình thái & nối câu | 8 | 115 | 48.300 | 30 | 25 | 45 | 34,5 / 28,75 / 51,75 |
| P6 | Phân tầng văn phong & 敬語 | 8 | 120 | 50.400 | 30 | 25 | 45 | 36 / 30 / 54 |
| P7 | Ngữ dụng & hội thoại thực chiến | 8 | 120 | 50.400 | 30 | 25 | 45 | 36 / 30 / 54 |
| P8 | Lập luận, thuyết phục & vũ khí Hán-Nhật | 7 | 120 | 50.400 | 35 | 20 | 45 | 42 / 24 / 54 |
| P9 | Tích hợp, mô phỏng & duy trì | 4 | 70 | 29.400 | 15 | 10 | 75 | 10,5 / 7 / 52,5 |
| **Tổng** | | **66** | **1.000** | **420.000** | **31,4** | **21,65** | **46,95** | **314 / 216,5 / 469,5** |

*Diễn giải:* P2 và P9 nghiêng mạnh về bài tập vì đây là nơi xây và kiểm định tự động hóa. P1 nghiêng về lý thuyết vì phải thay đổi niềm tin học tập của người đọc. P3 có tỷ lệ bảng lỗi cao nhất vì chuyển di Việt → Nhật tập trung ở trợ từ và danh ngữ.

---

## PHẦN 3: QUY CHUẨN KỸ THUẬT CHO TÁC GIẢ / CODEX (CHAPTER STYLE GUIDE)

### 3.1. Khuôn chương bắt buộc (10 mục, đúng thứ tự, đúng tiêu đề)

```
---
id: P3-C03
title: "に・で・を: Bản đồ không gian của động từ"
pages: 16
words_target: 6720
ratio: {theory: 35, error_table: 25, drills: 40}
owner_errors: [E-P3C03-01 ... E-P3C03-12]
prerequisites: [P3-C01, P3-C02]
lexicon_domain: "Đô thị – hạ tầng – hành chính"
---
```

| # | Tiêu đề mục (giữ nguyên) | Nội dung bắt buộc | Thuộc nhóm tỷ lệ |
|---|---|---|---|
| 0 | Thẻ chương | YAML như trên | — |
| 1 | 【症状】Câu nói hỏng | 3–5 câu sai điển hình *có thật* của người N2–N1 Việt, kèm “tiếng Việt trong đầu” sinh ra chúng | Bảng lỗi |
| 2 | 【本質】Bản chất | Giải thích cơ chế, mỗi luận điểm kèm 1 sơ đồ hoặc bảng; được trích nghiên cứu (tên tác giả + năm) | Lý thuyết |
| 3 | 【誤用対照表】Bảng đối chiếu lỗi | Bảng 5 cột: Mã lỗi / Tư duy Việt / ❌ Câu sai / ✅ Câu chuẩn / Cơ chế sửa (≤25 từ) | Bảng lỗi |
| 4 | 【判断手順】Quy trình ra quyết định | Cây quyết định hoặc thuật toán 3–6 bước để chọn đúng hình thái/trợ từ trong thời gian thực | Lý thuyết |
| 5 | 【用例バンク】Kho ví dụ | ≥30 câu, ≥60% từ thực (nội dung) thuộc N2–N1, có bản dịch tiếng Việt *tự nhiên* (không dịch từng chữ) | Lý thuyết |
| 6 | 【反射ドリル】Hệ bài tập phản xạ 7 tầng | Xem 3.3 | Bài tập |
| 7 | 【シャドーイング台本】Kịch bản shadowing | 1–2 kịch bản 300–600 ký tự, ghi rõ tốc độ mục tiêu (mora/giây) và các điểm ngắt | Bài tập |
| 8 | 【到達基準】Tiêu chí đạt & tự đánh giá | Bảng tự chấm: tỷ lệ đúng, thời gian phản hồi, Can-do tương ứng | Bài tập |
| 9 | 【解答】Đáp án | Đáp án mọi bài tập có mã `D-…`, kèm biến thể chấp nhận được | Bài tập |
| 10 | 【接続】Liên kết chéo | Danh sách “→ xem Px-Cyy” cho mọi khái niệm không thuộc chương này | — |

### 3.2. Quy tắc đặt ví dụ

1. **Từ vựng N2–N1 là nguyên liệu, ngữ pháp là thao tác.** Mỗi drill biến đổi phải dùng động từ/tính từ trình độ N2–N1 (「見直す」「踏まえる」「妥協する」「懸念する」「促す」「覆す」…). Từ N5 chỉ được xuất hiện ở *khung câu*.
2. **Phân miền từ vựng theo Phần** để tránh lặp ví dụ giữa các chương:

| Phần | Miền từ vựng chủ đạo |
|---|---|
| P2 | Kinh tế – doanh nghiệp – tài chính |
| P3 | Xã hội – đô thị – chính sách công |
| P4 | Sự cố – công sở – quan hệ cá nhân |
| P5 | Khoa học – công nghệ – y tế |
| P6 | Hành chính – dịch vụ khách hàng – giáo dục |
| P7 | Đời sống – cộng đồng – gia đình |
| P8 | Thời sự – đạo đức – triết lý – văn hóa |
| P9 | Hỗn hợp, mô phỏng nghề nghiệp |

3. **Một câu – một điểm mục tiêu.** Mỗi câu ví dụ chỉ được chứa *một* điểm khó chưa học. Điểm thuộc chương sau phải dùng dạng an toàn hoặc chú “→ P5-C02”.
4. **Câu sai phải “thật”.** Câu ❌ phải sinh ra được từ tư duy Việt, kèm dòng “Trong đầu: …” bằng tiếng Việt. Ví dụ: “Trong đầu: *tôi tham gia cuộc họp*” → ❌「会議を参加しました」 → ✅「会議に参加しました」.
5. **Bản dịch tiếng Việt** đặt ngay dưới câu Nhật, in nghiêng, dịch theo nghĩa. Không đặt bản dịch word-by-word, trừ khi đó chính là mục tiêu phân tích (đánh dấu 【直訳】).
6. **Cấm Romaji** ở mọi nơi, kể cả khi mô tả âm. Âm được mô tả bằng Kana và mora (ví dụ 「か｜っ｜た」 = 3 mora).
7. **Văn phong tiếng Việt:** học thuật – sắc gọn, xưng “bạn”, không dùng biểu cảm thừa. Thuật ngữ lần đầu xuất hiện ghi kèm tiếng Nhật trong ngoặc, ví dụ “bị động gián tiếp (間接受身)”.

### 3.3. Hệ bài tập phản xạ 7 tầng (bắt buộc ở mọi chương P2–P9; P1 chỉ dùng tầng 1, 5, 7)

| Tầng | Tên | Mô tả | Giới hạn thời gian | Số lượng tối thiểu/chương |
|---|---|---|---|---|
| T1 | 認識 Nhận diện | Nghe/đọc → chỉ ra hình thái/trợ từ đúng | ≤2 giây/câu | 20 |
| T2 | 変換 Biến đổi đơn | Một gợi ý → một hình thái (ví dụ 「促す」→ sai khiến) | **≤3 giây/câu** | 40 |
| T3 | 連鎖 Biến đổi chuỗi | Một gốc → chuỗi 3–5 hình thái hoặc ghép thể | ≤5 giây/chuỗi | 20 |
| T4 | 意味ドリル Meaningful drill | Chọn hình thái theo ngữ cảnh 2–3 câu | ≤6 giây | 20 |
| T5 | 伝達ドリル Communicative drill | Hỏi–đáp có thông tin thật, hai vai | Theo nhịp hội thoại | 10 lượt |
| T6 | シャドーイング | 3 bước: bám âm → bám nhịp ngữ điệu → bám nghĩa (theo hướng 進化系シャドーイング của Kadota) | Tốc độ mục tiêu ghi trong kịch bản | 1–2 kịch bản |
| T7 | 出力＋気づき Output–Noticing | Nói/viết tự do → so với mẫu → ghi lỗi vào sổ → nói lại (chu trình của Swain) | 2–3 phút | 2 nhiệm vụ |

**Tiêu chí đạt chung:** T2–T3 đạt ≥90% đúng *trong giới hạn thời gian*, ở **2 phiên cách nhau ≥48 giờ** (ứng dụng nguyên lý phân bố luyện tập mà DeKeyser tổng quan). Không đạt thì quay lại mục 4 【判断手順】.

### 3.4. Quy tắc trình bày & tính nhất quán

- Ký hiệu cố định: ❌ sai, △ đúng ngữ pháp nhưng không tự nhiên, ✅ chuẩn, ◎ tự nhiên và sắc sảo (mức 超級).
- Bảng chia thể luôn có cột thứ tự: 辞書形｜ます形｜ない形｜て形｜た形｜ば形｜意向形｜可能｜受身｜使役｜使役受身.
- **Sổ đăng ký lỗi (Error Registry):** mỗi lỗi chỉ được *định nghĩa và giải thích* ở chương chủ. Chương khác chỉ được nhắc mã lỗi và trỏ “→ E-P3C03-07”.
- **Sổ đăng ký mẫu câu:** mỗi mẫu ngữ pháp N2–N1 có đúng một chương chủ (xem cột “Kiến thức trọng tâm” ở Phần 4). Codex không được giảng lại mẫu đã có chủ.
- Độ sâu: mỗi luận điểm lý thuyết phải trả lời được ba câu hỏi “Là gì – Vì sao người Việt sai – Làm sao quyết định trong 3 giây”.

---

## PHẦN 4: MỤC LỤC CHI TIẾT TOÀN BỘ CÁC CHƯƠNG (FULL CHAPTER BLUEPRINT)

> Quy ước: số từ = số trang × 420. Năm thông số mỗi chương: (1) Mã, tên, trang, từ; (2) Vấn đề cốt lõi; (3) Kiến thức trọng tâm; (4) Bài tập đặc thù; (5) Ranh giới.

### PHẦN P1 — CHẨN ĐOÁN & CÀI ĐẶT LẠI HỆ ĐIỀU HÀNH (60 trang · 25.200 từ)

#### P1-C01 · Lệch pha N1–N5: Giải phẫu điểm gãy — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Niềm tin sai “biết nhiều từ thì sẽ nói được”, và cách học tiếp tục dồn vào Kanji/JLPT.
- **Kiến thức trọng tâm:** Mô hình Tuyên bố/Thủ tục (Ullman); ba giai đoạn kỹ năng (DeKeyser); tính đặc thù kỹ năng; dữ liệu hồ sơ điểm N2 Hà Nội (Matsuda 2016); dữ liệu JSST và OPI; khái niệm hóa thạch (Selinker 1972).
- **Bài tập đặc thù:** T1 tự nhận diện hồ sơ bản thân; T7 ghi âm 2 phút “giới thiệu công việc” làm mẫu đầu vào (lưu để so sánh ở P9-C03).
- **Ranh giới:** Chỉ chẩn đoán, không dạy bất kỳ điểm ngữ pháp nào. Không lặp nội dung tiếng Việt – tiếng Nhật đối chiếu (→ P1-C03).

#### P1-C02 · Từ tri thức đến phản xạ: Cơ chế tự động hóa & Giao thức luyện tập — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Luyện sai cách: chép quy tắc, làm trắc nghiệm, nghe thụ động.
- **Kiến thức trọng tâm:** Mô hình Levelt (Conceptualizer–Formulator–Articulator); 7 điểm gãy lưu loát (Segalowitz 2010); xử lý phù hợp chuyển giao; Giả thuyết Đầu ra (Swain); cơ chế shadowing; quy luật lũy thừa của luyện tập; nguyên tắc phân bố luyện tập; giải thích hệ 7 tầng và tiêu chí 3 giây.
- **Bài tập đặc thù:** Diễn tập *quy trình* một phiên luyện 25 phút (bấm giờ, ghi sổ lỗi, shadowing 3 bước) trên một mẫu trung tính.
- **Ranh giới:** Là hướng dẫn phương pháp. Không chứa drill ngữ pháp thật (drill bắt đầu từ P2-C01).

#### P1-C03 · Bản đồ chuyển di Việt–Nhật: Đơn lập gặp chắp dính — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Dịch word-by-word: giữ trật tự SVO, đặt bổ ngữ sau, không biến hình, dùng hư từ thay cho đuôi chia.
- **Kiến thức trọng tâm:** So sánh loại hình (Matsuda 2016): SOV/SVO, tiền/hậu bổ nghĩa, chắp dính/đơn lập; “thời” trong tiếng Việt (đã/đang/sẽ) so với テンス・アスペクト; bản đồ tổng quát các vùng chuyển di âm tính (trợ từ, danh ngữ, bị động, thì-thể, 敬語, chiến lược từ chối). Chỉ dừng ở mức *bản đồ*.
- **Bài tập đặc thù:** “Đảo ngược câu Việt”: đưa câu tiếng Việt và yêu cầu chỉ vẽ *sơ đồ khung* SOV trước khi điền từ (T1/T7).
- **Ranh giới:** Không đi vào chi tiết từng vùng lỗi. Mỗi vùng chỉ có 1 ví dụ và trỏ đến chương chủ.

#### P1-C04 · Hán-Việt: Tài sản và cái bẫy — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Dùng từ Hán-Nhật theo nghĩa/ngữ pháp Hán-Việt: đảo vị trí chữ (課外 ↔ ngoại khóa), lệch nghĩa (注意 ↔ chú ý / nhắc nhở), sai từ loại, sai khung cách.
- **Kiến thức trọng tâm:** 7 loại quan hệ chữ Hán Nhật–Việt (AB/AB, AB/AC, AB/BA, AB/CA, AB/CD, AB/cd, khác) theo Matsuda và cộng sự; số liệu ~1/4 khớp hoặc khớp một phần, AB/AB 36%; số liệu 28,92% hỗ trợ / 71,06% không hỗ trợ hoặc giao thoa (Than Thị Kim Tuyến); quy tắc tương ứng âm Hán-Việt ↔ 音読み (dùng để đoán 長音/撥音); khái niệm “khung cách đi kèm từ” (chỉ giới thiệu).
- **Bài tập đặc thù:** Phân loại nhanh 60 từ N1 theo 7 loại (≤3 giây/từ); phát hiện “bạn giả” trong đoạn văn.
- **Ranh giới:** Không dạy cách đưa 漢語 vào văn nói (→ P8-C01). Không dạy khung cách chi tiết (→ P3-C02/03/04).

#### P1-C05 · Tự chẩn đoán đầu vào & Hồ sơ lỗi cá nhân — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Người học không biết mình hổng ở đâu nên học dàn trải.
- **Kiến thức trọng tâm:** Bài test đầu vào 120 câu (chia thể có bấm giờ, trợ từ, は/が, 態, 敬語, ngữ dụng); thang tự đánh giá theo Can-do của JF Standard và 参照枠; cách lập “Sổ lỗi cá nhân” theo mã E-…; cách chọn lộ trình tắt.
- **Bài tập đặc thù:** Test có bấm giờ; bảng chấm tự động quy ra chỉ định “đọc chương nào trước”.
- **Ranh giới:** Câu test chỉ *kiểm tra*, không giải thích. Lời giải chỉ trỏ mã chương.

### PHẦN P2 — ĐỘNG CƠ CHIA THỂ (活用エンジン) (140 trang · 58.800 từ)

#### P2-C01 · Kiến trúc động từ: Ba nhóm, gốc từ và nhận diện tức thì — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Nhầm nhóm (「帰る」「要る」「限る」 chia như nhóm II), không biết “gốc” để gắn đuôi.
- **Kiến thức trọng tâm:** Phân tích theo gốc phụ âm/gốc nguyên âm; danh sách động từ nhóm I tận cùng 「〜る」 thường gặp ở N2–N1 (「遮る」「蘇る」「覆る」「募る」「陥る」); 「〜する」 Hán-Nhật và 「〜ずる／〜じる」 (「生じる」「論じる」「重んじる」); bất quy tắc 「来る」「する」「行く」 (って).
- **Bài tập đặc thù:** T1 phân nhóm 100 động từ N1 (≤2 giây); T2 dạng 辞書形 → ます形.
- **Ranh giới:** Chỉ dạy nhận diện nhóm và thể ます. Không dạy て/た (→ P2-C03).

#### P2-C02 · Trục phủ định: ない形 và các biến thể — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Sai 「ない」 với động từ tận cùng 「う」 (「払わない」), sai 「ある→ない」, không chia được phủ định quá khứ và phủ định lịch sự.
- **Kiến thức trọng tâm:** ない形・なかった・ません・ませんでした; 「〜ず（に）」「〜ぬ」 (nhận diện trong văn viết); 「〜ないで／〜なくて」 (chỉ hình thái).
- **Bài tập đặc thù:** T2 khẳng định → phủ định với 80 động từ N1; T3 chuỗi 辞書→ない→なかった→ませんでした.
- **Ranh giới:** Không bàn khác biệt nghĩa ないで/なくて (→ P5-C06). Không bàn シナカッタ/シテイナイ (→ P5-C01).

#### P2-C03 · Thể て/た và âm tiện (音便) — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Sai âm tiện (「話して」 bị nói thành 「話いて」; nhầm 「急いで」); chậm khi chia て ngay giữa câu.
- **Kiến thức trọng tâm:** Bảng âm tiện theo âm cuối (う・つ・る→って; む・ぶ・ぬ→んで; く→いて; ぐ→いで; す→して); ngoại lệ 「行く」; て形 của tính từ và danh từ (chỉ hình thái, tham chiếu P2-C06).
- **Bài tập đặc thù:** “Máy âm tiện” — nghe 辞書形, nói て形 ≤2 giây (120 mục); shadowing chuỗi hành động công việc.
- **Ranh giới:** Không dạy ý nghĩa ～ている/～てある/～ておく (→ P4-C07, P5-C01). Không dạy liên kết câu bằng て (→ P5-C06).

#### P2-C04 · Hình thái điều kiện & ý chí: ば・たら・意向形 — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Chia sai 「ば」 (「書けば」「なければ」「よければ」); lẫn 意向形 với ます形.
- **Kiến thức trọng tâm:** ば形 của động từ, tính từ, danh từ; たら形; 意向形 (「〜よう／〜おう」), 「〜ましょう」; các hình thái 「〜ようとする」「〜ようと思う」 (chỉ hình thái).
- **Bài tập đặc thù:** T2–T3 chuỗi 辞書→ば→たら→意向; drill “đề xuất nhanh trong họp” (「見直しましょう」「延期しようか」).
- **Ranh giới:** Không dạy khác biệt nghĩa と/ば/たら/なら (→ P5-C02).

#### P2-C05 · Khả năng, mệnh lệnh & cấm chỉ — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Nhầm 可能形 với 受身形 ở động từ nhóm II, dùng ra抜き không ý thức, nhầm 「できる」 với 「〜ことができる」 về văn phong.
- **Kiến thức trọng tâm:** 可能形 của ba nhóm; ら抜き言葉 (thực tế sử dụng và văn phong); 「見える/見られる」「聞こえる/聞ける」; 命令形・禁止形 (「〜な」), 「〜なさい」 (chỉ hình thái và cảnh báo văn phong).
- **Bài tập đặc thù:** T2 “khả năng hay bị động?” (nghe 「決められる」 trong ngữ cảnh → chọn nghĩa); T3 chuỗi.
- **Ranh giới:** Không dạy bị động (→ P2-C07, P4-C03). Không dạy kính ngữ dạng 「〜られる」 (→ P6-C03).

#### P2-C06 · Tính từ い/な & danh từ+だ: Chia toàn bảng — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「綺麗くない」「有名いです」; chia sai quá khứ tính từ; dùng sai 「な／の」 trước danh từ (❌「得意の料理」 thay vì 「得意な料理」).
- **Kiến thức trọng tâm:** Bảng chia い/な/N; tính từ Hán-Nhật N1 dạng な (「顕著な」「曖昧な」「妥当な」「露骨な」); tính từ dạng 「〜的な」; tính từ có cả の và な (「特別な／特別の」).
- **Bài tập đặc thù:** 150 mục biến đổi ≤3 giây dùng tính từ N1; “đánh giá dự án” bằng chuỗi tính từ.
- **Ranh giới:** Không dạy cấu trúc danh ngữ 「N1のN2」 (→ P3-C08).

#### P2-C07 · Hình thái 受身・使役・使役受身 (chỉ hình thái) — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Không sinh được 「させられる」 (nói thành 「させれる」), không biết dạng rút gọn 「〜される」 (「書かされる」).
- **Kiến thức trọng tâm:** Quy tắc hình thành ba dạng cho ba nhóm; 「〜せる／〜させる」; dạng rút gọn sai khiến-bị động của nhóm I; 「〜させていただく」 (chỉ hình thái).
- **Bài tập đặc thù:** “Ma trận 4 ô” (辞書・受身・使役・使役受身) với 60 động từ N1, ≤3 giây/ô.
- **Ranh giới:** **Cấm** giảng nghĩa và cách dùng. Bị động → P4-C03, sai khiến → P4-C04, sai khiến-bị động → P4-C05, させていただく → P6-C08.

#### P2-C08 · Chuỗi thể ghép (複合活用) — 18 trang · 7.560 từ
- **Vấn đề cốt lõi:** Gãy khi ghép 3–5 tầng: 「検討させられたくなかった」「延期されてしまったらしい」.
- **Kiến thức trọng tâm:** Thứ tự xếp tầng chuẩn: 態 → アスペクト → 願望/可能 → 否定 → テンス → 丁寧 → モダリティ; quy tắc “đuôi cuối quyết định cách chia”; các “khối lắp sẵn” (「〜させてもらえませんか」「〜ざるを得なかった」).
- **Bài tập đặc thù:** T3 “Xây tháp”: gốc 「見直す」 + chỉ lệnh nghĩa tiếng Việt → nói chuỗi ≤5 giây; đếm ngược tầng.
- **Ranh giới:** Chỉ luyện *hình thái xếp tầng*. Ý nghĩa từng tầng giải thích ở chương chủ tương ứng (P4, P5).

#### P2-C09 · Biến âm hội thoại tốc độ cao (縮約形) — 18 trang · 7.560 từ
- **Vấn đề cốt lõi:** Nghe không ra 「〜とかなきゃ」「言ったじゃん」; nói thì không dùng dạng rút gọn nên lời nói cứng (Higashi 2008: có kiến thức nhưng chưa đưa vào vận dụng).
- **Kiến thức trọng tâm:** Theo tần suất (ưu tiên 5 dạng chiếm >80% theo Wu 2014): 「んだ／んです」「てる」「って」「ちゃ／じゃ」「けど」; tiếp theo là 「とく／どく」「ちゃう／じゃう」「なきゃ／なくちゃ」「りゃ」「じゃん」「〜てく」「〜んち」; ranh giới văn phong khi dùng.
- **Bài tập đặc thù:** Hai chiều: (a) nghe dạng rút gọn → khôi phục dạng gốc ≤2 giây; (b) dạng gốc → nói dạng rút gọn với nhịp tự nhiên. Shadowing hội thoại tốc độ ≥7 mora/giây.
- **Ranh giới:** Không dạy chọn văn phong theo quan hệ (→ P6-C05). Không dạy trợ từ cuối câu (→ P3-C10).

### PHẦN P3 — TRỢ TỪ & DÒNG CHẢY THÔNG TIN (150 trang · 63.000 từ)

#### P3-C01 · Logic chắp dính: Trợ từ là khớp nối, không phải giới từ — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Coi trợ từ như “ở, với, cho” của tiếng Việt và gắn theo nghĩa từng từ.
- **Kiến thức trọng tâm:** Phân loại trợ từ (格助詞・とりたて助詞・接続助詞・終助詞); khái niệm “khung cách” (格フレーム) của động từ; tại sao chọn trợ từ phải bắt đầu từ *động từ cuối câu* (lập kế hoạch ngược).
- **Bài tập đặc thù:** “Nhìn động từ trước”: cho động từ N1 → nói ngay khung cách (「〜に〜を委ねる」).
- **Ranh giới:** Không đi vào từng cặp trợ từ (→ P3-C02 đến C04).

#### P3-C02 · が・を và khung cách của động từ — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「会議を参加する」「彼を会う」「日本語を分かる」; dùng を với tự động từ (「話を続いて」).
- **Kiến thức trọng tâm:** Động từ chi phối に/と thay cho を (「参加する・反対する・従う・会う・頼る・似る」); が với đối tượng của trạng thái (「分かる・できる・要る・欲しい・好き」); を chỉ điểm rời đi/đường đi (giới thiệu); bảng 120 động từ Hán-Nhật N1 kèm khung cách.
- **Bài tập đặc thù:** T2 “Động từ + khung” ≤3 giây; T4 sửa lỗi trong biên bản cuộc họp.
- **Ranh giới:** Không dạy cặp tự/tha (→ P4-C02). Không dạy に/で địa điểm (→ P3-C03).

#### P3-C03 · に・で・を: Bản đồ không gian — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「図書館に勉強する」「うちにパーティーがある」, ❌「部屋で机を置いた」; nhầm を với nghĩa đi qua/rời khỏi.
- **Kiến thức trọng tâm:** に = điểm tồn tại / điểm đến / điểm gắn vào; で = phạm vi xảy ra hành động hoặc sự kiện; を = đường đi / điểm rời khỏi (「大学を卒業する」「橋を渡る」); で cho sự kiện (「会場で式典が行われる」).
- **Bài tập đặc thù:** “Bản đồ thành phố”: mô tả kế hoạch đô thị bằng 20 câu, mỗi câu ≤4 giây; T4 phân biệt tồn tại và sự kiện.
- **Ranh giới:** Không dạy に cho tác nhân/mục đích/đối tượng (→ P3-C04).

#### P3-C04 · に (tác nhân, đối tượng, mục đích) và へ・と・から・まで・より — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Nhầm 「に」 và 「と」 với đối tượng tương hỗ (「彼と相談する」 / 「先生に相談する」); 「から」 hay 「に」 trong 「もらう」; 「まで／までに」.
- **Kiến thức trọng tâm:** に đối tượng hướng đến; に mục đích (「視察に行く」); と tương hỗ; から nguồn; より so sánh và 「より」 trang trọng (= から); 「まで／までに」.
- **Bài tập đặc thù:** T4 chọn trợ từ theo quan hệ tương hỗ hay một chiều; T5 lên lịch dự án.
- **Ranh giới:** に của tác nhân trong câu bị động/sai khiến chỉ nêu tên và trỏ sang P4-C03/C04.

#### P3-C05 · は và が (I): Thông tin cũ – mới, tổng kê, trần thuật trung tính — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「誰は来ましたか」; dùng 「は」 cho mọi chủ ngữ; không dùng được 「が」 để giới thiệu sự kiện mới.
- **Kiến thức trọng tâm:** Câu 「は」 có cấu trúc thông tin cũ + mới, câu 「が」 tổng kê có cấu trúc mới + cũ; ba nghĩa của が (tổng kê, trần thuật trung tính, đối tượng); năm cách giải thích は/が mà Noda tổng hợp; câu hiện tượng và câu phán đoán; trả lời câu hỏi 「誰が／何が」.
- **Bài tập đặc thù:** “Phóng viên hiện trường”: miêu tả sự kiện đang xảy ra (が) rồi bình luận (は), xen kẽ ≤4 giây/câu.
- **Ranh giới:** Không dạy は đối比, phạm vi chi phối trong mệnh đề phụ (→ P3-C06). Không dạy lược bỏ (→ P3-C09).

#### P3-C06 · は và が (II): Đối比 và phạm vi chi phối — 14 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「私は書いた報告書」; không biết 「は」 tạo hàm ý đối比 (「今日は行きます」 → ngày khác thì không).
- **Kiến thức trọng tâm:** は vượt qua mệnh đề phụ, が dừng trong mệnh đề (「父が晩酌をするとき…」 / 「父は晩酌をするとき…」); 「は」 đối比 và phủ định bộ phận (「全部は分からない」); 「〜は〜が」 (「象は鼻が長い」).
- **Bài tập đặc thù:** T4 viết lại 20 câu ghép có mệnh đề phụ; T5 so sánh hai phương án bằng は đối比.
- **Ranh giới:** Không dạy とりたて khác (→ P3-C07).

#### P3-C07 · とりたて助詞: も・こそ・さえ・すら・しか・だけ・ばかり・なんか・など — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「しか」 đi với khẳng định; nhầm 「だけ／しか」 về sắc thái; đặt sai vị trí so với trợ từ cách (「にだけ」/「だけに」).
- **Kiến thức trọng tâm:** Thứ tự ghép trợ từ cách + とりたて; sắc thái đánh giá (「なんか」 hạ thấp, 「こそ」 khẳng định); các mẫu N1 (「〜すら」「〜たりとも」「〜だに」, chỉ nhận diện).
- **Bài tập đặc thù:** “Nhấn đúng chỗ”: một câu gốc → 6 phiên bản とりたて, giải thích hàm ý bằng tiếng Việt ≤5 giây.
- **Ranh giới:** Không dạy trợ từ cuối câu (→ P3-C10).

#### P3-C08 · の, định ngữ & danh từ hóa — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** 「N1のN2」 → 「N1N2」 (Matsuda); thừa 「の」 (❌「大きいの家」); dịch hậu bổ nghĩa kiểu Việt (❌「本、私が昨日買った」); nhầm 「の／こと」.
- **Kiến thức trọng tâm:** Các nghĩa của の; mệnh đề định ngữ (が→の trong mệnh đề); 「の／こと／もの」 danh từ hóa; 「〜ということ」; danh ngữ ghép Hán-Nhật (khi nào bỏ được の: 「経済政策」).
- **Bài tập đặc thù:** “Đảo bổ ngữ”: câu Việt hậu bổ nghĩa → câu Nhật tiền bổ nghĩa ≤5 giây; xây danh ngữ 3 tầng.
- **Ranh giới:** Không dạy câu dài nhiều tầng định ngữ ở cấp diễn ngôn (→ P5-C08).

#### P3-C09 · Lược bỏ chủ ngữ, chỉ thị từ & liên kết văn bản — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Lặp 「私は」 mỗi câu; lạm dụng 「彼／彼女」; ít dùng hệ ソ nên liên kết yếu (Matsuda).
- **Kiến thức trọng tâm:** Đại từ zero; khi nào bắt buộc nêu chủ ngữ; こ・そ・あ trong văn bản và hội thoại; 「その」 liên kết; liên từ cơ bản (「それで・ところが・つまり」).
- **Bài tập đặc thù:** “Gọt chủ ngữ”: đoạn 10 câu → xóa chủ ngữ thừa; kể lại sự việc 1 phút bằng hệ ソ.
- **Ranh giới:** Liên từ lập luận cấp cao (「したがって・一方で」) → P8-C03; góc nhìn người kể → P4-C01.

#### P3-C10 · Trợ từ cuối câu: ね・よ・よね・な・かな・かい・ぞ・わ — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Dùng 「よ」 với cấp trên thành ra lên lớp; thiếu 「ね」 nên lạnh; dùng 「ね」 cho thông tin người nghe không có.
- **Kiến thức trọng tâm:** Lãnh địa thông tin (縄張り); ね (chia sẻ) / よ (cung cấp) / よね (xác nhận); ngữ điệu lên/xuống; giới tính và văn phong (「わ」「ぞ」, nhận diện).
- **Bài tập đặc thù:** Shadowing ngữ điệu 20 cặp 「ね↑／ね↓」; T4 chọn trợ từ cuối câu theo ai biết thông tin.
- **Ranh giới:** Không dạy 相槌 (→ P7-C01).

### PHẦN P4 — GÓC NHÌN: 態・自他・授受 (105 trang · 44.100 từ)

#### P4-C01 · 視点: Người Nhật đứng ở đâu khi kể chuyện — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Đổi góc nhìn giữa câu (❌「田中さんが私に教えた」 → ✅「田中さんが教えてくれた」); câu hành động trung tính nghe lạnh lùng.
- **Kiến thức trọng tâm:** Nguyên tắc thấu cảm (Kuno) và hệ thống phân cấp góc nhìn; tiếng Nhật “hướng về người nói”; tổng quan ba công cụ (bị động, cho-nhận, ていく/てくる).
- **Bài tập đặc thù:** Kể lại một sự cố công sở từ 3 góc nhìn.
- **Ranh giới:** Chỉ dạy nguyên lý. Từng công cụ có chương chủ riêng (P4-C03, C06, C07).

#### P4-C02 · Tự động từ – tha động từ (有対自他動詞) — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Dùng bị động thay tự động từ (❌「写真は見つけられた」 → ✅「写真が見つかった」); ❌「話を続いて」; 87,5% sai với 「続く」 trong I-JAS.
- **Kiến thức trọng tâm:** Các cặp hình thái (〜まる/〜める, 〜わる/〜える, 〜れる/〜す…); 40 cặp N2–N1 (「緩む/緩める」「損なう/損なわれる」); sắc thái “tự nhiên xảy ra” và văn hóa tránh quy trách nhiệm; tại sao tiếng Việt dùng “bị/được”.
- **Bài tập đặc thù:** “Báo cáo sự cố không đổ lỗi”: chuyển 15 câu tha động từ → tự động từ ≤3 giây.
- **Ranh giới:** Không dạy bị động (→ P4-C03). Không dạy ～てある/～ている kết quả (→ P4-C07).

#### P4-C03 · Bị động: Trực tiếp, gián tiếp (迷惑の受身) và bị động phi nhân xưng — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Không dùng được bị động gián tiếp (chỉ 2/8 người N1/N2 chọn đúng 「奥さんに死なれた」, theo Lưu Ngân Tú Uyên); bị động hóa tự động từ không hợp lệ (❌「石に落ちられた」); nhầm “được” khen thưởng với 受身.
- **Kiến thức trọng tâm:** Bị động trực tiếp; bị động sở hữu (「足を踏まれた」); bị động gián tiếp có hàm ý phiền lụy; bị động phi nhân xưng trong văn viết (「〜と考えられる」「〜が行われた」); tác nhân に/によって/から.
- **Bài tập đặc thù:** “Than phiền kiểu Nhật”: 20 tình huống → câu bị động gián tiếp ≤4 giây; chuyển tin tức chủ động → bị động.
- **Ranh giới:** Không dạy sai khiến-bị động (→ P4-C05). 「〜と考えられる」 trong lập luận (→ P8-C03) chỉ trỏ tới.

#### P4-C04 · Sai khiến: Cưỡng ép, cho phép, nguyên nhân cảm xúc — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Dùng sai khiến với cấp trên (❌「部長に説明させます」); nhầm に/を cho người bị sai khiến; không biết 「〜させてください」 là xin phép.
- **Kiến thức trọng tâm:** Sai khiến cưỡng ép và cho phép; に hay を theo tự/tha động từ; sai khiến cảm xúc (「心配させる」「失望させる」); 「〜させてください／〜させてもらえますか」.
- **Bài tập đặc thù:** T5 trưởng nhóm phân công công việc; T4 xin phép lịch sự.
- **Ranh giới:** 「させていただく」 (dùng đúng và lạm dụng) → P6-C08.

#### P4-C05 · Sai khiến-bị động (使役受身) — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Đảo vai (❌「部長に飲ませた」 khi muốn nói “bị bắt uống”); không biết hàm ý “bị ép, bất đắc dĩ” và hàm ý cảm xúc (「考えさせられる」).
- **Kiến thức trọng tâm:** Cấu trúc vai; hàm ý bị ép; 「考えさせられる・感動させられる」 (bị khiến phải suy nghĩ); so với 「〜ざるを得ない」 (chỉ đối chiếu).
- **Bài tập đặc thù:** “Kể khổ sau giờ làm”: 15 câu ≤4 giây; chuyển cảm nhận về phim/sách sang 「考えさせられた」.
- **Ranh giới:** Không lặp phần hình thái (P2-C07).

#### P4-C06 · Cho – nhận: あげる・くれる・もらう và ～てあげる/くれる/もらう — 19 trang · 7.980 từ
- **Vấn đề cốt lõi:** Thiếu 「〜てくれる」 nên câu vô ơn; dùng 「〜てあげる」 với cấp trên thành ban ơn; nhầm hướng của 「もらう」.
- **Kiến thức trọng tâm:** Trục người nói/ウチ; dạng kính ngữ (「くださる・いただく・さしあげる」, chỉ trỏ P6); 「〜てもらえませんか／〜ていただけませんか」; 「〜てほしい」; ân huệ và trách nhiệm.
- **Bài tập đặc thù:** “Thư cảm ơn bằng miệng”: tường thuật 10 sự giúp đỡ ≤4 giây; T4 chọn động từ cho-nhận theo sơ đồ ウチ.
- **Ranh giới:** Không dạy chiến lược nhờ vả (→ P7-C03). Không dạy hệ kính ngữ (→ P6-C03).

#### P4-C07 · Trợ động từ hướng và kết quả: ていく/てくる・てしまう・ておく・てある・てみる — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Không dùng 「〜てくる」 cho thay đổi hướng về hiện tại; nhầm 「てある/ている」; 「〜てしまう」 chỉ hiểu là “xong”.
- **Kiến thức trọng tâm:** Hướng không gian và thời gian (「増えてきた／減っていく」); 「てしまう」 hoàn tất và tiếc nuối; 「ておく」 chuẩn bị; 「てある」 trạng thái do chủ ý.
- **Bài tập đặc thù:** Mô tả biểu đồ xu hướng (「〜てきた／〜ていく」) ≤5 giây/câu.
- **Ranh giới:** Không lặp ている tiếp diễn và trạng thái (→ P5-C01). Dạng rút gọn đã thuộc P2-C09.

### PHẦN P5 — THÌ, THỂ, TÌNH THÁI & NỐI CÂU (115 trang · 48.300 từ)

#### P5-C01 · テンス・アスペクト: ている, た và ていない — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「まだ食べなかった」 → ✅「まだ食べていない」 (Matsuda); 「知っている／知らない」; ている kết quả với động từ tức thời (「結婚している」).
- **Kiến thức trọng tâm:** Phân loại động từ theo thể (継続・瞬間・状態・第四種); 「た」 hoàn thành và phát hiện (「あ、ここにあった」); thời tương đối trong mệnh đề phụ.
- **Bài tập đặc thù:** Hỏi đáp tiến độ dự án (「もう〜ましたか／いいえ、まだ〜ていません」) ≤3 giây.
- **Ranh giới:** Không dạy てくる/ていく (P4-C07 đã dạy).

#### P5-C02 · Điều kiện: と・ば・たら・なら — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Dùng 「と」 với vế sau là ý chí (❌「駅に着くと電話してください」); không dùng được 「なら」 tiếp nhận thông tin.
- **Kiến thức trọng tâm:** Bảng ràng buộc vế sau; 「たら」 phát hiện; 「なら」 tiếp lời; giả định phản thực (「〜ば〜のに」); các dạng N1 (「〜とすれば」「〜ものなら」, giới thiệu).
- **Bài tập đặc thù:** “Hội đồng tư vấn”: 15 tình huống, chọn điều kiện ≤4 giây; T5 đưa lời khuyên.
- **Ranh giới:** Không lặp hình thái (P2-C04). Lập luận giả thuyết mức 超級 → P8-C04.

#### P5-C03 · Tình thái nhận định: だろう・かもしれない・らしい・ようだ・みたい・そうだ・はずだ・わけだ — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Phán đoán quá chắc (thiếu tình thái nên nghe áp đặt); nhầm 「そうだ」 truyền đạt và 「そうだ」 dáng vẻ; nhầm 「はず／わけ」.
- **Kiến thức trọng tâm:** Thang độ chắc chắn; nguồn chứng cứ (trực tiếp/gián tiếp/suy luận); văn phong của từng dạng.
- **Bài tập đặc thù:** “Bản tin suy đoán”: một dữ kiện → nói với 4 mức chắc chắn ≤4 giây.
- **Ranh giới:** Rào đón trong phản biện (→ P7-C06). 「のだ」 → P5-C04.

#### P5-C04 · のだ／んです: Giải thích, bối cảnh và chất keo hội thoại — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Không dùng 「んです」 nên lời giải thích cụt; lạm dụng thành chất vấn (「なぜ遅れたんですか」 với cấp trên); Matsuda ghi nhận người Việt ít dùng のだ.
- **Kiến thức trọng tâm:** Chức năng giải thích, mở chuyện (「実は〜んですが」), xác nhận, nhận ra; 「わけだ」 so với 「のだ」 (đối chiếu ngắn).
- **Bài tập đặc thù:** Mở 20 cuộc hội thoại bằng 「〜んですが」 ≤3 giây.
- **Ranh giới:** Không dạy nhờ vả đầy đủ (→ P7-C03).

#### P5-C05 · Nghĩa vụ, cho phép, khuyên: なければならない・てもいい・べき・ほうがいい・ことはない — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Dùng 「べきだ」 với cấp trên; nói dạng đủ 「なければなりません」 trong hội thoại (cứng).
- **Kiến thức trọng tâm:** Thang mức độ bắt buộc; dạng khẩu ngữ (trỏ P2-C09); 「〜ざるを得ない」「〜には及ばない」 (N1).
- **Bài tập đặc thù:** “Nội quy → lời khuyên”: chuyển văn bản quy định sang lời nói ≤4 giây.
- **Ranh giới:** Không dạy kính ngữ khuyên cấp trên (→ P6-C04).

#### P5-C06 · Nối mệnh đề: て・ないで/なくて・ながら・し・から・ので・のに・ても — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Câu đơn nối tiếp nhau (thiếu liên kết); 「から」 với cấp trên nghe như đổ lỗi; nhầm 「のに／ても」.
- **Kiến thức trọng tâm:** Quan hệ logic của て; 「ので」 lịch sự; 「し」 liệt kê lý do; 「ながら」 nhượng bộ; 「のに」 bất mãn.
- **Bài tập đặc thù:** Gộp 3 câu đơn → 1 câu ghép ≤6 giây (30 mục).
- **Ranh giới:** Liên từ lập luận → P8-C03.

#### P5-C07 · Mẫu câu N2–N1 “sống” trong hội thoại — 15 trang · 6.300 từ
- **Vấn đề cốt lõi:** Biết 300 mẫu N2–N1 để làm trắc nghiệm nhưng không bao giờ nói ra.
- **Kiến thức trọng tâm:** Chọn 40 mẫu tần suất khẩu ngữ cao (「〜わけではない」「〜わけにはいかない」「〜ものの」「〜に限って」「〜にしては」「〜どころか」「〜からこそ」「〜に越したことはない」「〜ないことはない」…), mỗi mẫu có “tình huống kích hoạt”.
- **Bài tập đặc thù:** “Tình huống → mẫu”: nghe tình huống, nói câu dùng mẫu ≤4 giây; T7 nói 1 phút có cài 5 mẫu.
- **Ranh giới:** Không dạy mẫu lập luận học thuật (→ P8-C03). Không lặp 「〜ざるを得ない」 (P5-C05).

#### P5-C08 · Câu dài: Định ngữ nhiều tầng & sắp xếp thông tin — 12 trang · 5.040 từ
- **Vấn đề cốt lõi:** Câu dài kiểu Việt (đuôi bổ nghĩa kéo sau); hoặc ngược lại, câu Nhật dài nhưng chủ đề lạc khỏi vị trí.
- **Kiến thức trọng tâm:** Nguyên tắc “dài trước, ngắn sau”; đặt chủ đề sớm; chia câu khi nói; chuỗi định ngữ chồng.
- **Bài tập đặc thù:** Nói lại một câu báo chí 80 ký tự thành 2–3 câu nói ≤10 giây.
- **Ranh giới:** Chuyển văn viết → văn nói cấp từ vựng → P8-C02.

### PHẦN P6 — PHÂN TẦNG VĂN PHONG & 敬語 (120 trang · 50.400 từ)

#### P6-C01 · Bản đồ văn phong: 話し言葉・書き言葉・普通体・丁寧体 — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Trộn である体 vào lời nói; dùng です/ます với bạn thân; viết email như chat.
- **Kiến thức trọng tâm:** Ma trận 4 ô (nói/viết × thân/sơ); dấu hiệu từng tầng (liên từ, cuối câu, từ vựng); tính nhất quán văn phong trong một văn bản.
- **Bài tập đặc thù:** Một nội dung → viết lại ở 4 tầng ≤60 giây/tầng.
- **Ranh giới:** Không dạy kính ngữ (→ P6-C03). Không dạy chuyển đổi động trong hội thoại (→ P6-C05).

#### P6-C02 · Từ vựng theo tầng: 和語・漢語・外来語 — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Chỉ biết tầng 漢語 nên nói như đọc công văn (❌「昨日、帰宅後、夕食を摂取しました」).
- **Kiến thức trọng tâm:** 200 cặp 漢語 ↔ 和語 động từ (「検討する／考える」「確認する／確かめる」「実施する／やる・行う」「購入する／買う」); 外来語 trong công sở; mức trang trọng.
- **Bài tập đặc thù:** “Hạ tầng tức thì”: nghe 漢語 → nói 和語 tương ứng ≤2 giây (200 mục); làm chiều ngược lại.
- **Ranh giới:** Chiến lược cài 漢語 vào văn nói để tăng sức nặng → P8-C01.

#### P6-C03 · Hệ 敬語 5 loại (theo 「敬語の指針」 2007): Hình thái — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Lẫn 尊敬語 và 謙譲語 (❌「先生が参りました」); không phân biệt 謙譲語Ⅰ (「伺う」) với 謙譲語Ⅱ (「参る」).
- **Kiến thức trọng tâm:** 5 loại và định nghĩa; động từ đặc biệt (「いらっしゃる・おっしゃる・召し上がる・ご覧になる／伺う・申し上げる・拝見する／参る・申す・いたす・おる」); 「お／ご〜になる」「お／ご〜する」「〜られる」 kính ngữ; 美化語.
- **Bài tập đặc thù:** Ma trận 3 cột (thường/尊敬/謙譲) với 50 động từ ≤3 giây/ô.
- **Ranh giới:** Không dạy chọn theo quan hệ (→ P6-C04). Không dạy lỗi thường gặp (→ P6-C08).

#### P6-C04 · ウチ・ソト: Điều chỉnh kính ngữ theo trục trong – ngoài — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Nâng sếp mình trước khách ngoài (❌「田中部長はいらっしゃいません」 → ✅「田中はただいま席を外しております」); gọi người nhà của mình bằng kính ngữ.
- **Kiến thức trọng tâm:** Ranh giới ウチ di động; đối chiếu với trục trên – dưới của người Việt; xưng hô (「弊社／御社・貴社」「母／お母様」).
- **Bài tập đặc thù:** “Một câu – ba người nghe”: cùng nội dung nói với sếp, khách, đồng nghiệp ≤5 giây/phiên bản.
- **Ranh giới:** Điện thoại/email cụ thể → P6-C06.

#### P6-C05 · Khoảng cách tâm lý & chuyển đổi văn phong động (スピーチレベルシフト) — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Giữ です/ます cứng suốt nhiều năm nên không thân lên được; hoặc chuyển タメ口 quá sớm.
- **Kiến thức trọng tâm:** Chuyển xuống tầng thấp để tạo thân mật, chuyển lên để giữ khoảng cách hoặc nghiêm túc; độc thoại xen thể thường trong câu lịch sự; tín hiệu cho phép chuyển.
- **Bài tập đặc thù:** Phân tích và shadowing đoạn hội thoại có 8 điểm chuyển; T5 đóng vai thân dần qua 3 buổi gặp.
- **Ranh giới:** Small talk theo chủ đề → P7-C08.

#### P6-C06 · Ngôn ngữ doanh nghiệp: Điện thoại, email, cuộc họp — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Lúng túng các khung cố định (「お世話になっております」「恐れ入りますが」「〜の件で」); email thiếu cấu trúc.
- **Kiến thức trọng tâm:** Khung điện thoại (nhận, chuyển, để lại lời nhắn); cấu trúc email (宛名・挨拶・本文・結び); クッション言葉; điều phối cuộc họp.
- **Bài tập đặc thù:** 10 cuộc gọi mô phỏng có bấm giờ; viết email trong 8 phút.
- **Ranh giới:** Không dạy đàm phán (→ P7-C07). Không dạy thuyết trình (→ P8-C05).

#### P6-C07 · Văn viết học thuật & báo cáo: である体 và liên từ logic — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Lẫn 話し言葉 vào báo cáo (「でも」「すごく」「〜けど」); câu luận văn không có chủ đề rõ.
- **Kiến thức trọng tâm:** Bảng thay thế khẩu ngữ → văn viết (「でも→しかし」「なので→そのため」「〜じゃない→〜ではない」); dạng 「〜であろう」「〜と言える」.
- **Bài tập đặc thù:** Chuyển một đoạn ghi âm phát biểu sang đoạn báo cáo 400 ký tự.
- **Ranh giới:** Chiều ngược lại (văn viết → văn nói) → P8-C02. Cấu trúc lập luận → P8-C03.

#### P6-C08 · Lỗi 敬語 kinh điển: 二重敬語, lạm dụng させていただく, バイト敬語 — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** ❌「おっしゃられる」「拝見させていただきます」; 「させていただく」 cho mọi hành động; ❌「〜のほうになります」「よろしかったでしょうか」.
- **Kiến thức trọng tâm:** Điều kiện dùng 「させていただく」 (có sự cho phép và có ân huệ, theo 「敬語の指針」); danh sách 二重敬語 được chấp nhận theo thói quen (「お召し上がりになる」); mức độ chấp nhận của người bản xứ.
- **Bài tập đặc thù:** “Thanh tra 敬語”: đọc 30 câu, phát hiện và sửa ≤5 giây/câu.
- **Ranh giới:** Không giảng lại hình thái (P6-C03).

### PHẦN P7 — NGỮ DỤNG & HỘI THOẠI THỰC CHIẾN (120 trang · 50.400 từ)

#### P7-C01 · 相槌 và kiến trúc lượt lời — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Nghe im lặng, gật đầu không lời; hoặc 相槌 sai vị trí, cắt lời người nói.
- **Kiến thức trọng tâm:** Tần suất 相槌 của người Nhật (Maynard 1986); vị trí xuất hiện (ranh giới ngữ đoạn, sau 「ね」, khi người nói gật đầu); 6 chức năng; kho 相槌 theo văn phong (「ええ・はい・なるほど・そうなんですか・確かに・へえ」); 相槌 khi gọi điện.
- **Bài tập đặc thù:** Nghe 3 phút độc thoại có ký hiệu ranh giới → chèn 相槌 đúng nhịp; shadowing hai vai.
- **Ranh giới:** Không dạy filler của người nói (→ P7-C02).

#### P7-C02 · Từ đệm, filler, câu bỏ lửng (言いさし) và sửa lời — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Filler tiếng Việt (“ờ, à”) chen vào; lặp lại và nói lại liên tục (Matsuda); không biết bỏ lửng để giữ lịch sự.
- **Kiến thức trọng tâm:** 「えーと・あのー・その・まあ」 và chức năng; kéo dài nguyên âm để giữ lượt; 「〜けど…」「〜し…」 bỏ lửng; tự sửa lời mượt mà (「いや、というか」).
- **Bài tập đặc thù:** Nói 1 phút về chủ đề khó với yêu cầu thay mọi khoảng lặng bằng filler Nhật.
- **Ranh giới:** Bỏ lửng trong từ chối → P7-C04.

#### P7-C03 · Nhờ vả và đề nghị (依頼・提案) — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Nhờ thẳng (「〜してください」 với cấp trên); thiếu dẫn nhập và lý do.
- **Kiến thức trọng tâm:** Cấu trúc nhờ vả (gọi → dẫn nhập 「ちょっとお願いがあるんですが」 → lý do → yêu cầu → cảm ơn); thang lịch sự từ 「〜て」 đến 「〜ていただけないでしょうか」; đề nghị (「〜はどうでしょうか」「〜てはいかがですか」).
- **Bài tập đặc thù:** 12 tình huống với chỉ số (khoảng cách, quyền lực, gánh nặng) → nói ≤5 giây.
- **Ranh giới:** Không lặp hình thái cho-nhận (P4-C06).

#### P7-C04 · Từ chối (断り) — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Lý do quá chi tiết, mang tính cá nhân; chiến lược “chặn yêu cầu” (❌「自分でやってください」); thiếu xin lỗi và cảm ơn (Ngô Hương Lan).
- **Kiến thức trọng tâm:** Các công thức ngữ nghĩa trong lời từ chối (xin lỗi, lý do mơ hồ 「ちょっと用事が…」, phương án thay thế, hứa hẹn, cảm ơn); câu bỏ lửng 「ちょっと…」; từ chối cấp trên/khách/bạn; Nhật thiên về trục thân–sơ, Việt thiên về trục quyền lực.
- **Bài tập đặc thù:** “Ma trận từ chối 3×3” (3 quan hệ × 3 mức gánh nặng); ghi âm rồi so với mẫu (T7).
- **Ranh giới:** Không dạy phản biện ý kiến (→ P7-C06).

#### P7-C05 · Xin lỗi, cảm ơn, khen và đáp lời khen — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Đáp lời khen bằng “cảm ơn” cụt hoặc chối quá mức; xin lỗi bằng giải thích dài (bị xem là bào chữa).
- **Kiến thức trọng tâm:** 「すみません」 đa chức năng; 「申し訳ございません」 và thứ tự xin lỗi trước, giải thích sau; khen cấp trên (rủi ro); khiêm tốn khi được khen (「いえいえ、まだまだです」).
- **Bài tập đặc thù:** 15 tình huống xin lỗi cho sự cố mức độ khác nhau, ≤5 giây bắt đầu nói.
- **Ranh giới:** Xin lỗi khách hàng chính thức đã có trong P6-C06. Chương này chỉ xử lý ở cấp độ quan hệ cá nhân.

#### P7-C06 · Bất đồng & phản biện mềm — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** 「違います」「それは間違いです」 nói thẳng; hoặc im lặng đồng ý giả.
- **Kiến thức trọng tâm:** Mở bằng đồng ý một phần (「確かに〜ですが」); rào đón (「〜ような気がします」「〜という見方もあるかと」); câu hỏi thay cho phủ định (「〜という点はいかがでしょうか」); phi cá nhân hóa.
- **Bài tập đặc thù:** “Phản biện 3 nấc”: một ý kiến → phản hồi ở 3 mức mềm/trung/sắc ≤6 giây.
- **Ranh giới:** Cấu trúc lập luận đầy đủ → P8-C03. Tranh luận thời gian thực → P8-C06.

#### P7-C07 · Đàm phán & thương lượng — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Đàm phán kiểu đối đầu, không đọc được 「検討します」 = từ chối mềm; nhượng bộ không có điều kiện.
- **Kiến thức trọng tâm:** Đọc tín hiệu gián tiếp (「前向きに検討します」「持ち帰って相談します」); điều kiện (「〜していただけるのであれば」); neo, nhượng bộ có đổi lại; 根回し.
- **Bài tập đặc thù:** Mô phỏng 3 vòng đàm phán giá – tiến độ, mỗi vòng có kịch bản B giấu.
- **Ranh giới:** Không lặp ngôn ngữ cuộc họp chung (P6-C06).

#### P7-C08 · Hội thoại nhóm, small talk & chuyển chủ đề — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Không chen được vào hội thoại nhóm; chủ đề small talk không phù hợp (thu nhập, tuổi); kết thúc hội thoại đột ngột.
- **Kiến thức trọng tâm:** Chen lượt (「あ、それで言うと」); chuyển chủ đề (「話は変わりますけど」); kết thúc hội thoại (「じゃ、そろそろ」); chủ đề an toàn và rủi ro.
- **Bài tập đặc thù:** Mô phỏng 飲み会 4 người (audio có khoảng trống cho người học).
- **Ranh giới:** Chuyển văn phong động đã có ở P6-C05, chỉ trỏ tới.

### PHẦN P8 — LẬP LUẬN, THUYẾT PHỤC & VŨ KHÍ HÁN-NHẬT (120 trang · 50.400 từ)

#### P8-C01 · Kích hoạt từ Hán-Nhật N1 trong văn nói — 18 trang · 7.560 từ
- **Vấn đề cốt lõi:** Hoặc né 漢語 (nói như N4), hoặc rải 漢語 dày đặc như công văn.
- **Kiến thức trọng tâm:** Quy tắc “một 漢語 chốt trên một câu 和語” (「要するに、コストの問題なんですよ」); 漢語 làm danh từ chốt ý (「懸念」「前提」「課題」「妥当性」); collocation 漢語 trong khẩu ngữ (「〜が懸念されるんですよね」); tiêu chí OPI 超級 về từ vựng trừu tượng.
- **Bài tập đặc thù:** “Nâng cấp câu”: câu 和語 phẳng → thêm đúng một 漢語 chốt ≤4 giây; đánh giá △/✅/◎.
- **Ranh giới:** Không dạy 和語 thay thế (P6-C02). Không dạy cấu trúc lập luận (→ P8-C03).

#### P8-C02 · Chuyển ngữ văn viết N1 → văn nói tự nhiên (言い換え) — 18 trang · 7.560 từ
- **Vấn đề cốt lõi:** Đọc hiểu bài báo N1 nhưng kể lại thì cứng hoặc tắc.
- **Kiến thức trọng tâm:** 6 thao tác (tách câu, đổi danh từ hóa thành động từ, hạ tầng liên từ, thêm のだ/よね, thêm ví dụ cụ thể, rút gọn); “tóm tắt nói” 30 giây.
- **Bài tập đặc thù:** Đọc đoạn N1 200 ký tự → kể lại bằng lời 30 giây (ghi âm, so mẫu ◎).
- **Ranh giới:** Chiều ngược lại đã thuộc P6-C07.

#### P8-C03 · Cấu trúc lập luận: 主張・根拠・反論・再反論 — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Ý kiến không có luận cứ (mức 上級: chỉ liệt kê ví dụ cụ thể, theo mô tả OPI); thiếu nhượng bộ – phản bác.
- **Kiến thức trọng tâm:** Mô hình Toulmin rút gọn; liên từ lập luận (「したがって・一方で・とはいえ・むしろ・そもそも」); mẫu 「〜と考えられる」「〜と言わざるを得ない」「〜に他ならない」; cấu trúc đa đoạn.
- **Bài tập đặc thù:** “Lập luận 90 giây” theo khung 4 phần, chủ đề xã hội; chấm theo bảng tiêu chí 超級.
- **Ranh giới:** Không dạy giả thuyết (→ P8-C04). Không dạy tranh luận tương tác (→ P8-C06).

#### P8-C04 · Giả thuyết & trừu tượng hóa (năng lực OPI 超級) — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Không nói được “nếu xã hội… thì…” ở mức trừu tượng; chỉ kể chuyện cá nhân.
- **Kiến thức trọng tâm:** Mẫu giả thuyết (「仮に〜としたら」「もし〜ていなかったとしたら」「〜としても」); trừu tượng hóa (chuyển từ ví dụ sang khái niệm: 「これは〜という問題に集約される」); chuyển đổi cụ thể ↔ trừu tượng.
- **Bài tập đặc thù:** Câu hỏi kiểu OPI 超級 (「もし〜なら、社会はどう変わると思いますか」), trả lời 2 phút.
- **Ranh giới:** Hình thái điều kiện đã có (P2-C04, P5-C02), không giảng lại.

#### P8-C05 · Thuyết trình & phát biểu dài (複段落) — 18 trang · 7.560 từ
- **Vấn đề cốt lõi:** Đọc slide, không có tín hiệu cấu trúc; kết thúc đột ngột.
- **Kiến thức trọng tâm:** Biểu thức dẫn đường (「まず・次に・最後に・以上のことから」); mở đầu – thân – kết; giải thích biểu đồ (「〜を占める」「〜に比べて」); xử lý câu hỏi đơn giản.
- **Bài tập đặc thù:** Thuyết trình 5 phút có bấm giờ; shadowing bài thuyết trình mẫu.
- **Ranh giới:** Câu hỏi phản bác khó → P8-C06.

#### P8-C06 · Tranh luận thời gian thực & ứng phó câu hỏi khó — 18 trang · 7.560 từ
- **Vấn đề cốt lõi:** Bị hỏi vặn là đứng hình; không biết mua thời gian, không biết làm rõ câu hỏi.
- **Kiến thức trọng tâm:** Mua thời gian (「いい質問ですね。そうですね…」); làm rõ (「〜ということでしょうか」); tách luận điểm; thừa nhận giới hạn mà không thua; chuyển hướng.
- **Bài tập đặc thù:** “Ghế nóng”: 30 câu hỏi khó, bắt đầu trả lời ≤3 giây; tranh luận đôi có trọng tài.
- **Ranh giới:** Không lặp phản biện mềm cơ bản (P7-C06).

#### P8-C07 · Nói khéo: Ẩn dụ, 慣用句, 四字熟語, hài hước và trích dẫn — 16 trang · 6.720 từ
- **Vấn đề cốt lõi:** Lời nói đúng nhưng nhạt; dùng 四字熟語 sai ngữ cảnh.
- **Kiến thức trọng tâm:** 60 慣用句/四字熟語 dùng được trong khẩu ngữ (「本末転倒」「一石二鳥」「腑に落ちる」「棚に上げる」); tự trào; trích dẫn (「〜という言葉がありますが」).
- **Bài tập đặc thù:** Cài 1 thành ngữ vào câu trả lời ≤5 giây; đánh giá độ tự nhiên.
- **Ranh giới:** Không dạy lại 漢語 thông thường (P8-C01).

### PHẦN P9 — TÍCH HỢP, MÔ PHỎNG & DUY TRÌ (70 trang · 29.400 từ)

#### P9-C01 · Mô phỏng tình huống tổng hợp (20 kịch bản) — 22 trang · 9.240 từ
- **Vấn đề cốt lõi:** Kỹ năng rời rạc, chưa phối hợp trong tình huống thật.
- **Kiến thức trọng tâm:** 20 kịch bản (phỏng vấn tuyển dụng, báo cáo sự cố với khách, họp đàm phán, tiệc công ty, tranh luận chính sách…), mỗi kịch bản ghi mã chương liên quan.
- **Bài tập đặc thù:** Nhập vai có kịch bản đối phương ẩn; checklist các mã lỗi cần tránh.
- **Ranh giới:** Không có lý thuyết mới, chỉ trỏ mã chương.

#### P9-C02 · Shadowing nâng cao: Nhịp, trường âm & ngữ điệu — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Phát âm làm giảm độ tin cậy. Ngữ điệu và nhịp của người Việt bị người Nhật đánh giá kém hơn người Trung, Hàn, Thái (Matsuda); lỗi trường âm/âm ngắn và ngắt nhịp.
- **Kiến thức trọng tâm:** Mora và nhịp; 長音・促音・撥音; ngữ điệu câu; tốc độ mục tiêu theo tầng văn phong.
- **Bài tập đặc thù:** Shadowing 3 bước với 8 đoạn từ chậm đến nhanh; tự đo mora/giây.
- **Ranh giới:** Không dạy âm vị riêng lẻ chi tiết (ngoài phạm vi sách). Ngữ điệu trợ từ cuối câu đã có ở P3-C10.

#### P9-C03 · Lộ trình 24 tuần & phác đồ ôn tập ngắt quãng — 14 trang · 5.880 từ
- **Vấn đề cốt lõi:** Học xong rồi quên, hoặc lại rơi về trạng thái hóa thạch.
- **Kiến thức trọng tâm:** Lịch 24 tuần (thứ tự chương, chương có thể bỏ qua theo kết quả P1-C05); lịch ôn ngắt quãng; test giữa kỳ và cuối kỳ (so với bản ghi âm ở P1-C01); hướng dẫn tự luyện OPI.
- **Bài tập đặc thù:** Bộ test cuối kỳ 120 câu (song song với P1-C05) và 2 bài nói theo khung OPI.
- **Ranh giới:** Không lặp nội dung test đầu vào. Câu hỏi phải mới hoàn toàn.

#### P9-C04 · Phụ lục tra cứu tổng hợp — 20 trang · 8.400 từ
- **Vấn đề cốt lõi:** Cần tra nhanh khi luyện mà không phải lật lại chương.
- **Kiến thức trọng tâm:** Bảng chia thể tổng hợp; bảng khung cách 300 động từ N2–N1; bảng 敬語; chỉ mục toàn bộ mã lỗi E-… (một dòng mỗi lỗi, trỏ chương chủ); chỉ mục mẫu câu; bảng thuật ngữ Việt–Nhật.
- **Bài tập đặc thù:** Không có (là phụ lục), chỉ có “thẻ tự kiểm” 1 trang.
- **Ranh giới:** Chỉ tổng hợp, không thêm giải thích mới.

### Bảng kiểm tổng (Codex dùng để xác nhận)

| Phần | Chương | Tổng trang | Tổng từ |
|---|---|---|---|
| P1 | C01–C05 (5) | 60 | 25.200 |
| P2 | C01–C09 (9) | 140 | 58.800 |
| P3 | C01–C10 (10) | 150 | 63.000 |
| P4 | C01–C07 (7) | 105 | 44.100 |
| P5 | C01–C08 (8) | 115 | 48.300 |
| P6 | C01–C08 (8) | 120 | 50.400 |
| P7 | C01–C08 (8) | 120 | 50.400 |
| P8 | C01–C07 (7) | 120 | 50.400 |
| P9 | C01–C04 (4) | 70 | 29.400 |
| **Tổng** | **66 chương** | **1.000** | **420.000** |

---

## Khuyến nghị sản xuất cho Codex

1. **Thứ tự viết:** viết P2-C07 (hình thái) trước P4 để các chương P4 chỉ cần trỏ về. Viết P9-C04 (phụ lục) *sau cùng* bằng cách tổng hợp từ sổ đăng ký lỗi và sổ đăng ký mẫu câu.
2. **Kiểm tra tự động sau mỗi file:**
   - Đếm từ (±5%).
   - Quét ký tự Latin trong khối tiếng Nhật để phát hiện Romaji.
   - Đếm số mục drill theo tầng.
   - Kiểm tra mọi mã E-… được định nghĩa đúng một lần.
   - Đo tỷ lệ từ N2–N1 trong 【用例バンク】.
3. **Kiểm định nội dung:** mọi câu ✅/◎ nên được người bản xứ có học duyệt. Mọi câu ❌ nên đối chiếu với ngữ liệu học viên Việt (I-JAS, cơ sở dữ liệu hội thoại OPI của NINJAL) nếu có thể.

## Caveats (giới hạn của cơ sở nghiên cứu)

- **Thiếu dữ liệu định lượng riêng cho người Việt về trợ từ:** chưa tìm thấy nghiên cứu công bố tỷ lệ lỗi は/が, に/で, を hay 活用 riêng cho người Việt. Các lỗi trợ từ trong bản đặc tả dựa trên ngữ liệu nhiều tiếng mẹ đẻ, phân tích chuyển di của Matsuda và quan sát sư phạm. Codex không được bịa ra phần trăm lỗi.
- **Dữ liệu trên người N1/N2 có quy mô nhỏ:** khảo sát bị động của Lưu Ngân Tú Uyên chỉ là thí điểm 8 người. Số liệu JSST là dữ liệu doanh nghiệp, chưa qua bình duyệt. Hai nguồn này nên được trình bày là *gợi ý*, không phải kết luận.
- **Số liệu Hán-Việt có vẻ mâu thuẫn:** “~1/4 khớp hoặc khớp một phần” (Matsuda), “AB/AB 36%” (cùng bảng, chỉ tính từ hai chữ Hán) và “28,92% được hỗ trợ” (Than Thị Kim Tuyến, 10.086 từ 常用漢字) dùng mẫu số và tiêu chí khác nhau. Khi trích, phải nêu rõ mẫu số của từng con số.
- **Tần suất 相槌:** bài gốc Maynard (1986, *Linguistics* 24(6): 1079–1108; các đoạn hội thoại 3 phút của 12 cặp) chỉ kết luận rằng 相槌 của người Nhật xuất hiện “far more frequently” so với tình huống tương đương của người Mỹ, không nêu tỷ lệ cụ thể. Con số “khoảng 3 lần” chỉ có ở nguồn thứ cấp (ví dụ VietTESOL 2020: “three times as frequently”), và một số tài liệu khác trích “2,9 lần” từ Maynard (1993). Khi dùng con số, phải ghi rõ đó là nguồn thứ cấp.
- **“Ngang hoặc vượt người bản xứ”** được vận hành hóa thành OPI 超級 / CEFR C1–C2, kèm năng lực chuyển tầng văn phong có chủ đích. Mục tiêu “vượt” chỉ thực tế ở *lập luận và độ chính xác văn phong*. Ngữ âm (P9-C02) là vùng hóa thạch dai dẳng nhất, nên đặt kỳ vọng “dễ nghe, đáng tin”, không phải “không phân biệt được với người bản xứ”.