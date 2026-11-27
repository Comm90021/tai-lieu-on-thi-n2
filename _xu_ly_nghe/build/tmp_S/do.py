import json,sys
sys.path.insert(0,r"d:\N2\_xu_ly_nghe\scripts")
B=r"d:\N2\_xu_ly_nghe\build"
def L(p): return json.load(open(p,encoding="utf8"))
def S(p,d): json.dump(d,open(p,"w",encoding="utf8"),ensure_ascii=False,indent=2)
sc=[("ナ","留学生が授業について先生に相談しています。"),
("男","先生、日本の文化や社会の授業を一つ取らなくちゃいけないんですが、よく分からなくて、ただ、あのう、日本語読むのが苦手で、読んだり書いたりが多い授業が、ちょっと…、あ、それから、木曜日はほかの授業がたくさんあって、だめなんですけど。"),
("女","ええと、まず文学、月曜ですね。うーん、毎回小説とか作品を読んでくるのが宿題ですね。それから、火曜日に音楽、日本の楽器を教わる授業で、人気ありますよ。あ、これは希望者が多くて、もう締め切ったって言ってた。"),
("男","そうですか。"),
("女","それから、教育、水曜日ですね。小学校の見学をしたりします。あと、自分の国の教育についても発表します。"),
("男","レポートですか。"),
("女","ううん、発表、一回だけですよ。あと、経営、工場見学に何回か行きますよ。ああ、これは木曜日ですね。"),
("ナ","学生はどの授業を取りますか。"),
("ナ","1. 文学"),("ナ","2. 音楽"),("ナ","3. 教育"),("ナ","4. 経営")]
opts=["文学","音楽","教育","経営"]
item={"id":"n2-2012-07-m5-1","no":"1","audio":"audio/2012-07/m5-1.mp3","dur":0,"answer_gap":0,
"question_ja":"学生はどの授業を取りますか。",
"options":[{"so":i+1,"text":t,"vi":"","img":None} for i,t in enumerate(opts)],
"answer":3,"script":[{"sp":a,"ja":b,"vi":""} for a,b in sc],"explain_vi":"","traps_vi":"","vocab":[]}
p=B+r"\items\n2-2012-07.json";d=L(p)
m=d["mondai"][4];assert m["n"]==5 and m["items"][0]["no"]=="2"
m["items"].insert(0,item);S(p,d)
p=B+r"\2012-07\audit.json";d=L(p);d["counts"]["5"]=4;S(p,d)
p=B+r"\2012-07\segments.json";d=L(p)
segs=d if isinstance(d,list) else d.get("segments",d)
i=[k for k,s in enumerate(segs) if s["file"]=="m5-intro.mp3"][0];s=segs[i]
segs.insert(i+1,{"file":"m5-1.mp3","start":s["start"],"end":s["end"],"dur":s["dur"],"answer_gap":0,"confidence":0.1});S(p,d)
vi={"script_vi":["Một du học sinh đang trao đổi với giáo viên về các môn học.",
"Thưa thầy/cô, em phải chọn một môn về văn hóa hoặc xã hội Nhật Bản nhưng em chưa hiểu rõ lắm. Chỉ là, em đọc tiếng Nhật còn kém nên những môn phải đọc và viết nhiều thì hơi... À, với lại thứ Năm em có nhiều môn khác nên không được ạ.",
"Để xem nào, trước hết là môn văn học, vào thứ Hai. Ừm, mỗi buổi bài tập là phải đọc tiểu thuyết, tác phẩm mang đến. Tiếp theo là môn âm nhạc vào thứ Ba, học về nhạc cụ Nhật Bản, rất được ưa chuộng. À, môn này nhiều người đăng ký nên nghe nói đã hết hạn nhận rồi.",
"Vậy ạ.",
"Tiếp theo là môn giáo dục, vào thứ Tư. Sẽ có đi tham quan trường tiểu học. Ngoài ra còn phải trình bày về nền giáo dục của nước mình.",
"Là báo cáo viết ạ?",
"Không, là thuyết trình, chỉ một lần thôi. Còn môn kinh doanh thì có đi tham quan nhà máy vài lần. À, môn này là thứ Năm nhỉ.",
"Học sinh sẽ chọn môn nào?",
"1. Văn học","2. Âm nhạc","3. Giáo dục","4. Kinh doanh"],
"options_vi":["Văn học","Âm nhạc","Giáo dục","Kinh doanh"],
"explain_vi":"Đáp án đúng là phương án số 3. Nam sinh nói mình đọc kém, không muốn môn đọc viết nhiều, và thứ Năm không học được. Văn học phải đọc tiểu thuyết mỗi buổi, âm nhạc đã hết hạn đăng ký, kinh doanh học vào thứ Năm nên đều bị loại. Còn môn giáo dục chỉ có tham quan trường học và 「発表、一回だけですよ」, nghĩa là thuyết trình một lần, ít đọc viết, lại học thứ Tư nên phù hợp với mọi điều kiện.",
"traps_vi":"Phương án 1: Môn văn học mỗi buổi phải đọc tiểu thuyết, trái với điều bạn ấy kém đọc tiếng Nhật.\nPhương án 2: Môn âm nhạc được ưa chuộng nhưng 「もう締め切った」, đã hết hạn đăng ký.\nPhương án 4: Môn kinh doanh học vào thứ Năm, mà thứ Năm bạn ấy đã kín lịch.",
"vocab":[{"w":"苦手","r":"にがて","vi":"kém, không giỏi"},{"w":"宿題","r":"しゅくだい","vi":"bài tập về nhà"},{"w":"希望者","r":"きぼうしゃ","vi":"người có nguyện vọng đăng ký"},{"w":"締め切る","r":"しめきる","vi":"chốt, hết hạn nhận"},{"w":"見学","r":"けんがく","vi":"tham quan học tập"},{"w":"発表","r":"はっぴょう","vi":"thuyết trình, công bố"},{"w":"経営","r":"けいえい","vi":"kinh doanh, quản lý"}]}
import gemini_nghe as g
r,errs=g.check_item(item,vi);print("check",r is not None,errs)
assert r is not None
k="n2-2012-07-m5-1"
for p in (B+r"\gemini\n2-2012-07\m5.json",B+r"\gemini\n2-2012-07.vi.json"):
    d=L(p);d[k]=vi;S(p,d)
for p in (B+r"\items\n2-2012-07.json",B+r"\2012-07\audit.json",B+r"\2012-07\segments.json",B+r"\gemini\n2-2012-07\m5.json",B+r"\gemini\n2-2012-07.vi.json"): L(p)
print("ok")
