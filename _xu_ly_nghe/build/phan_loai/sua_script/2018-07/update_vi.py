import json, io
path = r"d:\N2\_xu_ly_nghe\build\gemini\n2-2018-07.vi.json"
with io.open(path, encoding="utf-8") as f:
    data = json.load(f)
common = [
 "Trên đài phát thanh, một người đàn ông đang nói chuyện.",
 "Tại Công viên Midori, hướng tới một công viên sạch đẹp và dễ chịu, chúng tôi tuyển các tình nguyện viên thực hiện nhiều công việc khác nhau. Tùy theo nội dung công việc mà chia thành bốn nhóm. Nhóm 1 chăm sóc bồn hoa, chủ yếu là gieo hạt và nhổ cỏ. Nhóm 2 chăm sóc cây: làm và lắp bảng tên cây, người có kinh nghiệm còn được nhờ cắt cành. Nhóm 3 chủ yếu là nhặt rác và dọn vệ sinh như quét lá rụng trong công viên. Nhóm 4 hỗ trợ lớp trải nghiệm thiên nhiên dành cho học sinh tiểu học, làm trợ lý cho buổi quan sát thiên nhiên và làm đồ thủ công nhỏ. Chi tiết ngày giờ hoạt động của từng nhóm xin xem trên trang chủ.",
 "Công viên này lúc nào cũng đẹp là nhờ các tình nguyện viên nhỉ. Chúng mình cũng thử làm xem sao?",
 "Ừ, được đấy.",
 "Tôi thích trẻ con nên muốn tham gia lớp trải nghiệm thiên nhiên, nhưng tôi kém làm đồ thủ công. Masao khéo tay, giỏi làm thủ công chứ?",
 "Tự làm thì tôi thích, nhưng dạy trẻ con thì hơi ngại. Thay vào đó, hôm trước xem truyền hình thấy phim tài liệu về thợ cây cảnh, tôi thấy thú vị. Tên các loại cây cũng dễ nhớ nên tôi muốn chọn nhóm đó.",
 "Tôi vẫn luôn ngắm bồn hoa xinh đẹp đó, muốn góp sức bằng cách nào đó. Vậy chọn nhóm đó đi.",
 "Ừ, được đấy. Dọn dẹp thì cậu lại không giỏi nhỉ.",
 "Ơ, tệ quá đi~.",
]
def mk(q, ex, traps, vocab):
    return {
     "script_vi": common[:1] + [common[1]] + common[2:9] + [q],
     "explain_vi": ex, "traps_vi": traps, "vocab": vocab}
vocab_common = [
 {"w": "作業", "r": "さぎょう", "vi": "công việc, thao tác"},
 {"w": "ボランティア", "r": "ボランティア", "vi": "tình nguyện viên"},
 {"w": "募集", "r": "ぼしゅう", "vi": "tuyển dụng, chiêu mộ"},
 {"w": "植木職人", "r": "うえきしょくにん", "vi": "thợ chăm sóc cây cảnh"},
 {"w": "器用", "r": "きよう", "vi": "khéo tay"},
 {"w": "苦手", "r": "にがて", "vi": "kém, không giỏi"},
]
ex1 = ("Đáp án đúng là phương án 2. Người đàn ông nói rằng anh ấy thích tự mình làm việc nhưng ngại làm với trẻ con, tức là loại nhóm 4 (「子供相手はちょっとな」). "
       "Anh ấy bị ấn tượng bởi bộ phim tài liệu về thợ cây cảnh và nói 「名前とかも覚えられるし、そのグループがいいな」, nên chọn nhóm liên quan đến cây, tức nhóm 2 (「グループ2は木の手入れをします」). "
       "Nhóm 2 gồm làm bảng tên cây và cắt cành, phù hợp với lựa chọn của anh ấy.")
tr1 = ("Phương án 1: Nhóm 1 chăm sóc bồn hoa, gieo hạt, nhổ cỏ. Đây là nhóm người phụ nữ muốn chọn, không phải người đàn ông.\n"
       "Phương án 3: Nhóm 3 nhặt rác và quét lá rụng. Người đàn ông nói 「掃除は苦手だよね」, nên không chọn nhóm này.\n"
       "Phương án 4: Nhóm 4 là hỗ trợ lớp trải nghiệm thiên nhiên cho trẻ em. Người đàn ông nói 「子供相手はちょっとな」, nên loại nhóm này.")
ex2 = ("Đáp án đúng là phương án 1. Người phụ nữ nói 「私はいつも見てるあのきれいな花壇に何かのかたちで関わりたいな。それにしよう」: cô ấy muốn góp sức vào bồn hoa đẹp mà cô thường ngắm, tức là nhóm 1 (「グループ1は花壇の手入れをします」). "
       "Vì vậy lựa chọn của người phụ nữ là nhóm 1.")
tr2 = ("Phương án 2: Nhóm 2 chăm sóc cây là lựa chọn của người đàn ông, không phải người phụ nữ.\n"
       "Phương án 3: Nhóm 3 dọn vệ sinh và nhặt rác. Người phụ nữ không chọn nhóm này, và người đàn ông nói cô ấy không giỏi dọn dẹp.\n"
       "Phương án 4: Nhóm 4 hỗ trợ lớp thiên nhiên cho trẻ em. Người phụ nữ muốn tham gia lớp này nhưng nói 「工作苦手なんだよね」 nên không chọn nhóm 4.")
data["n2-2018-07-m5-3-1"] = mk("Người đàn ông nói muốn làm tình nguyện ở nhóm nào?", ex1, tr1, vocab_common)
data["n2-2018-07-m5-3-2"] = mk("Người phụ nữ nói muốn làm tình nguyện ở nhóm nào?", ex2, tr2, vocab_common)
with io.open(path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print("ok")
