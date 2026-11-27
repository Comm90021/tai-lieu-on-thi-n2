Bạn là giáo viên tiếng Nhật người Việt, chuyên luyện nghe JLPT N2. Nhiệm vụ: dịch và giải thích các câu nghe bên dưới cho học viên Việt Nam đang ôn N2, nghe còn yếu.
KHÔNG dùng bất kỳ công cụ nào (không đọc/ghi file, không chạy lệnh). Chỉ trả về MỘT khối JSON hợp lệ, không lời dẫn, không giải thích ngoài JSON.

DẠNG BÀI: 問題3 概要理解 (Hiểu khái quát)
問題3 概要理解: nghe cả đoạn rồi nêu ý chính.

DỮ LIỆU ĐẦU VÀO (JSON, mỗi phần tử là một câu nghe):
- id: mã câu (giữ nguyên trong kết quả)
- question: câu hỏi (có thể rỗng)
- options: danh sách phương án (theo thứ tự 1, 2, 3...)
- answer: số thứ tự phương án ĐÚNG (bắt đầu từ 1)
- script: các dòng hội thoại, mỗi dòng [người nói, câu tiếng Nhật]; ナ = người dẫn

[{"id":"n2-2025-12-m3-1","question":"男の人は何について話していますか。","options":["性格に合わせた片付け方。","片付けを苦手に感じる理由。","片付けの効果。","短い時間でうまく片付ける方法。"],"answer":3,"script":[["ナ","ラジオで男の人が話しています。"],["男","部屋を片付けるのが苦手だ、つい後回しにしてしまうという人は多いですよね。私もそうです。でも、部屋を整えるとすっきりして気持ちを切り替えられることありますよね。また、物を整理しておくと仕事や勉強により集中できて時間の無駄が減ります。それに必要な物が見つからず、同じ物をまた買ってしまうなんてこともなくなります。片付け一つで自分の気持ちや仕事の能力などが変わるんですね。"],["ナ","男の人は何について話していますか。"]]},{"id":"n2-2025-12-m3-2","question":"男の人は自分が受けた研修についてどう言っていますか。","options":["前半も後半も満足した。","前半も後半も期待外れだった。","前半は満足したが、後半は期待外れだった。","前半は期待外れだったが、後半は満足した。"],"answer":4,"script":[["ナ","会社で女の人と男の人が研修について話しています。"],["女","昨日のリーダー研修、どうでしたか。"],["男","前半が講義で後半がグループワークでした。講義は一般的な内容でしたね。講義の最後に具体的な例の紹介があると聞いて楽しみにしていたんですが、時間の関係でだいぶ削られたんですよ。後半はグループに分かれていろいろな所属の人と意見交換をしたんですけど、活発な話し合いができていろいろな気づきがありました。参加したかいがあったと思います。"],["ナ","男の人は自分が受けた研修についてどう言っていますか。"]]},{"id":"n2-2025-12-m3-3","question":"専門家は何について話していますか。","options":["親と子供が共に学ぶ必要性。","親が子供を褒めるタイミング。","親が子供を叱ることのデメリット。","親が子供を注意する時、気をつけること。"],"answer":4,"script":[["ナ","市民講座で専門家が話しています。"],["女","小学生のお子さんを持つ方から、「ゲームする前に宿題しなさい」「ちゃんと勉強しなさい」と注意するものの、子供がなかなか動かないと相談を受けることがあります。注意する時はできている所も伝えて、できない所に目を向けさせるといいでしょう。例えば勉強についての取り組みに注目して、「ちゃんと宿題やってたから、ここはできるようになったね。次はここ頑張ろうね」という具合です。注意する際に本人の頑張りを認めることで、子供が肯定感を持つことができ、徐々に行動するようになりますよ。"],["ナ","専門家は何について話していますか。"]]},{"id":"n2-2025-12-m3-4","question":"女の人は何について話していますか。","options":["液体石けんが選ばれる理由","人気のある石けんの種類。","固形石けんのいいところ。","目的に合わせた石けんの選び方。"],"answer":3,"script":[["ナ","ラジオで女の人が話しています。"],["女","石けんには液体石けんや固形石けん、泡タイプなどがありますよね。皆さんはどんな石けんを使ってますか。私は以前は液体石けんを使っていたんですが、最近は固形のものを使ってます。四角や丸、動物の形など様々な形や色があって見た目も楽しめます。固形石けんは純石けん分という成分が多く含まれていて、洗浄力が高いそうです。それにプラスチックの容器が要らないので、環境にも優しいですよね。"],["ナ","女の人は何について話していますか。"]]},{"id":"n2-2025-12-m3-5","question":"農家の男の人は何について話していますか。","options":["農業を長く続けることの大切さ。","農業体験会を行う目的。","美味しい野菜を作る努力。","田舎に住むことのメリット。"],"answer":2,"script":[["ナ","テレビでアナウンサーの女の人と農家の男の人が話しています。"],["女","山本さんは桜村で10年前に農業を始められ、今は農業体験会も行っていて人気があると伺っています。"],["男","はい。主にお子さんがいるご家族や街に住む若い方が参加されて、「畑仕事が楽しかった」「農家の仕事を知ることができた」という感想をいただいています。私もそういった気持ちを経験していただきたいと思って始めたので嬉しいです。"],["女","そうですか。"],["男","私も以前農業体験会に参加したことがあって、その体験が今につながっているんです。まずは気軽に参加していただいて、この田舎で土や野菜に触れて自然の力を感じてもらいたいと思っています。"],["女","そうなんですね。先ほどいただいた野菜のお料理もとても美味しかったです。"],["男","ありがとうございます。ここでの体験が農業を知る入り口になればいいなと思います。"],["ナ","農家の男の人は何について話していますか。"]]}]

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
