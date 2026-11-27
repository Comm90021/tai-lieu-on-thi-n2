import json, glob, re, collections
K = r"[ァ-ヴー]"
pats = {
 "kata_一": K + "一|一" + K,
 "kata_力": K + "力|力" + K,
 "kata_口": K + "口|口" + K,
 "kata_夕": K + "夕|夕" + K,
 "kata_二": K + "二|二" + K,
 "kata_ニ_kanji": r"[一-龥]ニ[一-龥]",
 "hira_ロ_カ_タ": r"[ぁ-ん][ロカタ][ぁ-ん]",
 "kanji_ー": r"[一-龥]ー[一-龥]",
 "mid·": r"·",
 "space_cjk": r"[぀-ヿ一-龥] [぀-ヿ一-龥]",
 "small_kana_よ": r"しよう|でしよ|ましよ",
 "人れ": "人れ", "ご部合": "ご部合", "入っし": "入っし",
 "ASCII_paren": r"\(注\d\)",
}
cnt = collections.Counter(); ex = collections.defaultdict(list)
def scan(f, where, t):
    if not isinstance(t, str): return
    for k, p in pats.items():
        for m in re.finditer(p, t):
            cnt[k] += 1
            if len(ex[k]) < 14: ex[k].append((f[-15:-5], where, t[max(0, m.start()-8):m.end()+8].replace("\n", "/")))
for f in sorted(glob.glob(r"d:\N2\_xu_ly_v2\build\final\*.json")):
    d = json.load(open(f, encoding="utf-8-sig"))
    for s in d["sections"]:
        for mo in s["mondai"]:
            scan(f, "instr", mo["instr"]); scan(f, "ja", mo["ja"])
            for q in mo["qs"]:
                scan(f, "q%s" % q["no"], q["cau_hoi"]); scan(f, "q%s.dung" % q["no"], q.get("cau_dung")); scan(f, "q%s.can" % q["no"], q.get("can_cu"))
                for o in q["phuong_an"]: scan(f, "q%s.opt" % q["no"], o["text"])
    for pid, p in d["passages"].items(): scan(f, "p" + pid, p["ja"])
print(cnt)
for k, v in ex.items():
    print("##", k)
    for e in v: print("  ", e)
