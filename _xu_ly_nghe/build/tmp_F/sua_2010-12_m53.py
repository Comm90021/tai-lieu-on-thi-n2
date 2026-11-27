# Khôi phục script 2010-12 m5-3-1/m5-3-2 (phiên Codex F ghi nhầm thành "?" do mã hóa stdin).
# Chép tay từ ảnh build\tmp_F\2010-12-script-11.png (Opus, 25/11/2026). Ghi cả items lẫn overrides.json.
import json

LINES = [
    ("ナ", "公園でアナウンスをしています。"),
    ("男", "本日はご来場ありがとうございます。この公園には大きな広場が四つあり、それぞれにお楽しみいただけます。"
           "花の広場は桜の木が多い場所で、今ちょうど一面ピンク色に染まっています。ベンチやテーブルも多く、ピクニックにも最適です。"
           "紅葉広場には木がたくさんあり、秋になると紅葉がとてもきれいです。また、大きな池があり、この時期池に映る木々の緑がお楽しみいただけます。"
           "緑の広場では、馬に乗れるコーナーや小さな動物と触れ合えるコーナーなどがあります。"
           "青空広場にはバーベキューが楽しめる設備があります。おなかがいっぱいになったら、芝生の上でのんびり寝転がってみてはいかがでしょうか。"),
    ("女", "どこに行く？バーベキューも楽しそうだけど、今日はお弁当持ってきたから、ベンチとテーブルがあると食べるのにはいいけど。ちょっと人が多そうだね。"),
    ("男", "そうだね。お弁当はベンチがなくても、どこでも食べられるよ。それより僕は馬に乗りたいなあ。"),
    ("女", "うん、いいね。でも、それは食べてからにしようよ。"),
    ("男", "じゃあ、そうしよう。"),
    ("女", "ねえ、お昼は池を眺めながらっていうのはどう？"),
    ("男", "うん、いいね。じゃあ、行こう。"),
]
Q = {"n2-2010-12-m5-3-1": "二人はどこで昼ご飯を食べますか。",
     "n2-2010-12-m5-3-2": "二人はお昼を食べた後、どこへ行きますか。"}


def script(iid):
    return [{"sp": sp, "ja": ja, "vi": ""} for sp, ja in LINES] + [{"sp": "ナ", "ja": Q[iid], "vi": ""}]


IP = r"d:\N2\_xu_ly_nghe\build\items\n2-2010-12.json"
OP = r"d:\N2\_xu_ly_nghe\build\2010-12\overrides.json"
d = json.load(open(IP, encoding="utf-8"))
n = 0
for md in d["mondai"]:
    for it in md["items"]:
        if it["id"] in Q:
            it["script"] = script(it["id"])
            it["question_ja"] = Q[it["id"]]
            it.pop("ocr_loi", None)
            n += 1
json.dump(d, open(IP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = json.load(open(OP, encoding="utf-8"))
for iid in Q:
    o[iid]["script"] = [{"sp": x["sp"], "ja": x["ja"]} for x in script(iid)]
    o[iid]["note"] += " | script chép lại từ ảnh tr.11 (bản F bị '?')"
json.dump(o, open(OP, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("da sua", n, "item")
