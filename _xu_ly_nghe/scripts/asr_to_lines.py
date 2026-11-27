"""Convert whisper.cpp JSON to timestamped Japanese lines and print exam cues."""

import argparse
import json
import math
import re
import unicodedata
from pathlib import Path


DIGITS = "〇一二三四五六七八九"
NUMBER = r"(?:[0-9]{1,2}|[〇零一二三四五六七八九十]{1,3})"
CUE = re.compile(
    rf"(?:^|[。！？!?、,.]\s*)(?:第\s*)?"
    rf"(?:問題\s*(?P<section>{NUMBER})(?![0-9〇零一二三四五六七八九十])"
    rf"|(?P<item>{NUMBER})\s*番(?=$|[\s。、.！!？?：:]))"
)
OUTRO = re.compile(
    r"(?:最後まで)?(?:ご|御)?視聴(?:いただき|頂き)?"
    r"(?:誠に)?ありがとうございま(?:した|す)"
    r"|チャンネル登録(?:と高評価)?(?:を)?お願いします"
)
ANNOTATION = re.compile(r"(?:[♪♫♬\s]+|\[(?:音楽|拍手|無音|MUSIC|BLANK_AUDIO)\])", re.I)


def normalized(text):
    return unicodedata.normalize("NFKC", text)


def compact(text):
    return re.sub(r"[\W_]+", "", normalized(text)).casefold()


def number(text):
    if text.isdecimal():
        return int(text)
    text = text.replace("零", "〇")
    if "十" in text:
        tens, units = text.split("十", 1)
        if len(tens) > 1 or len(units) > 1:
            return 0
        return 10 * (DIGITS.index(tens) if tens else 1) + (DIGITS.index(units) if units else 0)
    return int("".join(str(DIGITS.index(ch)) for ch in text))


def cues(text):
    for match in CUE.finditer(normalized(text)):
        section = match["section"]
        value = number(section or match["item"])
        if section and 1 <= value <= 5:
            yield "section", value
        elif not section and 1 <= value <= 20:
            yield "item", value


def markers(lines):
    section = None
    for line in lines:
        for kind, value in cues(line["text"]):
            if kind == "section":
                section = value
            yield section, value if kind == "item" else None, line["start"]


def seconds(segment, side):
    if "offsets" in segment:  # whisper.cpp milliseconds
        return float(segment["offsets"][side]) / 1000
    if "timestamps" in segment:
        hours, minutes, rest = segment["timestamps"][side].replace(",", ".").split(":")
        return int(hours) * 3600 + int(minutes) * 60 + float(rest)
    return float(segment["start" if side == "from" else "end"])


def join_text(left, right):
    separator = " " if left[-1:].isascii() and right[:1].isascii() else ""
    return left + separator + right


def short(line):
    return len(compact(line["text"])) < 5 or line["end"] - line["start"] < 0.65


def clean_lines(segments):
    lines = []
    pending = None
    for segment in segments:
        start, end = seconds(segment, "from"), seconds(segment, "to")
        if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end):
            continue
        text = " ".join(segment["text"].split())
        key = compact(text)
        if not key or OUTRO.fullmatch(key) or ANNOTATION.fullmatch(text):
            continue
        repeated = re.fullmatch(r"(.{2,45}?)(?:[。、！？!?\s]*\1){3,}[。、！？!?\s]*", text)
        if repeated:
            text = repeated[1]
            key = compact(text)
            if OUTRO.fullmatch(key):
                continue
        line = {"start": round(start, 3), "end": round(end, 3), "text": text}
        if pending and key == compact(pending["text"]) and start < pending["end"] - 0.15:
            continue
        if pending and start - pending["end"] <= 1.1 and not list(cues(text)):
            if short(pending) and not list(cues(pending["text"])):
                line["start"] = pending["start"]
                line["end"] = max(pending["end"], line["end"])
                line["text"] = join_text(pending["text"], text)
                pending = line
                continue
            if short(line) and not list(cues(pending["text"])):
                pending["end"] = max(pending["end"], line["end"])
                pending["text"] = join_text(pending["text"], text)
                continue
        if pending:
            lines.append(pending)
        pending = line
    if pending:
        lines.append(pending)
    return lines


def timestamp(value):
    minutes, seconds_part = divmod(round(value * 1000), 60_000)
    return f"{minutes:02}:{seconds_part // 1000:02}.{seconds_part % 1000:03}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON exported by whisper.cpp")
    parser.add_argument("output", type=Path, nargs="?", help="Defaults to lines.json beside input")
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8-sig"))
    segments = payload["transcription"] if "transcription" in payload else payload["segments"]
    lines = clean_lines(segments)
    if not lines:
        parser.exit(1, "No timestamped speech found.\n")
    found = list(markers(lines))
    output = args.output or args.input.with_name("lines.json")
    temp = output.with_suffix(output.suffix + ".tmp")
    temp.write_text(json.dumps(lines, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(output)
    print(f"{output} ({len(lines)} lines)")
    for section, item, start in found:
        label = f"問題{section}" if section else ""
        if item is not None:
            label = f"{label} {item}番".strip()
        print(f"{timestamp(start)}  {label}")


if __name__ == "__main__":
    main()
