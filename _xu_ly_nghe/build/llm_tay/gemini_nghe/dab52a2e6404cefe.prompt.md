Bạn là giáo viên tiếng Nhật người Việt, chuyên luyện nghe JLPT N2. Nhiệm vụ: dịch và giải thích các câu nghe bên dưới cho học viên Việt Nam đang ôn N2, nghe còn yếu.
KHÔNG dùng bất kỳ công cụ nào (không đọc/ghi file, không chạy lệnh). Chỉ trả về MỘT khối JSON hợp lệ, không lời dẫn, không giải thích ngoài JSON.

DẠNG BÀI: 問題4 即時応答 (Phản xạ tức thời)
問題4 即時応答: một câu nói đầu và 3 câu đáp; chọn câu đáp phù hợp nhất.

DỮ LIỆU ĐẦU VÀO (JSON, mỗi phần tử là một câu nghe):
- id: mã câu (giữ nguyên trong kết quả)
- question: câu hỏi (có thể rỗng)
- options: danh sách phương án (theo thứ tự 1, 2, 3...)
- answer: số thứ tự phương án ĐÚNG (bắt đầu từ 1)
- script: các dòng hội thoại, mỗi dòng [người nói, câu tiếng Nhật]; ナ = người dẫn

[{"id":"n2-2012-12-m4-4","question":"外寒そうだね。寒いときは、うちにいるに限るよね。","options":["寒いのに、うちにいちゃいけないの？","こんな日はうちから出たくないよね。","ほんと、うちにいてもつまんないしね。"],"answer":2,"script":[["女","外寒そうだね。寒いときは、うちにいるに限るよね。"],["ナ","1. 寒いのに、うちにいちゃいけないの？"],["ナ","2. こんな日はうちから出たくないよね。"],["ナ","3. ほんと、うちにいてもつまんないしね。"]]},{"id":"n2-2012-12-m4-5","question":"私、別の仕事が入っちゃったんで、今日の会議の司会かわってくれない？","options":["え、突然言われても困るよ。","僕のかわりにやりたいの？","頼んだからね。よろしく。"],"answer":1,"script":[["女","私、別の仕事が入っちゃったんで、今日の会議の司会かわってくれない？"],["ナ","1. え、突然言われても困るよ。"],["ナ","2. 僕のかわりにやりたいの？"],["ナ","3. 頼んだからね。よろしく。"]]},{"id":"n2-2012-12-m4-6","question":"会場の準備はこの辺で切り上げて、後は明日に回そう。","options":["今日はもうやめたらどうでしょうか。","わかりました。続きはあしたですね。","これですべて準備完了ですね。"],"answer":2,"script":[["男","会場の準備はこの辺で切り上げて、後は明日に回そう。"],["ナ","1. 今日はもうやめたらどうでしょうか。"],["ナ","2. わかりました。続きはあしたですね。"],["ナ","3. これですべて準備完了ですね。"]]},{"id":"n2-2012-12-m4-7","question":"わあ、見て、この北海道ツアー、安い！休みさえあれば絶対行くのにね。","options":["今休むのは難しいよね。","いいな、旅行に行くんだね。","本当、料金が安ければね。"],"answer":1,"script":[["女","わあ、見て、この北海道ツアー、安い！休みさえあれば絶対行くのにね。"],["ナ","1. 今休むのは難しいよね。"],["ナ","2. いいな、旅行に行くんだね。"],["ナ","3. 本当、料金が安ければね。"]]},{"id":"n2-2012-12-m4-8","question":"イベント中止っていう今回の部長の決定は理解しがたいよ。","options":["私も全然納得できない。","本当、わかりやすかったね。","早速イベントの準備しなきゃ。"],"answer":1,"script":[["男","イベント中止っていう今回の部長の決定は理解しがたいよ。"],["ナ","1. 私も全然納得できない。"],["ナ","2. 本当、わかりやすかったね。"],["ナ","3. 早速イベントの準備しなきゃ。"]]},{"id":"n2-2012-12-m4-9","question":"あっ、やっと来た！私もう少しで帰るところだったよ。","options":["いや、僕も今来たところだよ。","もうちょっと待っててくれたらよかったのに。","ごめん、もっと早く来ようと思ったんだけど。"],"answer":3,"script":[["女","あっ、やっと来た！私もう少しで帰るところだったよ。"],["ナ","1. いや、僕も今来たところだよ。"],["ナ","2. もうちょっと待っててくれたらよかったのに。"],["ナ","3. ごめん、もっと早く来ようと思ったんだけど。"]]},{"id":"n2-2012-12-m4-10","question":"この雨、一向に弱まる気配がないね。","options":["はい、むしろひどくなる一方ですね。","わりとすぐ止んでよかったですね。","ようやく雨弱まってきたんですね。"],"answer":1,"script":[["男","この雨、一向に弱まる気配がないね。"],["ナ","1. はい、むしろひどくなる一方ですね。"],["ナ","2. わりとすぐ止んでよかったですね。"],["ナ","3. ようやく雨弱まってきたんですね。"]]},{"id":"n2-2012-12-m4-11","question":"夕べ、駅前の映画館に行ったんだけど、がらがらだったよ。","options":["そんなに音が大きかったの？","今、映画見に行く人、少ないのかな。","週末だから込んでたんだよ。"],"answer":2,"script":[["男","夕べ、駅前の映画館に行ったんだけど、がらがらだったよ。"],["ナ","1. そんなに音が大きかったの？"],["ナ","2. 今、映画見に行く人、少ないのかな。"],["ナ","3. 週末だから込んでたんだよ。"]]},{"id":"n2-2012-12-m4-12","question":"会社の入社試験何社も受けたんだけど、結果はさっぱりだよ。","options":["うまく行ってるんだね。","さっぱりしてよかったね。","諦めずにがんばって。"],"answer":3,"script":[["男","会社の入社試験何社も受けたんだけど、結果はさっぱりだよ。"],["ナ","1. うまく行ってるんだね。"],["ナ","2. さっぱりしてよかったね。"],["ナ","3. 諦めずにがんばって。"]]}]

YÊU CẦU CHO TỪNG CÂU:
1. "script_vi": mảng dịch tiếng Việt, ĐÚNG BẰNG số dòng của script, dòng i dịch dòng i (kể cả dòng của ナ). Dịch tự nhiên, sát nghĩa, giữ giọng nói chuyện (thân mật/lịch sự đúng như bản gốc), không dịch máy cứng. Giữ tên riêng (dùng romaji hoặc để nguyên tên Nhật như 田中 -> "Tanaka"). Chỉ viết bản dịch, KHÔNG kèm tên người nói.
2. "options_vi": mảng dịch từng phương án, ĐÚNG BẰNG số phương án.
3. "explain_vi": 3–6 câu tiếng Việt giải thích vì sao đáp án đúng. Bắt buộc nêu rõ "đáp án đúng là phương án số N" (N = answer), và TRÍCH NGUYÊN VĂN (tiếng Nhật, đặt trong 「」) câu then chốt trong script rồi giải thích. Quy tắc theo dạng:
   - 問題1 (hiểu vấn đề): nói rõ việc cần làm TRƯỚC / việc nhân vật phải làm, và vì sao các việc khác đã làm xong hoặc để sau.
   - 問題2 (nắm trọng điểm): nói rõ LÝ DO CHÍNH / điểm được hỏi, và vì sao các lý do khác bị loại.
   - 問題3, 5 (khái quát/tổng hợp): nêu ý chính hoặc lựa chọn cuối cùng của người nói.
   - 問題4 (đáp nhanh): giải thích sắc thái, ý định của câu nói đầu (nhờ vả, xin phép, than phiền, cảm ơn...) và vì sao câu đáp đúng phù hợp.
4. "traps_vi": một CHUỖI tiếng Việt, mỗi phương án sai một dòng (ngăn cách bằng ký tự \n), dạng "Phương án X: ..." nêu vì sao dễ nhầm (thông tin bị đổi ý, đã làm xong rồi, người khác làm, chưa chắc chắn, chỉ nhắc thoáng qua, từ gần âm/gần nghĩa...). Không viết dòng cho phương án đúng.
5. "vocab": 3–8 từ/cụm N2 đáng học xuất hiện trong script. Mỗi mục {"w": dạng gốc/từ điển, "r": cách đọc bằng kana (hiragana hoặc katakana, KHÔNG romaji, KHÔNG chữ Hán), "vi": nghĩa tiếng Việt ngắn}. Không chọn từ quá dễ (N5–N4).

QUY TẮC CHUNG:
- Phần tiếng Việt chỉ dùng tiếng Việt (có thể có tiếng Nhật trong 「」 khi trích dẫn); TUYỆT ĐỐI không chèn chữ Hán/chữ Trung Quốc vào câu tiếng Việt ngoài phần trích trong 「」.
- BẤT KỲ chữ Nhật nào xuất hiện trong phần tiếng Việt (trích dẫn, ví dụ, so sánh) PHẢI đặt trong 「」, kể cả trong "traps_vi" và "explain_vi". Không viết kana/kanji trần trong câu tiếng Việt.
- Chức danh dịch thống nhất: 部長 = "giám đốc bộ phận", 課長 = "trưởng phòng"; 先輩 = "đàn anh/chị (senpai)"; 先生 = "thầy/cô" hoặc "bác sĩ" tùy ngữ cảnh.
- Trong "vocab", "r" của từ katakana (チェック, アルバイト...) viết bằng KATAKANA, không đổi sang hiragana; từ có kanji/hiragana thì viết hiragana.
- Không bịa thông tin ngoài script.
- Giữ nguyên "id".

ĐỊNH DẠNG TRẢ VỀ (đúng schema, một mảng JSON theo thứ tự đầu vào):
[
  {"id": "...", "script_vi": ["...", "..."], "options_vi": ["...", "..."], "explain_vi": "...", "traps_vi": "Phương án 1: ...\nPhương án 3: ...", "vocab": [{"w": "締め切り", "r": "しめきり", "vi": "hạn chót"}]}
]
