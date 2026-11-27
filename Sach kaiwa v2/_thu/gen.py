import json
ht=[]
names=["リン","佐藤"]
for i in range(12):
    ht.append({"nguoi":names[i%2],"ja":"あ、佐藤くん。おはよう。今日は早いね。","kana":"あ、さとうくん。おはよう。きょうははやいね。","vi":"Ơ, Sato. Chào buổi sáng. Hôm nay đến sớm nhỉ.","ghi_chu":"Thân mật." if i==0 else ""})
bt=[{"y":"Chào bạn","sgk":"おはようございます。","tu_nhien":"おはよ。","kheo":"おっ、早起きだね。","vi_sgk":"Chào buổi sáng.","vi_tu_nhien":"Chào.","vi_kheo":"Ồ, dậy sớm nhỉ.","giai_thich":"Khác nhau ở độ thân."} for _ in range(3)]
d={"id":"01","phan":1,"tieu_de":"Chào hỏi không sách vở","tieu_de_ja":"あいさつ","muc_tieu":"Nói được lời chào tự nhiên.","canh":"Hành lang trường.","nhan_vat":[{"ten":"リン","ten_vi":"Linh","vai":"du học sinh","gioi":"nu"},{"ten":"佐藤","ten_vi":"Sato","vai":"bạn cùng lớp","gioi":"nam"}],
"hoi_thoai":ht,"ba_tang":bt,"mau_cau":[{"mau":"〜てる","nghia":"đang","dung_khi":"nói thân","vi_du":"何してる？","vi_du_vi":"Đang làm gì?"}]*5,
"tu_vung":[{"tu":"早い","doc":"はやい","nghia":"sớm"}]*8,"chuyen_thu_vi":{"tieu_de":"おはよ","noi_dung":"Nội dung thử."},
"shadowing":{"luot":[1,2,3],"meo":"Nuốt âm."},"tu_dap":[{"tinh_huong":"Bạn gặp thầy","loi_doi_phuong":"おはよう。","goi_y":"おはようございます。","goi_y_vi":"Chào thầy."}]*3}
json.dump(d,open(r"d:\N2\Sach kaiwa v2\_thu\bai\01.json","w",encoding="utf-8"),ensure_ascii=False)
