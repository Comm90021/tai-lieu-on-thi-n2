"""Build and validate the offline vocabulary quiz against the current N2TV."""

import hashlib
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "Tu vung N2"
KINDS = ("doc", "nghia", "dong", "trai")
W, R, HV, M, SYN, ANT, REL, USE, MX, SRC, DE = range(11)
HAN = re.compile(r"[一-龯々]")
KANA = re.compile(r"[ぁ-ゖァ-ヺー]+")
JAPANESE = re.compile(r"[一-龯々ぁ-ゖァ-ヺー]+")
NOTE = re.compile(r"[（(][^()（）]*[）)]$")
SPLIT = re.compile(r"[,、，;；/／]")
DAKUTEN = dict(zip("かきくけこさしすせそたちつてとはひふへほう",
                   "がぎぐげござじずぜぞだぢづでどばびぶべぼゔ"))
DAKUTEN.update({value: key for key, value in list(DAKUTEN.items())})
SMALL = dict(zip("ゃゅょやゆよ", "やゆよゃゅょ"))
LONG = {kana: extension for kana, extension in zip(
    ("おこごそぞとどのほぼぽもよろょ", "うくぐすずつづぬふぶぷむゆるゅ",
     "えけげせぜてでねへべぺめれ", "あかがさざただなはばぱまやらゃわ",
     "いきぎしじちぢにひびぴみり"),
    ("う", "う", "い", "あ", "い")) for kana in kana}
SOKUON_NEXT = set("かきくけこさしすせそたちつてとはひふへほぱぴぷぺぽ")


def jp(text):
    text = re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))
    return re.sub(r"[ァ-ヶ]", lambda match: chr(ord(match[0]) - 96), text)


def base(text):
    return NOTE.sub("", text.strip()).strip()


def spellings(text):
    return {jp(text), jp(base(text))}


def readings(text):
    return [base(value) for value in SPLIT.split(text) if KANA.fullmatch(base(value))]


def relations(text):
    return tuple(dict.fromkeys(value.strip() for value in SPLIT.split(text) if value.strip()))


def meaning_tokens(text):
    return frozenset(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold()))


def part_of_speech(word):
    reading = jp(word[R])
    if reading.endswith(("する", "(する)")):
        return "suru"
    reading = jp(base(word[R]))
    spelling = jp(base(word[W]))
    if reading.endswith("い") and spelling.endswith("い"):
        return "adjective"
    if HAN.search(spelling) and reading[-1:] in {"う", "く", "ぐ", "す", "つ", "ぬ", "ぶ", "む", "る"} and spelling.endswith(reading[-1]):
        return "verb"
    return "noun"


# Bẫy cách đọc kiểu đề thật (Opus chốt 02/12/2026). Thứ tự = độ ưu tiên khi chọn nhiễu.
RULE_ORDER = ("âm On", "dấu ゛", "âm dài/ngắn", "っ", "ゃゅょ ↔ やゆよ", "bỏ ん")
O_ROW = set("おこごそぞとどのほぼぽもよろょ")
U_ROW = set("くぐすずつづぬふぶぷむるゅ")
E_ROW = set("えけげせぜてでねへべぺめれ")
KSTP = set("かきくけこさしすせそたちつてとぱぴぷぺぽ")


def kana_edits(reading):
    for i, char in enumerate(reading):
        left, right = reading[:i], reading[i + 1:]
        if char in DAKUTEN and char not in "うゔ" and DAKUTEN[char] not in "ぢづ":
            yield "dấu ゛", left + DAKUTEN[char] + right
        if char in SMALL and i and (char in "ゃゅょ" or left[-1] in "きぎしじちにひびぴみり"):
            yield "ゃゅょ ↔ やゆよ", left + SMALL[char] + right
        if char == "ん" and i and right:
            yield "bỏ ん", left + right
        # っ ↔ く/ち/つ/き trước hàng k/s/t/p (結果 けっか ↔ けつか, 学校 がっこう ↔ がくこう)
        if char == "っ" and right[:1] in KSTP:
            for full in "つく":
                yield "っ", left + full + right
        if char in "くちつき" and i and right[:1] in KSTP and left[-1] not in "っん":
            yield "っ", left + "っ" + right
        # âm dài/ngắn: bỏ う/い kéo dài; chỉ thêm う sau hàng お/う(ゅ), thêm い sau hàng え
        if right[:1] == "う" and (char in O_ROW or char in U_ROW):
            yield "âm dài/ngắn", left + char + right[1:]
        elif right[:1] == "い" and char in E_ROW:
            yield "âm dài/ngắn", left + char + right[1:]
        elif right[:1] not in ("ゃ", "ゅ", "ょ", "っ", "ー", "う", "い", "ん"):
            if char in O_ROW or char in "ゅ":
                yield "âm dài/ngắn", left + char + "う" + right
            elif char in E_ROW and right:
                yield "âm dài/ngắn", left + char + "い" + right
        if char == "ー":
            yield "âm dài/ngắn", left + right


def split_compound(reading):
    for i in range(1, len(reading)):
        if reading[i] not in "っんゃゅょぁぃぅぇぉー":
            yield reading[:i], reading[i:]


class Builder:
    def __init__(self, words):
        self.words = words
        self.rng = random.Random(20261202)
        self.rejected = {kind: Counter() for kind in KINDS}
        self.short = Counter()
        self.by_word = defaultdict(list)
        self.true_readings = defaultdict(set)
        self.kanji = [set(HAN.findall(row[W])) for row in words]
        self.by_kanji = defaultdict(list)
        self.by_pos = defaultdict(list)
        self.pos = [part_of_speech(row) for row in words]
        self.meanings = [tuple(meaning_tokens(text) for text in [row[M], *row[MX]] if text)
                         for row in words]
        self.related = [tuple(relations(row[col]) for col in (SYN, ANT, REL)) for row in words]
        for i, row in enumerate(words):
            for spelling in spellings(row[W]):
                self.by_word[spelling].append(i)
                self.true_readings[spelling].update(jp(value) for value in readings(row[R]))
            self.by_pos[self.pos[i]].append(i)
            for char in self.kanji[i]:
                self.by_kanji[char].append(i)
        self.relation_keys = [tuple(
            {key for term in names for key in spellings(term)} for names in group
        ) for group in self.related]
        self.on = self.learn_on()

    def learn_on(self):
        """Infer component readings from single kanji and unambiguous two-kanji splits."""
        known = defaultdict(set)
        compounds = []
        for word in self.words:
            spelling = base(word[W])
            if not re.fullmatch(r"[一-龯]{1,2}", spelling):
                continue
            for reading in readings(word[R]):
                if len(spelling) == 1:
                    known[spelling].add(jp(reading))
                else:
                    compounds.append((spelling, jp(reading)))
        # Unique possible splits can supply readings for kanji with no standalone entry.
        for spelling, reading in compounds:
            parts = list(split_compound(reading))
            if len(parts) == 1:
                for char, sound in zip(spelling, parts[0]):
                    known[char].add(sound)
        inferred = defaultdict(Counter)
        for (a, b), reading in compounds:
            parts = [(x, y) for x, y in split_compound(reading) if x in known[a] or y in known[b]]
            if len(parts) == 1:
                for char, sound in zip((a, b), parts[0]):
                    inferred[char][sound] += 1
        return {char: sorted(sound for sound, count in counts.items() if count >= 2)
                for char, counts in inferred.items()}

    def on_edits(self, spelling, reading):
        if len(spelling) == 1:
            yield from (sound for sound in self.on.get(spelling, ()) if sound != reading)
            return
        if not re.fullmatch(r"[一-龯]{2}", spelling):
            return
        a, b = spelling
        splits = [(x, y) for x, y in split_compound(reading)
                  if x in self.on.get(a, ()) and y in self.on.get(b, ())]
        if len(splits) == 1:
            x, y = splits[0]
            yield from (sound + y for sound in self.on[a] if sound != x)
            yield from (x + sound for sound in self.on[b] if sound != y)

    def display(self, kind, option):
        if type(option) is int and 0 <= option < len(self.words) and kind != "doc":
            return self.words[option][M if kind == "nghia" else W]
        if isinstance(option, str) and kind != "nghia":
            return option
        raise ValueError(f"{kind}: lựa chọn không hợp lệ {option!r}")

    def invalid(self, kind, i, option, shown, correct, picked):
        if kind == "doc":
            if not KANA.fullmatch(shown):
                return "không phải kana"
            reading = jp(shown)
            if reading in self.true_readings[jp(base(self.words[i][W]))]:
                return "cách đọc thật"
            if reading.startswith(("っ", "ん", "ゃ", "ゅ", "ょ", "ー")) or reading.endswith("っ") or "っっ" in reading:
                return "dạng kana không phù hợp"
            if reading in {jp(value) for value in picked}:
                return "lựa chọn trùng"
            return None

        row = self.words[i]
        spelling = self.words[option][W] if kind == "nghia" else shown
        keys = spellings(spelling)
        if keys & spellings(row[W]):
            return "trùng chữ viết từ hỏi"
        syn, ant, rel = self.relation_keys[i]
        for label, blocked in (("syn", syn), ("ant", ant if kind != "nghia" else ()),
                               ("rel", rel if kind != "trai" else ())):
            if keys.intersection(blocked):
                return label
        if kind in ("dong", "trai") and type(option) is int:
            # Nhiễu không được cùng nghĩa với đáp án thật (tránh câu có 2 đáp án đúng) — Opus 02/12/2026
            ref = i if kind == "dong" else (correct if type(correct) is int else None)
            if ref is not None and self.close_meaning(ref, option):
                return "nghĩa gần đáp án"
        if kind == "nghia":
            # Compare all recorded glosses, including alternates, on both sides.
            if any(2 * len(a & b) >= min(len(a), len(b)) for a in self.meanings[correct]
                   for b in self.meanings[option] if a and b):
                return "nghĩa chung ≥ 50%"
            if (meaning_tokens(shown) in {meaning_tokens(value) for value in picked}
                    or any(keys & spellings(self.words[chosen][W]) for chosen in picked.values())):
                return "lựa chọn trùng (thuận/đảo)"
        else:
            if any(keys & spellings(value) for value in picked):
                return "lựa chọn trùng"
            stem = lambda t: re.sub(r"[（(]?(な|する|に|と)[）)]?$", "", jp(base(t)))
            if stem(shown) in {stem(value) for value in picked}:
                return "lựa chọn trùng (～な/～する)"
            query = spellings(row[W])
            for label, col in (("syn", 0), ("ant", 1), ("rel", 2)):
                if label == "rel" and kind == "trai":
                    continue
                if any(query & self.relation_keys[j][col] for key in keys for j in self.by_word.get(key, ())):
                    return label + " chiều ngược"
        return None

    STOP = frozenset("sự việc cái làm một những các của và có được bị cho ra vào lên đi người".split())

    def close_meaning(self, a, b):
        for x in self.meanings[a]:
            for y in self.meanings[b]:
                x2, y2 = x - self.STOP, y - self.STOP
                if x2 and y2 and 2 * len(x2 & y2) >= min(len(x2), len(y2)):
                    return True
        return False

    def pick(self, kind, i, answer, candidates):
        options = []
        seen = set()
        picked = {self.display(kind, answer): answer}
        for option in candidates:
            if option in seen:
                continue
            seen.add(option)
            shown = self.display(kind, option)
            reason = self.invalid(kind, i, option, shown, answer, picked)
            if reason:
                self.rejected[kind][reason] += 1
                continue
            options.append(option)
            picked[shown] = option
            if len(options) == 3:
                return [i, answer, options]
        self.short[kind] += 1
        return None

    def reading_question(self, i):
        word = self.words[i]
        spelling = base(word[W])
        choices = readings(word[R])
        if not JAPANESE.fullmatch(spelling) or not self.kanji[i] or not choices:
            return None
        answer = choices[0]
        reading = jp(answer)
        # Chỉ biến đổi phần đọc của chữ Hán: tách kana đầu/cuối (okurigana) của chữ viết; cụm có kana xen giữa thì bỏ.
        sp = jp(spelling)
        m = re.fullmatch(r"([ぁ-ゖー]*)([一-龯々][一-龯々]*)([ぁ-ゖー]*)", sp)
        if not m or not reading.startswith(m[1]) or not reading.endswith(m[3]) or len(reading) <= len(m[1]) + len(m[3]):
            return None
        head, tail = m[1], m[3]
        core = reading[len(head):len(reading) - len(tail)]
        edits = defaultdict(list)
        restore = (lambda value: re.sub(r"[ぁ-ゖ]", lambda m: chr(ord(m[0]) + 96), value)
                   if re.fullmatch(r"[ァ-ヺー]+", answer) else value)
        kun = (tail not in ("", "な", "に", "と", "の", "する", "だ")) or len(m[2]) == 1
        for rule, option in kana_edits(core):
            # Từ âm Kun (có okurigana động/tính từ, hoặc 1 chữ Hán): không chèn âm dài/っ — đề thật không bẫy kiểu đó
            if kun and rule in ("âm dài/ngắn", "っ") and len(option) > len(core):
                continue
            edits[rule].append(restore(head + option + tail))
        edits["âm On"].extend(restore(option) for option in self.on_edits(spelling, reading))
        # Lấy mỗi luật một nhiễu theo thứ tự ưu tiên RULE_ORDER, rồi mới lấy nhiễu thứ hai của cùng luật.
        groups = [edits[rule] for rule in RULE_ORDER if edits.get(rule)]
        for group in groups:
            self.rng.shuffle(group)
        single_edits = [group[n] for n in range(max(map(len, groups), default=0))
                        for group in groups if n < len(group)]

        def candidates():
            yield from single_edits
            # Short readings can have fewer than three distinct one-edit traps.
            for first in single_edits:
                f = jp(first)
                fc = f[len(head):len(f) - len(tail)]
                yield from (restore(head + option + tail) for rule, option in kana_edits(fc)
                            if not (kun and rule in ("âm dài/ngắn", "っ") and len(option) > len(fc)))

        return self.pick("doc", i, answer, candidates())

    def vocab_candidates(self, i, kind):
        pos = self.pos[i]
        nearby = sorted({j for char in self.kanji[i] for j in self.by_kanji[char] if self.pos[j] == pos})
        self.rng.shuffle(nearby)
        # Chung chữ Hán dễ ra nghĩa gần (詰まる/行き詰まる, 恩師/教師): tối đa 1 nhiễu loại này; bỏ từ ghép chứa từ hỏi.
        stem = re.sub(r"[ぁ-ゖ]+$", "", jp(base(self.words[i][W]))) or jp(base(self.words[i][W]))
        def contains(j):
            o = jp(base(self.words[j][W])); o_stem = re.sub(r"[ぁ-ゖ]+$", "", o) or o
            return stem in o or o_stem in stem
        nearby = [j for j in nearby if not contains(j)][:1]
        others = [j for j in self.by_pos[pos] if not contains(j)]
        self.rng.shuffle(others)
        for j in nearby + others:
            if not self.words[j][M] or not self.words[j][R]:
                continue
            if kind != "nghia" and not JAPANESE.fullmatch(base(self.words[j][W])):
                continue
            yield j
            if kind != "nghia":
                # A synonym of a distractor supplies another candidate when it has a gloss.
                for name in self.related[j][0]:
                    match = self.lookup(name)
                    if match is not None and self.pos[match] == pos and self.words[match][M] and self.words[match][R]:
                        yield match

    def lookup(self, term):
        key = jp(term)
        ids = self.by_word.get(key, ())
        exact = [i for i in ids if jp(self.words[i][W]) == key]
        if exact or ids:
            return next(iter(exact or ids))
        return None

    def relation_answers(self, kind, i):
        syn, ant, _ = self.relation_keys[i]
        names = self.related[i][0 if kind == "dong" else 1]
        for name in names:
            match = self.lookup(name)
            # Remove editorial notes but preserve expression patterns such as ～ない.
            term = re.sub(rf"(?<=[一-龯])[（(]({KANA.pattern})[）)](?=[ぁ-ゖァ-ヺ])", "", name)
            if re.search(r"[A-Za-z]", term) and JAPANESE.fullmatch(base(term)):
                term = base(term)
            keys = spellings(name) | spellings(term)
            same_reading = {jp(v) for v in readings(self.words[i][R])}
            if (match is not None and {jp(v) for v in readings(self.words[match][R])} & same_reading) or jp(base(term)) in same_reading:
                continue  # cùng một từ viết khác (呆然と/ぼうぜんと), không phải đồng/trái nghĩa
            if (not re.fullmatch(r"[一-龯々ぁ-ゖァ-ヺー〜～()（）]+", term)
                    or keys & spellings(self.words[i][W]) or keys & syn & ant):
                continue
            yield match if match is not None else term

    def generate(self):
        bank = {kind: [] for kind in KINDS}
        for i, row in enumerate(self.words):
            question = self.reading_question(i)
            if question:
                bank["doc"].append(question)
            if row[M]:
                question = self.pick("nghia", i, i, self.vocab_candidates(i, "nghia"))
                if question:
                    bank["nghia"].append(question)
            for kind in ("dong", "trai"):
                answers = list(self.relation_answers(kind, i))
                if answers:
                    answer = next((value for value in answers if type(value) is int), answers[0])
                    question = self.pick(kind, i, answer, self.vocab_candidates(i, kind))
                    if question:
                        bank[kind].append(question)
        return bank

    def apply_overrides(self, bank, overrides):
        ids = {row[W] + "|" + row[R]: i for i, row in enumerate(self.words)}
        mapped = {kind: {row[0]: row for row in bank[kind]} for kind in KINDS}
        for key, change in overrides.items():
            kind, _, word = key.partition("|")
            if kind not in mapped or word not in ids:
                raise ValueError(f"Khóa sửa tay không hợp lệ: {key}")
            i = ids[word]
            if change is None:
                mapped[kind].pop(i, None)
                continue
            answer = change["đáp án"]
            options = change["nhiễu"]
            # Keys w|r are stable across rebuilds, unlike numeric indices.
            if kind != "doc":
                answer = ids.get(answer, answer)
                options = [ids.get(option, option) for option in options]
            mapped[kind][i] = [i, answer, options]
        return {kind: sorted(rows.values()) for kind, rows in mapped.items()}

    def validate(self, bank):
        for kind, questions in bank.items():
            seen = set()
            for i, answer, options in questions:
                if i in seen or len(options) != 3:
                    raise ValueError(f"{kind}|{i}: câu trùng hoặc thiếu lựa chọn")
                seen.add(i)
                shown = self.display(kind, answer)
                correct = (jp(shown) in {jp(value) for value in readings(self.words[i][R])} if kind == "doc"
                           else answer == i if kind == "nghia"
                           else shown in {self.display(kind, value) for value in self.relation_answers(kind, i)})
                if not shown or not correct:
                    raise ValueError(f"{kind}|{i}: đáp án không khớp dữ liệu: {shown}")
                picked = {shown: answer}
                for option in options:
                    label = self.display(kind, option)
                    reason = self.invalid(kind, i, option, label, answer, picked)
                    if not label or reason:
                        raise ValueError(f"{kind}|{i}: nhiễu {label!r} không hợp lệ: {reason or 'rỗng'}")
                    picked[label] = option


# Sửa cách đọc lỗi trong dữ liệu gốc (Opus 02/12/2026): trợ từ を/が dính đầu cách đọc động từ (をたばねる, がのりこえる)
# và vài lỗi chép tay. Trả về {chỉ số: cách đọc đúng} để trang hiện cách đọc đúng; tuvung.js giữ nguyên (khóa tiến độ w|r).
MANUAL_R = {"従う|したかう": "したがう", "騙す|たます": "だます", "だます|たます": "だます"}


def fix_readings(words):
    first = defaultdict(list)
    for row in words:
        if HAN.match(row[W][:1]):
            first[row[W][0]].append(jp(row[R]))
    fixed = {}
    for i, row in enumerate(words):
        r, w = row[R], row[W]
        new = MANUAL_R.get(w + "|" + r)
        if new is None and r[:1] in "をが" and HAN.match(w[:1]) and re.search(r"[ぁ-ゖ]$", base(w)):
            rest = r[1:]
            if r[0] == "を" and rest:
                new = rest
            elif rest and rest[0] not in "んっゃゅょー":
                others = [x for x in first[w[0]] if x != jp(r)]
                if sum(x.startswith(jp(rest)[:2]) for x in others) > sum(x.startswith(jp(r)[:2]) for x in others):
                    new = rest
        if new and new != r:
            fixed[i] = new
            row[R] = new
    return fixed


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def main():
    source = (SITE / "data" / "tuvung.js").read_text(encoding="utf-8-sig")
    data = json.loads(source.split("=", 1)[1].strip().removesuffix(";"))
    fixed_r = fix_readings(data["words"])
    builder = Builder(data["words"])
    overrides = json.loads(Path(__file__).with_name("tn_sua.json").read_text(encoding="utf-8-sig"))
    bank = builder.apply_overrides(builder.generate(), overrides)
    builder.validate(bank)
    payload = {"src_v": data["v"], "r": fixed_r, **bank}
    version = hashlib.sha256(dump(payload).encode("utf-8")).hexdigest()[:8]
    lines = [f'window.N2TN = {{"v":"{version}","src_v":{dump(data["v"])},"r":{dump(fixed_r)}']
    for kind, questions in bank.items():
        lines.append(f',"{kind}":[\n' + ",\n".join(map(dump, questions)) + "\n]")
    lines.append("};\n")
    html_path = SITE / "index.html"
    with html_path.open(encoding="utf-8", newline="") as file:
        html = file.read()
    updated, n = re.subn(r'(src="data/tracnghiem\.js\?v=)[^"]+', rf'\g<1>{version}', html)
    if n != 1:
        raise ValueError("index.html phải có đúng một thẻ script data/tracnghiem.js?v=…")
    (SITE / "data" / "tracnghiem.js").write_bytes("".join(lines).encode("utf-8"))
    if updated != html:
        html_path.write_bytes(updated.encode("utf-8"))
    print(f"N2TN.v={version} · src_v={data['v']} · tự kiểm đạt")
    for kind, questions in bank.items():
        checks = ", ".join(f"{rule}: {count}" for rule, count in sorted(builder.rejected[kind].items()))
        print(f"{kind}: {len(questions):,} câu · thiếu nhiễu: {builder.short[kind]} · loại: {checks}")


if __name__ == "__main__":
    main()
