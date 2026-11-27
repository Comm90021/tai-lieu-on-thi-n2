import sys, json, copy
p = r"d:\N2\_xu_ly_nghe\build\items\n2-2011-12.json"
sp_path = r"d:\N2\_xu_ly_nghe\build\2011-12\segments.json"
d = json.load(open(p, encoding="utf-8-sig"))
m4 = [m for m in d["mondai"] if m.get("n") == 4][0]
idx = [i for i, it in enumerate(m4["items"]) if it["id"] == "n2-2011-12-m4-6"][0]
it6 = m4["items"][idx]
assert it6["no"] == "6"

# --- repair corrupted m4-6 text (was "?" in file); source: PDF script p.9 ---
it6["options"][0]["text"] = "こちらこそ、ありがとうございます。"
it6["options"][1]["text"] = "はい、そのようにいたします。"
it6["options"][2]["text"] = "早速ご検討ください。"
it6["script"] = [
    {"sp": "ナ", "ja": "申し訳ございませんが、今週中にお返事をいただけるとありがたいんですが。", "vi": ""},
    {"sp": "ナ", "ja": "1. こちらこそ、ありがとうございます。", "vi": ""},
    {"sp": "ナ", "ja": "2. はい、そのようにいたします。", "vi": ""},
    {"sp": "ナ", "ja": "3. 早速ご検討ください。", "vi": ""},
]
# --- new durations for m4-6 (34.850 s) ---
it6["dur"] = 34.85
it6["answer_gap"] = 8.164

# --- new item m4-7 cloned from m4-6 structure ---
it7 = copy.deepcopy(it6)
it7["id"] = "n2-2011-12-m4-7"
it7["no"] = "7"
it7["audio"] = "audio/2011-12/m4-7.mp3"
it7["dur"] = 33.346
it7["answer_gap"] = 8.239
it7["question_ja"] = "アルバイトさえなければ、今日のコンサート、行くんだけどなあ。"
it7["options"] = [
    {"so": 1, "text": "えっ、アルバイトなくなったの。", "vi": "", "img": None},
    {"so": 2, "text": "うん、たのしみだね。", "vi": "", "img": None},
    {"so": 3, "text": "そうか、次は行けるといいね。", "vi": "", "img": None},
]
it7["answer"] = 3
it7["script"] = [
    {"sp": "ナ", "ja": "アルバイトさえなければ、今日のコンサート、行くんだけどなあ。", "vi": ""},
    {"sp": "ナ", "ja": "1. えっ、アルバイトなくなったの。", "vi": ""},
    {"sp": "ナ", "ja": "2. うん、たのしみだね。", "vi": ""},
    {"sp": "ナ", "ja": "3. そうか、次は行けるといいね。", "vi": ""},
]
it7["explain_vi"] = ""
it7["traps_vi"] = ""
it7["vocab"] = []
m4["items"].insert(idx + 1, it7)

json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)

# --- segments.json ---
s = json.load(open(sp_path, encoding="utf-8-sig"))
segs = s["segments"]
i6 = [i for i, x in enumerate(segs) if x["file"] == "m4-6.mp3"][0]
old6 = segs[i6]
start6 = old6["start"]
new_end6 = round(start6 + 34.85, 3)
segs[i6]["end"] = new_end6
segs[i6]["dur"] = 34.85
segs[i6]["answer_gap"] = 8.164
seg7 = {
    "file": "m4-7.mp3",
    "start": new_end6,
    "end": old6["end"],
    "dur": round(old6["end"] - new_end6, 3),
    "answer_gap": 8.239,
    "confidence": old6.get("confidence"),
}
segs.insert(i6 + 1, seg7)
json.dump(s, open(sp_path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
print("ok", seg7)
