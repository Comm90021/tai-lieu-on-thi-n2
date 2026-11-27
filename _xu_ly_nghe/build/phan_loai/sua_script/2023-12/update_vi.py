import json, io
path = r"d:\N2\_xu_ly_nghe\build\gemini\n2-2023-12.vi.json"
with io.open(path, encoding="utf-8") as f:
    data = json.load(f)
intro = ("Hai sinh viên đang nói chuyện sau khi nghe giải thích về chương trình đào tạo ngôn ngữ ở nước ngoài của trường. Trong kỳ nghỉ hè, mọi người tham gia cùng một chương trình, nhưng được chọn một trong bốn loại nơi lưu trú. "
 "Loại 1 là ký túc xá trong khuôn viên trường: phòng 4 người, bếp và vòi sen dùng chung, chi phí rẻ nhất trong bốn loại. "
 "Loại 2 là homestay ở nhà dân: có thể xa trường nhưng rất hợp để trải nghiệm đời sống và văn hóa, chi phí rẻ thứ hai sau ký túc xá. "
 "Loại 3 và 4 là căn hộ gần trường. Loại 3 là căn hộ một người có bồn tắm, toilet và vòi sen riêng; chi phí cao hơn các loại khác nhưng đảm bảo riêng tư. "
 "Loại 4 là căn hộ ở chung với sinh viên khác: bếp dùng chung nhưng phòng riêng, chi phí thấp hơn loại 3.")
body = [
 intro,
 "Biết làm sao đây… Sato, cậu định chọn loại nào?",
 "Tôi muốn ở nhà dân ở đó cho đáng, nhưng…",
 "Nghe có vẻ là trải nghiệm tốt đấy, nhưng nếu ở xa trường thì hơi vất vả.",
 "Chuyện đó thì không sao, nhưng lần này tôi sẽ chọn loại có chi phí thấp nhất.",
 "Vậy à. Tôi muốn ở gần trường, có phòng riêng để đảm bảo riêng tư. Chỉ cần có phòng một mình là được, nên bếp dùng chung cũng không sao, tôi sẽ chọn loại đó.",
]
vocab = [
 {"w": "海外語学研修", "r": "かいがいごがくけんしゅう", "vi": "chương trình đào tạo ngôn ngữ ở nước ngoài"},
 {"w": "宿泊施設", "r": "しゅくはくしせつ", "vi": "cơ sở lưu trú"},
 {"w": "一般家庭", "r": "いっぱんかてい", "vi": "nhà dân bình thường"},
 {"w": "共同", "r": "きょうどう", "vi": "dùng chung, chung"},
 {"w": "最適", "r": "さいてき", "vi": "phù hợp nhất, tối ưu"},
 {"w": "プライバシー", "r": "プライバシー", "vi": "sự riêng tư"},
]
ex1 = ("Đáp án đúng là phương án 1 (ký túc xá trong trường). Người đàn ông nói 「今回は宿泊費が一番抑えられるのにするよ」: anh ấy chọn loại có chi phí thấp nhất, tức loại 1 (「宿泊費は4つの中で最も安いです」). "
       "Anh ấy từng muốn ở homestay nhưng quyết định theo tiêu chí chi phí.")
tr1 = ("Phương án 2: Homestay là loại người đàn ông muốn ở về mặt trải nghiệm, nhưng anh ấy không chọn vì chi phí chỉ đứng thứ hai, không phải thấp nhất.\n"
       "Phương án 3: Căn hộ một người có riêng tư, là lựa chọn của cô gái chứ không phải của người đàn ông.\n"
       "Phương án 4: Căn hộ ở chung với bếp dùng chung, cô gái chọn loại này, không phải người đàn ông.")
ex2 = ("Đáp án đúng là phương án 4 (căn hộ ở chung, phòng đơn, bếp dùng chung). Người phụ nữ nói 「私は大学に近くて、あと自分の部屋がちゃんとあって、プライバシーが守られるのがいいな」 và 「部屋で一人になれればいいから、キッチンとかは共同っていうのにする」. "
       "Loại 4 đáp ứng đủ: gần trường, có phòng riêng, và chấp nhận bếp dùng chung.")
tr2 = ("Phương án 1: Ký túc xá có phòng 4 người nên không đảm bảo riêng tư, cô gái không chọn.\n"
       "Phương án 2: Homestay ở nhà dân có thể xa trường, trái với điều kiện 「大学に近くて」 của cô gái.\n"
       "Phương án 3: Căn hộ một người có riêng tư và gần trường, nhưng có bếp riêng và chi phí cao hơn; cô gái nói chấp nhận bếp dùng chung nên không chọn loại này.")
def mk(q, ex, tr):
    return {"script_vi": body + [q], "explain_vi": ex, "traps_vi": tr, "vocab": vocab}
data["n2-2023-12-m5-2-1"].update(mk("Người đàn ông nói muốn chọn loại nào?", ex1, tr1)) if False else None
old1 = data.get("n2-2023-12-m5-2-1", {})
old2 = data.get("n2-2023-12-m5-2-2", {})
data["n2-2023-12-m5-2-1"] = dict(old1, **mk("Nam sinh viên nói muốn chọn loại nào?", ex1, tr1))
data["n2-2023-12-m5-2-2"] = dict(old2, **mk("Nữ sinh viên nói muốn chọn loại nào?", ex2, tr2))
with io.open(path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print("ok")
