"""Tạo dữ liệu giả: build/mock/*.json + audio WAV giả vào Luyen nghe N2/audio/mock/."""
import json, math, os, random, wave, struct

MOCK = r"d:\N2\_xu_ly_nghe\build\mock"
AUD = r"d:\N2\Luyen nghe N2\audio\mock"
os.makedirs(AUD, exist_ok=True)
SR = 8000


def wav(path, beep_s, gap_s, freq):
    n = int(SR * (beep_s + gap_s))
    nb = int(SR * beep_s)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        fr = bytearray()
        for i in range(n):
            v = 0
            if i < nb:
                # bíp 0.25s mỗi 1s, nhỏ
                ph = (i / SR) % 1.0
                if ph < 0.25:
                    v = int(2500 * math.sin(2 * math.pi * freq * i / SR))
            fr += struct.pack("<h", v)
        w.writeframes(bytes(fr))
    return beep_s + gap_s


KINDS = {1: ("課題理解", "Hiểu vấn đề"), 2: ("ポイント理解", "Hiểu điểm chính"), 3: ("概要理解", "Hiểu khái quát"),
         4: ("即時応答", "Đáp nhanh"), 5: ("統合理解", "Hiểu tổng hợp")}
COUNTS = {1: 5, 2: 5, 3: 5, 4: 12, 5: 4}
INSTR = {1: "問題1では、まず質問を聞いてください。それから話を聞いて、問題用紙の1から4の中から、最もよいものを一つ選んでください。",
         2: "問題2では、まず質問を聞いてください。その後、問題用紙のせんたくしを読んでください。読む時間があります。それから話を聞いて、最もよいものを一つ選んでください。",
         3: "問題3では、問題用紙に何も印刷されていません。この問題は、全体としてどんな内容かを聞く問題です。話の前に質問はありません。",
         4: "問題4では、問題用紙に何も印刷されていません。まず文を聞いてください。それから、それに対する返事を聞いて、1から3の中から、最もよいものを一つ選んでください。",
         5: "問題5では、長めの話を聞きます。この問題には練習はありません。メモを取ってもかまいません。"}

M1 = [
    ("会社で男の人と女の人が話しています。男の人はこのあと何をしなければなりませんか。", "女", "男",
     ["資料を印刷する", "会議室を予約する", "部長にメールを送る", "お客さんに電話する"], 2),
    ("大学で女の人と男の人が話しています。女の人はまず何をしますか。", "男", "女",
     ["図書館で本を借りる", "先生に相談する", "レポートを提出する", "アンケートを作る"], 1),
    ("店で店長と店員が話しています。店員は明日何をしますか。", "女", "男",
     ["棚を整理する", "商品を注文する", "ポスターを貼る", "レジを閉める"], 3),
    ("旅行会社で男の人と女の人が話しています。女の人は何を決めなければなりませんか。", "男", "女",
     ["ホテルの場所", "出発の日", "飛行機の座席", "旅行の予算"], 2),
    ("家で夫と妻が話しています。夫はこのあとまず何をしますか。", "女", "男",
     ["洗濯をする", "買い物に行く", "部屋を掃除する", "子どもを迎えに行く"], 4),
]
M2 = [
    ("会社で男の人と女の人が話しています。男の人が遅れた理由は何ですか。", ["電車が止まったから", "寝坊したから", "道に迷ったから", "忘れ物を取りに帰ったから"], 1),
    ("大学で女の人と男の人が話しています。女の人がこの授業を選んだ理由は何ですか。", ["先生が有名だから", "単位が取りやすいから", "友達に勧められたから", "仕事に役立つから"], 4),
    ("店で男の人と女の人が話しています。男の人が商品を返したい理由は何ですか。", ["サイズが合わないから", "色が違うから", "壊れていたから", "安く買えたから"], 3),
    ("病院で医者と女の人が話しています。女の人が一番気をつけることは何ですか。", ["食事の時間", "運動の量", "睡眠時間", "薬の量"], 1),
    ("会社で男の人と女の人が話しています。企画が通らなかった一番の理由は何ですか。", ["費用が高い", "期間が短い", "内容が古い", "担当者が足りない"], 2),
]
M3 = [
    ("ラジオで女の人が話しています。", "この話の内容は何ですか。", ["健康的な朝食の大切さ", "朝の運動の方法", "朝早く起きる習慣", "朝食を作る時間"], 1),
    ("大学で先生が話しています。", "先生は主に何について話していますか。", ["言葉の歴史", "方言の特徴", "外来語の増え方", "敬語の使い方"], 3),
    ("会社で男の人が話しています。", "男の人は何について話していますか。", ["新しい制度の説明", "来月の予定", "先月の売り上げ", "社員旅行の案内"], 1),
    ("テレビで女の人が話しています。", "この人が伝えたいことは何ですか。", ["節電の工夫", "ごみの出し方", "水の大切さ", "リサイクルの歴史"], 2),
    ("講演会で男の人が話しています。", "この人が一番言いたいことは何ですか。", ["失敗から学ぶこと", "毎日続けること", "人を信じること", "目標を決めること"], 1),
]
M4 = [
    ("すみません、この資料、コピーしておいていただけますか。", ["はい、すぐにやります。", "いいえ、コピーしました。", "資料はありません。"], 1),
    ("田中さん、今日の会議、出られそうですか。", ["ええ、なんとか調整できました。", "会議は終わりました。", "田中さんは出ません。"], 1),
    ("この荷物、どこに置けばいいでしょうか。", ["そちらの棚にお願いします。", "荷物は重いですね。", "置いてありました。"], 1),
    ("明日の試験、緊張しませんか。", ["試験は難しいです。", "それが、ちょっと。", "昨日終わりました。"], 2),
    ("もう少し安くなりませんか。", ["申し訳ありません、これ以上は難しいです。", "とても安いですね。", "安くなりました。"], 1),
    ("先生、レポートの締め切りを延ばしていただけませんか。", ["では、金曜日までにしましょう。", "締め切りは楽しいです。", "延びませんでした。"], 1),
    ("課長、お先に失礼します。", ["お疲れさま。気をつけて。", "先に来ましたね。", "失礼しました。"], 1),
    ("この道、まっすぐ行けば駅に着きますか。", ["ええ、五分ほどです。", "駅はきれいです。", "道が狭いですか。"], 1),
    ("昨日の映画、どうでしたか。", ["思ったよりおもしろかったです。", "映画館は大きいです。", "昨日は雨でした。"], 1),
    ("手伝おうか。", ["ありがとう、助かる。", "手伝わなかったよ。", "いいえ、知りません。"], 1),
    ("お待たせして申し訳ありません。", ["いえ、私も今来たところです。", "待っていません、ありがとう。", "申し訳ありませんでした。"], 1),
    ("そのかばん、素敵ですね。", ["ありがとうございます。", "かばんは持っていません。", "素敵ではありません。"], 1),
]
M5 = [
    ("1", "会社で三人の社員が話しています。", "新しい社員研修について、三人の意見はどうなりましたか。", ["オンライン研修にする", "会場で集まって行う", "二つを組み合わせる", "今年は行わない"], 3),
    ("2", "家族三人が話しています。", "旅行の行き先はどこに決まりましたか。", ["海のある町", "山の温泉", "古い城下町", "家で過ごす"], 2),
    ("3-1", "店で店員と夫婦が話しています。", "男の人が選んだのはどれですか。", ["Aプラン", "Bプラン", "Cプラン", "Dプラン"], 2),
    ("3-2", "店で店員と夫婦が話しています。", "女の人が選んだのはどれですか。", ["Aプラン", "Bプラン", "Cプラン", "Dプラン"], 3),
]
VOCAB = [("締め切り", "しめきり", "hạn chót"), ("予約", "よやく", "đặt trước"), ("相談", "そうだん", "bàn bạc"),
         ("提出", "ていしゅつ", "nộp"), ("整理", "せいり", "sắp xếp")]
TRAPS = "Phương án {a} được nhắc tới trong hội thoại nhưng người nói đã bỏ qua; phương án {b} chỉ là việc làm sau đó."
CIRC = "①②③④"


def vi_opts(opts):
    return ["(dịch) " + o for o in opts]


def build(ex, ky, label, full_vi, has_audio, freq):
    status = {"audio": has_audio, "script": True, "answers": True, "vi": full_vi}
    mondai = []
    for n in range(1, 6):
        kind, kvi = KINDS[n]
        intro = ""
        if has_audio:
            p = f"{ex}-m{n}-intro.wav"
            wav(os.path.join(AUD, p), 3, 0, freq - 100)
            intro = f"audio/mock/{p}"
        items = []
        for i in range(COUNTS[n]):
            if n == 1:
                q, sp1, sp2, opts, ans = M1[i]
                no = str(i + 1)
                script = [("ナ", q.split("。")[0] + "。"), (sp1, "すみません、少しよろしいですか。"), (sp2, "はい、どうしました。"),
                          (sp1, "実は、お願いしたいことがあるんです。" + opts[ans - 1] + "ことになりそうで。"),
                          (sp2, "分かりました。では、" + opts[ans - 1] + "ようにします。")]
                qj = q.split("。")[1] + "。" if q.count("。") > 1 else q
                qj = q.split("。")[-2] + "。" if False else (q.split("。", 1)[1] if "。" in q[:-1] else q)
                options = [{"so": k + 1, "text": o, "vi": None, "img": None} for k, o in enumerate(opts)]
            elif n == 2:
                q, opts, ans = M2[i]
                no = str(i + 1)
                script = [("ナ", q.split("。")[0] + "。"), ("男", "すみません、遅くなりました。"), ("女", "どうしたの。"),
                          ("男", "実は、" + opts[ans - 1] + "んです。"), ("女", "そうだったんですか。気をつけてくださいね。")]
                qj = q.split("。", 1)[1] if "。" in q[:-1] else q
                options = [{"so": k + 1, "text": o, "vi": None, "img": None} for k, o in enumerate(opts)]
            elif n == 3:
                intro_s, q, opts, ans = M3[i]
                no = str(i + 1)
                script = [("ナ", intro_s), ("女", "皆さん、おはようございます。今日は、" + opts[ans - 1] + "についてお話しします。"),
                          ("女", "最近、このことを考える機会が増えました。")]
                qj = q
                options = [{"so": k + 1, "text": o, "vi": None, "img": None} for k, o in enumerate(opts)]
            elif n == 4:
                q, opts, ans = M4[i]
                no = str(i + 1)
                script = [("男" if i % 2 else "女", q)] + [("ナ", CIRC[k]) if False else ("男" if (i + k) % 2 else "女", o) for k, o in enumerate(opts)]
                qj = q
                options = [{"so": k + 1, "text": o, "vi": None, "img": None} for k, o in enumerate(opts)]
            else:
                no, intro_s, q, opts, ans = M5[i]
                script = [("ナ", intro_s), ("男", "来月の件ですが、どうしましょうか。"), ("女", "私は、" + opts[ans - 1] + "のがいいと思います。"),
                          ("男", "なるほど。では、そうしましょう。")]
                qj = q
                options = [{"so": k + 1, "text": o, "vi": None, "img": None} for k, o in enumerate(opts)]
            iid = f"{ex}-m{n}-{no}"
            audio = ""
            dur = 0.0
            if has_audio:
                fn = f"{iid}.wav"
                dur = wav(os.path.join(AUD, fn), 6, 4, freq + 40 * (n - 1))
                audio = f"audio/mock/{fn}"
            it = {"id": iid, "no": no, "audio": audio, "dur": dur, "answer_gap": 4.0 if has_audio else 0,
                  "question_ja": qj, "options": options, "answer": ans,
                  "script": [{"sp": s, "ja": t, "vi": ""} for s, t in script],
                  "explain_vi": "", "traps_vi": "", "vocab": []}
            if full_vi:
                for sc in it["script"]:
                    sc["vi"] = "(dịch) " + sc["ja"][:20] + "…"
                for o in options:
                    o["vi"] = "(dịch) " + o["text"]
                it["explain_vi"] = f"Đáp án là {ans}: người nói nói rõ rằng \"{options[ans-1]['text']}\". Nghe kỹ câu cuối của hội thoại."
                it["traps_vi"] = TRAPS.format(a=(ans % len(options)) + 1, b=((ans + 1) % len(options)) + 1)
                it["vocab"] = [{"w": w, "r": r, "vi": v} for w, r, v in VOCAB[: 2 + i % 3]]
            items.append(it)
        mondai.append({"n": n, "kind": kind, "kind_vi": kvi, "intro_audio": intro, "instr_ja": INSTR[n], "items": items})
    return {"id": ex, "ky": ky, "label": label, "status": status, "mondai": mondai}


def main():
    specs = [("n2-mock-a", "2026-07", "7/2026 (mock, đủ dịch)", True, True, 440),
             ("n2-mock-b", "2025-12", "12/2025 (mock, thiếu dịch)", False, True, 520),
             ("n2-mock-c", "2025-07", "7/2025 (mock, chưa có audio)", False, False, 440)]
    for ex, ky, lab, vi, au, f in specs:
        d = build(ex, ky, lab, vi, au, f)
        with open(os.path.join(MOCK, ex + ".json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
        print("ok", ex)


main()
