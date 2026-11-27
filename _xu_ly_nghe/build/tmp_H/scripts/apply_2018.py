import json, copy
p = r"d:\N2\_xu_ly_nghe\build\items\n2-2018-12.json"
d = json.load(open(p, encoding="utf-8-sig"))
m5 = [m for m in d["mondai"] if m.get("n") == 5][0]
idx = [i for i, it in enumerate(m5["items"]) if it["id"] == "n2-2018-12-m5-3"]
assert len(idx) == 1
i = idx[0]
it1 = m5["items"][i]
assert it1["no"] == "3" and it1["answer"] == 2
# 質問1 keeps the existing data, renamed to sub-item 3-1
it1["id"] = "n2-2018-12-m5-3-1"
it1["no"] = "3-1"
# 質問2 cloned from 質問1 (same audio, same dialogue), question and answer changed
it2 = copy.deepcopy(it1)
it2["id"] = "n2-2018-12-m5-3-2"
it2["no"] = "3-2"
it2["question_ja"] = "女の生徒はどの先輩の話を聞きに行きますか。"
it2["answer"] = 4
assert [o["text"] for o in it2["options"]] == ["石川悟先輩", "林先輩", "西田先輩", "山内先輩"]
qs = [k for k, s in enumerate(it2["script"]) if s["ja"] == "男の生徒はどの先輩の話を聞きに行きますか。"]
assert len(qs) == 1
it2["script"][qs[0]]["ja"] = "女の生徒はどの先輩の話を聞きに行きますか。"
m5["items"].insert(i + 1, it2)
json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
print("ok", [(x["id"], x["no"], x["answer"], x["dur"], x["answer_gap"]) for x in m5["items"]])
