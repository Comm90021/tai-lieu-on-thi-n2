"""Tìm mốc lời đọc và cắt audio JLPT N2 theo cấu trúc items."""

import argparse
import bisect
import concurrent.futures
import difflib
import json
import math
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import unicodedata

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import kiem_moc_cat as check
from asr_to_lines import seconds
from run_ky import BUILD, WEB, inputs, save
from segment_audio import ff, media

WORK = BUILD / "tmp_I"
MANIFEST = "segments.json"
KINDS = ("DUNG", "SAI", "KHONG_RO")
SILENCE_END = re.compile(r"silence_end: ([\d.]+)\s*\|\s*silence_duration: ([\d.]+)")
MARK = re.compile(r"問題([1-5])(?!\d)|(?<!\d)(\d{1,2})番(?!目|線|号|街|地)|(?:^|[。！!])(?:例題|例)(?=[:：。、]|$)")
END = re.compile(r"(聴解|試験|テスト).{0,12}(終わり|終了)|これで.{0,6}(終わり|終了)")
SPOKEN = dict(check.HIRA_NUM, し=4, しち=7, く=9)
SPOKEN_RE = "|".join(sorted(SPOKEN, key=len, reverse=True))
ANNOTATION = re.compile(r"[\[(](?:チーン|チン|ピー|ピンポン|音楽|音声|拍手|無音|鐘|ベル|MUSIC|BLANK_AUDIO)[\])]|[♪♫♬]+", re.I)
INSTRUCTION = re.compile(r"まず質問を聞|まず話を聞|問題用紙|最もよいもの|それから話を聞|例題|^例[。:、]|^次の[問題文]")


def load(path):
    # errors="replace": JSON của whisper.cpp có thể chứa ký tự UTF-8 bị cắt đôi (Opus 25/11)
    return json.loads(path.read_bytes().decode("utf-8-sig", errors="replace"))


def detect(source, work):
    cache = work / "silences.json"
    stamp = [source.stat().st_size, source.stat().st_mtime_ns]
    if cache.is_file():
        data = load(cache)
        if data["source"] == stamp:
            return data
        raise ValueError(f"Nguồn audio đã đổi: {source}")
    duration, _ = media(source)
    result = subprocess.run(
        [ff(), "-nostdin", "-nostats", "-i", str(source), "-map", "0:a:0",
         "-af", "silencedetect=noise=-35dB:d=0.8", "-f", "null", "-"],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    gaps = [(max(0, float(end) - float(length)), min(duration, float(end)))
            for end, length in SILENCE_END.findall(result.stderr.decode("utf-8", "replace"))]
    data = dict(source=stamp, duration=duration, gaps=gaps)
    save(cache, data)
    return data


def extract(source, wav, start, duration):
    subprocess.run(
        [ff(), "-nostdin", "-v", "error", "-y", "-ss", f"{start:.4f}", "-i", str(source),
         "-map", "0:a:0", "-t", str(duration), "-ar", "16000", "-ac", "1", str(wav)],
        check=True,
    )


def transcribe(source, work, points, name, duration=4):
    folder = work / name
    folder.mkdir(parents=True, exist_ok=True)
    wavs = {start: folder / f"{round(start * 1000):08d}.wav" for start in sorted(set(points))}
    missing = []
    transcripts = {}
    for start, wav in wavs.items():
        try:
            transcripts[start] = load(Path(f"{wav}.json"))["transcription"]
        except (FileNotFoundError, json.JSONDecodeError):
            missing.append((start, wav))
    if missing:
        print(f"{name}: Whisper {len(missing)} × {duration}s", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda job: extract(source, job[1], job[0], duration), missing))
        cmd = [str(check.WHISPER), "-m", str(check.MODEL), "-l", "ja", "-t", "2",  # nhiều tiến trình song song -> 2 luồng (Opus 25/11)
               "-ng", "-np", "-oj", "-ac", str(math.ceil(duration * 50) + 24),
               "-bs", "1", "-bo", "1", "-nf"]
        for _, wav in missing:
            cmd.extend(("-f", str(wav)))
        with (folder / "whisper.log").open("w", encoding="utf-8") as log:
            subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)
        for start, wav in missing:
            transcripts[start] = load(Path(f"{wav}.json"))["transcription"]
    return [(start, transcripts[start]) for start in wavs]


def cached_clips(work, name):
    clips = []
    for path in sorted((work / name).glob("*.wav.json")):
        try:
            origin = int(path.name.split(".", 1)[0]) / 1000
            payload = load(path)
        except (ValueError, FileNotFoundError):
            # Whisper might still be writing a cache file after interruption.
            continue
        clips.append((origin, payload["transcription"]))
    return clips


def long_points(gaps, duration):
    return [b for a, b in gaps if b - a >= 2.5 and b < duration - 0.65]


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"もんだい|モンダイ", "問題", text)
    text = re.sub(r"[ァ-ヶ]+(?=バン)", lambda m: "".join(chr(ord(c) - 96) for c in m[0]), text)
    text = re.sub(r"(?<=[ぁ-ん])バン", "ばん", text)
    text = re.sub(rf"問題\s*({SPOKEN_RE})(?![ぁ-ん])",
                  lambda m: f"問題{SPOKEN[m[1]]}", text)
    text = re.sub(rf"({SPOKEN_RE})\s*ばん", lambda m: f"{SPOKEN[m[1]]}番", text)
    return check.norm(text)


def compact(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text))


@dataclass
class Item:
    file: str
    section: int
    number: int
    prefixes: tuple
    chars: int


@dataclass
class Cue:
    time: float
    kind: str
    number: int
    text: str
    source: str
    weight: float


def items_in(root):
    rows = {}
    for group in root["mondai"]:
        n = int(group["n"])
        for item in group["items"]:
            filename = Path(item["audio"]).name
            if filename in rows:
                continue
            script = [line["ja"] for line in item["script"]]
            prefixes = tuple(dict.fromkeys(filter(None, map(compact, [
                *script[:1], item["question_ja"],
            ]))))
            chars = sum(map(len, script))
            if n == 3:
                # The choices are spoken and often absent from the script.
                chars += sum(len(option["text"]) for option in item["options"]
                             if all(option["text"] not in line for line in script))
            rows[filename] = Item(filename, n, int(str(item["no"]).split("-")[0]), prefixes, chars)
    return list(rows.values())


def nearest_end(gaps, time, limit=1.5):
    return min((gap for gap in gaps if gap[0] <= time <= gap[1] or abs(gap[1] - time) <= limit),
               key=lambda gap: (abs(gap[1] - time), gap[0] - gap[1]), default=None)


def timeline_cues(text, start, end, following, gaps, source, origin=None):
    raw = normalize(text)
    clean = ANNOTATION.sub("。", raw)
    matches = list(MARK.finditer(clean))
    emitted = []
    for index, mark in enumerate(matches):
        section, number = mark.groups()
        prior = compact(clean[:mark.start()])
        suffix_end = matches[index + 1].start() if index + 1 < len(matches) else len(clean)
        suffix = clean[mark.end():suffix_end]
        if len(suffix) < 12:
            suffix += " " + following
        kind = "section" if section else "number" if number else "example"
        if kind == "number" and len(prior) > 7 and source != "lines":
            continue
        # A long Whisper line can include the preceding question and the
        # silence before the cue. Localize the embedded cue using that silence.
        if prior and source == "lines":
            fraction = len(prior) / max(1, len(compact(clean)))
            estimated = start + fraction * (end - start)
            candidates = [(a, b) for a, b in gaps if start < b < end + 0.25]
            gap = min(candidates, key=lambda ab: abs(ab[1] - estimated) - min(ab[1] - ab[0], 12) * 2.45,
                      default=None)
            if gap is None and len(prior) > 8:
                continue
            time = gap[1] if gap else estimated
            weight = 0.88 if gap and gap[1] - gap[0] >= 2.5 else 0.69
        else:
            time = start
            if origin is not None:
                time = min(start, origin + 4)
                gap = nearest_end(gaps, time) if time > origin + 1.25 else None
                time = gap[1] if gap and gap[1] >= origin else origin
            else:
                gap = nearest_end(gaps, time)
                if gap:
                    time = gap[1]
            weight = 0.96 if source == "lines" or origin is not None else 0.86
        if section and prior and len(prior) > 12 and not INSTRUCTION.search(suffix):
            continue
        emitted.append(Cue(time, kind, int(section or number or 0), compact(suffix), source, weight))
    if (not emitted and len(compact(clean)) >= 4 and
            not re.search(r"視聴|チャンネル登録|ありがとうございました", clean)):
        time = origin if origin is not None else start
        gap = nearest_end(gaps, time)
        if source != "lines" or gap:
            emitted.append(Cue(gap[1] if gap else time, "speech", 0, compact(clean), source, 0.75))
    if END.search(clean):
        gap = nearest_end(gaps, start)
        emitted.append(Cue(gap[1] if gap else start, "end", 0, compact(clean), source, 0.9))
    if not matches and INSTRUCTION.search(clean):
        gap = nearest_end(gaps, start)
        emitted.append(Cue(gap[1] if gap else start, "instruction", 0, compact(clean), source, 0.75))
    return emitted


def file_cues(segments, gaps):
    cues = []
    for i, row in enumerate(segments):
        following = segments[i + 1]["text"] if i + 1 < len(segments) else ""
        cues.extend(timeline_cues(row["text"], row["start"], row["end"], following, gaps, "lines"))
    return cues


def clip_cues(clips, gaps, name):
    cues = []
    for origin, segments in clips:
        for index, row in enumerate(segments):
            following = segments[index + 1]["text"] if index + 1 < len(segments) else ""
            cues.extend(timeline_cues(row["text"], origin + seconds(row, "from"),
                                      origin + seconds(row, "to"), following, gaps, name, origin))
    return cues


def checker_cues(report, old, gaps, offsets):
    if not report:
        return []
    starts = {row["file"]: row["start"] for row in old["segments"]}
    cues = []
    for row in report["files"]:
        name = Path(row["file"]).name
        if name not in starts:
            continue
        start = starts[name]
        a = offsets.get(name, 0)
        cues.extend(timeline_cues(row["text"], start + a, start + 6, "", gaps, "checker"))
    return cues


def similarity(text, prefixes):
    best = 0.0
    for prefix in prefixes:
        size = min(len(text), len(prefix), 22)
        if size < 3:
            continue
        heard = text[:size]
        expected = prefix[:size]
        ratio = difflib.SequenceMatcher(None, heard, expected, autojunk=False).ratio()
        best = max(best, ratio * min(1.0, size / 8))
    return best


def score_options(items, cues, gaps):
    # Keep unsupported silence points as hypotheses for selecting pass 2.
    options = [{b: (-4.2, None) for a, b in gaps if b - a >= 2.5} for _ in items]
    for row in options:
        row[0.0] = (-4.2, None)
    for cue in cues:
        if cue.kind not in ("speech", "number"):
            continue
        similarities = [similarity(cue.text, item.prefixes) for item in items]
        strongest = max(similarities)
        unique = sum(s >= strongest - 0.08 for s in similarities) == 1
        for i, (item, match) in enumerate(zip(items, similarities)):
            if cue.kind == "number" and cue.number == item.number:
                score = 4.7 * cue.weight + 4 * match
                if strongest > 0.75 and strongest - match > 0.30:
                    score -= 5
            elif match >= 0.72 and (unique or match >= 0.94):
                score = (0.4 if cue.kind == "number" else 0) + 5.5 * match * cue.weight
            else:
                continue
            if cue.source == "checker":
                score -= 0.9 if cue.time < 1 else 0.45
            if score > options[i].get(cue.time, (-math.inf, None))[0]:
                options[i][cue.time] = (score, cue)
    return options


def expected_length(item):
    if not item.chars:
        return (85, 110, 85, 33, 140)[item.section - 1]
    return (item.chars / (4.7 if item.section != 4 else 3.6) +
            (12, 34, 11, 10, 22)[item.section - 1])


def transition(previous, current, elapsed, headings):
    expected = expected_length(previous)
    if elapsed < max(11 if previous.section == 4 else 21, expected * 0.36):
        return math.inf
    if previous.section == current.section:
        if elapsed > expected * 2.05 + 18:
            return math.inf
        return (math.log(elapsed / expected) / 0.31) ** 2
    if elapsed > expected * 2 + 220:
        return math.inf
    # Crossing a section may add an entire example, or no example at all.
    return (math.log(min(elapsed, expected) / expected) / 0.28) ** 2 + (
        0 if headings else max(0, elapsed - expected - 15) / 42
    )


def align(items, cues, gaps, duration):
    options = score_options(items, cues, gaps)
    headings = [[cue.time for cue in cues if cue.kind == "section" and cue.number == n]
                for n in range(1, 6)]
    paths = []
    for i, (item, candidates) in enumerate(zip(items, options)):
        current = {}
        for time, (score, cue) in candidates.items():
            if i == 0:
                if time < 280:
                    current[time] = (score - time / (140 if headings[0] else 58), None, score, cue)
                continue
            previous = items[i - 1]
            best = -math.inf
            prior_time = None
            for left, (prior_score, _, _, _) in paths[-1].items():
                cross_section = previous.section != item.section
                nearby = cross_section and any(left < heading < time for heading in headings[item.section - 1])
                penalty = transition(previous, item, time - left, nearby)
                if previous.section != item.section and nearby:
                    penalty -= 3.2
                value = prior_score + score - penalty
                if value > best:
                    best, prior_time = value, left
            if prior_time is not None:
                current[time] = (best, prior_time, score, cue)
        if not current:
            raise ValueError(f"Không tìm được chuỗi mốc đến {item.file}")
        paths.append(current)
    expected = expected_length(items[-1])
    last = max(paths[-1], key=lambda time: paths[-1][time][0]
               - (math.log(max(1, duration - time) / expected) / 0.43) ** 2)
    result = []
    for row in reversed(paths):
        _, left, score, cue = row[last]
        result.append((last, score, cue))
        last = left
    return list(reversed(result))


def missing_indices(items, aligned):
    missing = set()
    for i, (time, score, cue) in enumerate(aligned):
        if score < 3.35 or cue is None:
            missing.add(i)
        if i and items[i - 1].section == items[i].section:
            elapsed = time - aligned[i - 1][0]
            if elapsed < expected_length(items[i - 1]) * 0.59:
                missing.add(i - 1 if aligned[i - 1][1] < score else i)
    return missing


def missing_ranges(items, aligned, missing, duration, local=False):
    times = [row[0] for row in aligned]
    ranges = []
    for i in sorted(missing):
        left = next((times[j] + 1.5 for j in range(i - 1, -1, -1) if j not in missing), 0)
        right = next((times[j] - 1.5 for j in range(i + 1, len(times)) if j not in missing), duration)
        # Limit by duration of adjacent items when both belong to this section.
        if i and items[i - 1].section == items[i].section:
            expected = expected_length(items[i - 1])
            left = max(left, times[i - 1] + expected * 0.38)
            right = min(right, times[i - 1] + expected * 2)
        if i + 1 < len(items) and items[i + 1].section == items[i].section:
            expected = expected_length(items[i])
            left = max(left, times[i + 1] - expected * 2)
            right = min(right, times[i + 1] - expected * 0.38)
        if local:
            radius = 14 if times[i] > 20 else 20
            left, right = max(left, times[i] - radius), min(right, times[i] + radius)
        ranges.append((left, right))
    return ranges


def bell_gap(time, gaps, ends, bells):
    gap = nearest_end(gaps, time)
    if gap is None:
        return None
    index = bisect.bisect_left(ends, gap[1])
    if not index:
        if gap[0] <= 2.8 and 0.0 in bells:
            return (0.0, 0.0)
        return gap
    previous = gaps[index - 1]
    length = gap[0] - previous[1]
    heard_bell = any(abs(previous[1] - at) <= 0.2 for at in bells)
    acoustic_bell = (1.26 <= length <= 1.85 and 1.65 <= gap[1] - gap[0] <= 2.5
                     and previous[1] - previous[0] >= 3.7)
    if length <= 2.8 and (heard_bell or acoustic_bell):
        return previous
    return gap


def before_audio(gap, time):
    return round(max(gap[0], gap[1] - 0.16) if gap else time, 3)


def finish_gap(gaps, duration, start, cues, old):
    outro = min((cue.time for cue in cues if cue.kind == "end"
                 and cue.time > max(start + 35, duration - 90)),
                default=None)
    if outro is not None:
        gap = nearest_end(gaps, outro, 3.0)
        if gap:
            return gap
    old_end = old["segments"][-1]["end"]
    plausible = [(a, b) for a, b in gaps if a > start + 35 and b >= duration - 65
                 and b - a >= 4]
    if plausible:
        return plausible[-1]
    if gaps and duration - gaps[-1][1] <= 0.18 and gaps[-1][0] > start + 35:
        return gaps[-1]
    gap = nearest_end(gaps, old_end, 0.35)
    if gap and duration - gap[1] < 4:
        return gap
    raise ValueError("Chưa xác nhận hết lời câu cuối trên audio gốc")


def section_intro(n, left, first, last_item, cue_gap, cues, gaps, notes):
    headings = [cue for cue in cues if cue.kind == "section" and cue.number == n
                and left <= cue.time < first - 1]
    if last_item:
        earliest = left + expected_length(last_item) * 0.47
        headings = [cue for cue in headings if cue.time >= earliest]
    else:
        earliest = 0.0
    if headings:
        heading = max(headings, key=lambda cue: (cue.weight, cue.time))
        gap = nearest_end(gaps, heading.time)
        return before_audio(gap, heading.time), gap, heading.weight

    instructions = [cue for cue in cues if cue.kind in ("instruction", "example")
                    and earliest <= cue.time < first - 1 and
                    (not last_item or cue.time > left + expected_length(last_item) * 0.65)]
    if instructions:
        cue = min(instructions, key=lambda cue: cue.time)
        gap = nearest_end(gaps, cue.time)
        notes.append(f"m{n}-intro: xác định bằng lời hướng dẫn/ví dụ")
        return before_audio(gap, cue.time), gap, cue.weight

    if n == 1 and first >= 1:
        notes.append("m1-intro: phần trước câu 1, không thấy lời xướng 問題1")
        return 0.0, None, 0.8
    if cue_gap and cue_gap[1] - cue_gap[0] >= 1.16:
        start = round(first - 1, 3)
        notes.append(f"m{n}-intro: 1 s lặng trong khoảng trước số câu, không thấy lời hướng dẫn")
        return start, (cue_gap[0], start), 0.87
    if n == 1 and first == 0:
        notes.append("m1-intro: tạo 1 s lặng vì chuông bắt đầu ngay ở giây 0")
        return 0.0, None, 0.92
    raise ValueError(f"m{n}-intro: chưa tìm được 1 s liên tục trước câu 1 để tạo intro")


def make_plan(items, aligned, cues, gaps, duration, old, bells, notes):
    unresolved = missing_indices(items, aligned)
    if unresolved:
        names = ", ".join(items[i].file for i in sorted(unresolved))
        raise ValueError(f"Còn mốc chưa đủ bằng chứng: {names}")
    ends = [b for _, b in gaps]
    entries = []
    previous = None
    for item, (time, score, cue) in zip(items, aligned):
        gap = bell_gap(time, gaps, ends, bells)
        start = before_audio(gap, time)
        if previous is None or previous.section != item.section:
            left = entries[-1][1] if entries else 0
            intro, intro_gap, confidence = section_intro(
                item.section, left, start, previous, gap, cues, gaps, notes,
            )
            entries.append((f"m{item.section}-intro.mp3", intro, intro_gap, confidence))
        confidence = min(cue.weight, 0.98 if score >= 5 else 0.84)
        entries.append((item.file, start, gap, confidence))
        previous = item

    last = finish_gap(gaps, duration, entries[-1][1], cues, old)
    entries.append((None, before_audio(last, last[1]), last, 1))
    segments = []
    for (name, start, _, confidence), (_, boundary, gap, _) in zip(entries, entries[1:]):
        end = boundary
        tail = max(start, gap[0]) if gap else end
        end = min(end, tail + 12)
        # Some recordings start with the first bell. The generated intro
        # consumes no source samples, so its source interval is empty.
        if name == "m1-intro.mp3" and end == start == 0:
            segments.append(dict(file=name, start=0, end=0, dur=1, answer_gap=0,
                                 confidence=round(confidence, 3)))
            continue
        if end <= start or (name.endswith("-intro.mp3") and end - start < 0.999):
            raise ValueError(f"{name}: khoảng thời gian {start}–{end} không hợp lệ")
        segments.append(dict(file=name, start=start, end=round(end, 3),
                             dur=round(end - start, 3), answer_gap=round(max(0, end - tail), 3),
                             confidence=round(confidence, 3)))
    discard = []
    previous_end = 0
    for row in segments:
        if row["start"] > previous_end:
            discard.append([previous_end, row["start"]])
        previous_end = row["end"]
    if previous_end < duration:
        discard.append([previous_end, duration])
    originals = {row["file"] for row in old["segments"]}
    if {row["file"] for row in segments} != originals:
        raise ValueError("Tên file theo items lệch với segments hiện tại")
    return dict(source_duration=duration, segments=segments, discarded=discard)


def ratio_outliers(root, segments):
    result = []
    by_file = {row["file"]: row for row in segments}
    for group in root["mondai"]:
        for item in group["items"]:
            audio = by_file[Path(item["audio"]).name]
            length = audio["dur"] - audio["answer_gap"]
            chars = sum(len(row["ja"]) for row in item["script"])
            ratio = chars / length if length > 0 else 0
            if not 1.6 <= ratio <= 7.5:
                why = "thiếu script" if not chars else None
                result.append(dict(id=item["id"], ratio=round(ratio, 3), reason=why))
    return result


def prepare(ky, source, work, root, old, report):
    audio = detect(source, work)
    gaps = audio["gaps"]
    duration = audio["duration"]
    lines = BUILD / "asr" / ky / "lines.json"
    items = items_in(root)
    offsets = {Path(row["file"]).name: 1.85 for row in (report or {}).get("files", [])
               if re.match(r"^\s*[(\[](?:チーン|音楽)", normalize(row["text"]))}
    cues = checker_cues(report, old, gaps, offsets)
    # Opus 25/11: mốc nghe kiểm tay (whisper cửa sổ 30 s) cho chỗ thiếu bằng chứng — tmp_I/<ky>/moc_tay.json
    manual = work / "moc_tay.json"
    if manual.is_file():
        for row in load(manual):
            g = nearest_end(gaps, row["time"])
            cues.append(Cue(g[1] if g else row["time"], row.get("kind", "number"), int(row["number"]),
                            compact(row.get("text", "")), "tay", float(row.get("weight", 0.95))))
    notes = []
    bells = []
    if lines.is_file():
        cues.extend(file_cues(load(lines), gaps))
    prior_long = cached_clips(work, "pass1")
    prior_short = cached_clips(work, "pass2")
    cues.extend(clip_cues(prior_long, gaps, "pass1"))
    cues.extend(clip_cues(prior_short, gaps, "pass2"))
    bells.extend(bell_points(prior_long))
    bells.extend(bell_points(prior_short))
    aligned = align(items, cues, gaps, duration)
    missing = missing_indices(items, aligned)
    if not lines.is_file() or missing:
        points = long_points(gaps, duration)
        if lines.is_file():
            ranges = missing_ranges(items, aligned, missing, duration)
            points = [b for b in points if any(a <= b <= z for a, z in ranges)]
        elif not (work / "pass2" / "00000000.wav.json").exists():
            points.insert(0, 0.0)
        clips = transcribe(source, work, points, "pass1")
        cues.extend(clip_cues(clips, gaps, "pass1"))
        bells.extend(bell_points(clips))
        aligned = align(items, cues, gaps, duration)
        missing = missing_indices(items, aligned)
    else:
        points = []
    refine_first = aligned[0][0] < 1 and (not aligned[0][2] or aligned[0][2].source == "checker")
    ends = [b for _, b in gaps]
    intro_ranges = []
    for item, (time, _, _) in zip(items, aligned):
        if item.number != 1 or item.section == 1:
            continue
        gap = bell_gap(time, gaps, ends, bells)
        if not gap or gap[1] - gap[0] < 1.16:
            intro_ranges.append((time - 8, time + 5))
    try:
        finish_gap(gaps, duration, aligned[-1][0], cues, old)
        refine_end = False
    except ValueError:
        refine_end = True
    if missing or refine_first or refine_end or intro_ranges:
        ranges = missing_ranges(items, aligned, missing, duration, local=True) + intro_ranges
        if refine_first:
            ranges.append((0, 20))
        if refine_end:
            ranges.append((duration - 55, duration))
        already = set(points)
        short = [b for a, b in gaps if b not in already and b < duration - 1 and
                 any(first <= b <= last for first, last in ranges)]
        if 0 in missing or refine_first:
            short.append(0.0)
        clips = transcribe(source, work, short, "pass2")
        bells.extend(bell_points(clips))
        cues.extend(clip_cues(clips, gaps, "pass2"))
        aligned = align(items, cues, gaps, duration)
    save(work / "alignment.json", [
        dict(file=item.file, time=time, score=round(score, 2), cue=vars(cue) if cue else None)
        for item, (time, score, cue) in zip(items, aligned)
    ])
    plan = make_plan(items, aligned, cues, gaps, duration, old, bells, notes)
    return plan, notes


def bell_points(clips):
    pattern = re.compile(r"^\s*[(\[]?(?:チーン|ピンポン|鐘|ベル|鳴き声|鎮闇)")
    return [start for start, segments in clips
            if segments and pattern.match(unicodedata.normalize("NFKC", segments[0]["text"]))]


def encode(source, stage, row):
    output = stage / row["file"]
    if row["start"] == row["end"]:
        audio_input = ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono"]
    else:
        audio_input = ["-ss", str(row["start"]), "-i", str(source)]
    # Same seek, channel and encoding parameters as segment_audio.cut.encode.
    subprocess.run(
        [ff(), "-nostdin", "-v", "error", "-y", *audio_input,
         "-map", "0:a:0", "-t", str(row["dur"]), "-map_metadata", "-1", "-ac", "1",
         "-c:a", "libmp3lame", "-b:a", "48k", str(output)],
        check=True, stderr=subprocess.PIPE,
    )
    duration, metadata = media(output)
    if abs(duration - row["dur"]) > 0.18 or "mono" not in metadata or "48 kb/s" not in metadata:
        raise ValueError(f"{row['file']}: thời lượng hoặc định dạng mã hóa sai")


def publish(ky, source, work, root, plan):
    dest = BUILD / ky
    source_items = BUILD / "items" / f"n2-{ky}.json"
    audio = WEB / "audio" / ky
    backup_items = WORK / "bak" / source_items.name
    backup_audio = WORK / "bak_audio" / ky
    backup_segments = dest / "segments.before_moc.json"
    backup_items.parent.mkdir(parents=True, exist_ok=True)
    backup_audio.parent.mkdir(parents=True, exist_ok=True)
    stage = work / "stage"
    stage.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda row: encode(source, stage, row), plan["segments"]))

    if not backup_segments.exists():
        shutil.copy2(dest / MANIFEST, backup_segments)
    if not backup_items.exists():
        shutil.copy2(source_items, backup_items)
    if not backup_audio.exists():
        pending_backup = work / "backup_audio_pending"
        if pending_backup.exists():
            shutil.rmtree(pending_backup)
        shutil.copytree(audio, pending_backup)
        pending_backup.replace(backup_audio)

    indexed = {row["file"]: row for row in plan["segments"]}
    for group in root["mondai"]:
        for item in group["items"]:
            segment = indexed[Path(item["audio"]).name]
            item["dur"] = segment["dur"]
            item["answer_gap"] = segment["answer_gap"]

    journal = work / "publication.json"
    save(journal, {"state": "publishing"})
    try:
        for row in plan["segments"]:
            filename = row["file"]
            (stage / filename).replace(audio / filename)
        save(source_items, root)
        save(dest / MANIFEST, plan)
        save(journal, {"state": "published"})
    except BaseException:
        restore(ky, work, plan)
        raise


def restore(ky, work, plan):
    dest = BUILD / ky
    audio = WEB / "audio" / ky
    filename = f"n2-{ky}.json"
    for row in plan["segments"]:
        name = row["file"]
        shutil.copy2(WORK / "bak_audio" / ky / name, audio / name)
    shutil.copy2(WORK / "bak" / filename, BUILD / "items" / filename)
    shutil.copy2(dest / "segments.before_moc.json", dest / MANIFEST)
    save(work / "publication.json", {"state": "restored"})


def stats(report):
    counts = Counter(row["ket_qua"] for row in (report or {}).get("files", []))
    return {kind: counts[kind] for kind in KINDS} if report else None


def verify(ky, work, plan, notes, ratios):
    report_path = check.OUT / f"{ky}.json"
    started = work / "verification_started.json"
    if not started.exists():
        if report_path.exists():
            shutil.copy2(report_path, work / "kiem_moc.before.json")
            report_path.unlink()
        save(started, {"started": True})
    # Use the same reachable ffmpeg as the encoder if tools.json points to
    # a Winget installation the current Windows process cannot launch.
    checker = [
        sys.executable, "-I", "-X", "utf8", "-c",
        "import runpy, sys; script, ffmpeg, ky = sys.argv[1:]; "
        "entry = runpy.run_path(script)['main']; "
        "entry.__globals__['ffmpeg_path'] = lambda: ffmpeg; "
        "sys.argv = [script, ky]; entry()",
        str(Path(check.__file__)), ff(), ky,
    ]
    validator = [sys.executable, "-I", "-X", "utf8",
                 str(Path(__file__).with_name("validate_nghe.py")), ky]
    validation_path = BUILD / ky / "validation.json"
    previous_validation = validation_path.stat().st_mtime_ns if validation_path.exists() else None
    with (work / "kiem_moc.log").open("w", encoding="utf-8") as log:
        with (work / "validate.log").open("w", encoding="utf-8") as validation_log:
            with subprocess.Popen(validator, stdout=validation_log, stderr=subprocess.STDOUT) as process:
                subprocess.run(checker, stdout=log, stderr=subprocess.STDOUT, check=True)
                process.wait()
    report = load(report_path)
    if not validation_path.is_file() or validation_path.stat().st_mtime_ns == previous_validation:
        raise ValueError("validate_nghe.py không ghi báo cáo mới")
    validation = load(validation_path)
    evidence = {row["file"]: row for row in load(work / "alignment.json")}
    short = {row["file"] for row in plan["segments"]
             if row["file"].endswith("-intro.mp3") and row["dur"] < 5}
    other = []
    for row in report["files"]:
        if row["ket_qua"] != "KHONG_RO":
            continue
        name = Path(row["file"]).name
        if name in evidence and evidence[name]["cue"] and evidence[name]["score"] >= 3.35:
            continue
        if name in short or any(note.startswith(f"{Path(name).stem}:") for note in notes):
            continue
        other.append(name)
    counts = stats(report)
    verified = not (
        counts["SAI"] or other or validation["errors"] or any(not row["reason"] for row in ratios)
    )
    if verified:
        backup_audio = WORK / "bak_audio" / ky
        if backup_audio.exists():
            shutil.rmtree(backup_audio)
    return dict(status="đạt" if verified else "đã cắt, còn lỗi kiểm", files=len(plan["segments"]),
                check=counts, validator=validation["errors"], unclear=other, ratios=ratios, notes=notes)


def run(ky, dry_run=False):
    work = WORK / ky
    work.mkdir(parents=True, exist_ok=True)
    report_path = check.OUT / f"{ky}.json"
    old_report = load(report_path) if report_path.exists() else None
    old = load(BUILD / ky / MANIFEST)
    root = load(BUILD / "items" / f"n2-{ky}.json")
    source = inputs(ky)[2]
    journal = work / "publication.json"
    plan_path = work / "plan.json"
    result_path = work / "result.json"
    if journal.exists() and load(journal)["state"] == "publishing":
        if dry_run:
            raise ValueError("Có lần ghi dở; chạy chế độ thường để phục hồi")
        restore(ky, work, load(plan_path)["plan"])
        return run(ky)
    if journal.exists() and load(journal)["state"] == "published" and not dry_run:
        if result_path.exists():
            previous_result = load(result_path)
            if previous_result.get("check") is not None and "validator" in previous_result:
                return previous_result
        draft = load(plan_path)
        return verify(ky, work, draft["plan"], draft["notes"], draft["ratios"])
    if journal.exists() and load(journal)["state"] == "published":
        draft = load(plan_path)
        return dict(status="đã cắt", files=0, shifted=draft["shifted"],
                    ratios=draft["ratios"], notes=draft["notes"])

    plan, notes = prepare(ky, source, work, root, old, old_report)
    if old_report is None and report_path.exists():
        old_report = load(report_path)
    original = {row["file"]: row["start"] for row in old["segments"]}
    shifted = [row["file"] for row in plan["segments"]
               if abs(row["start"] - original[row["file"]]) > 2.0005]
    ratios = ratio_outliers(root, plan["segments"])
    save(plan_path, dict(plan=plan, notes=notes, ratios=ratios, shifted=shifted))
    counts = stats(old_report)
    if not shifted:
        return dict(status="khớp", files=0, check=counts, notes=notes, ratios=[])
    # CAT_EP_CAT=1 (Opus 25/11): cắt lại dù kiểm đầu-file không có SAI (lỗi chỉ lộ ở kiem_cuoi, vd 2011-07 m5)
    if counts and not counts["SAI"] and __import__("os").environ.get("CAT_EP_CAT") != "1":
        return dict(status="giữ nguyên, kiểm cũ không có SAI", files=0, check=counts,
                    shifted=shifted, notes=notes, ratios=[])
    # CAT_BO_KIEM_CU=1 (Opus 25/11): kỳ đã có bằng chứng lệch → bỏ bước kiểm bản cắt cũ cho nhanh;
    # bản cắt mới vẫn được verify() kiểm đầy đủ, audio cũ đã sao lưu trong publish().
    if counts is None and __import__("os").environ.get("CAT_BO_KIEM_CU") != "1":
        if dry_run:
            return dict(status="chờ báo cáo kiểm cũ", files=0, shifted=shifted, notes=notes, ratios=[])
        previous_wavs = check.WAV_ROOT
        check.WAV_ROOT = work / "kiem_hien_co"
        try:
            old_report = {"ky": ky, "files": check.process_ky(ky, ff())}
        finally:
            check.WAV_ROOT = previous_wavs
        save(work / "kiem_cu_tu_chay.json", old_report)
        counts = stats(old_report)
        if not counts["SAI"]:
            return dict(status="giữ nguyên, kiểm cũ không có SAI", files=0, check=counts,
                        shifted=shifted, notes=notes, ratios=[])
    if dry_run:
        return dict(status="dry-run", files=0, check=counts, shifted=shifted, notes=notes, ratios=ratios)
    publish(ky, source, work, root, plan)
    return verify(ky, work, plan, notes, ratios)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ky", choices=sorted(check.list_ky()))
    parser.add_argument("--dry-run", action="store_true", help="chỉ tìm mốc và xuất dự kiến vào tmp_I")
    args = parser.parse_args()
    # Opus 25/11: khóa theo kỳ — nếu tiến trình khác còn sống đang giữ khóa thì thoát, không cắt chồng
    lock = WORK / args.ky / "DANG_CHAY.lock"
    if lock.is_file():
        try:
            pid = int(lock.read_text().strip())
            alive = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True,
                                   text=True).stdout.find(str(pid)) >= 0
        except (OSError, ValueError):
            alive = False
        if alive and pid != __import__("os").getpid():
            print(args.ky, json.dumps(dict(status="luồng khác đang chạy", pid=pid), ensure_ascii=False), flush=True)
            return 0
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text(str(__import__("os").getpid()))
    try:
        result = run(args.ky, args.dry_run)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        work = WORK / args.ky
        journal = work / "publication.json"
        if journal.is_file() and load(journal)["state"] == "published":
            draft = load(work / "plan.json")
            result = dict(status="đã cắt, chưa kiểm xong", error=str(exc),
                          files=len(draft["plan"]["segments"]), ratios=draft["ratios"])
        else:
            result = dict(status="bỏ dở", error=str(exc), files=0)
    if not args.dry_run:
        save(WORK / args.ky / "result.json", result)
    print(args.ky, json.dumps(result, ensure_ascii=False), flush=True)
    return int(result["status"] in ("bỏ dở", "đã cắt, còn lỗi kiểm",
                                    "đã cắt, chưa kiểm xong", "chờ báo cáo kiểm cũ"))


if __name__ == "__main__":
    sys.exit(main())
