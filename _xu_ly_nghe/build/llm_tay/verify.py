"""Verify the hand-written responses and the merged translations."""

from collections import Counter
from pathlib import Path
import re
import sys

cache = Path(__file__).resolve().parent
build = cache.parent
sys.path.insert(0, str(build.parent / "scripts"))
sys.dont_write_bytecode = True
from gemini_nghe import check_item, jload

exams = ["2025-12", "2023-07", "2019-12", "2019-07", "2018-07", "2013-12",
         "2012-12", "2010-12", "2011-12", "2018-12"]
paths = sorted((cache / "gemini_nghe").glob("*.out.txt"))
answered = {}
for path in paths:
    for entry in jload(path):
        answered[entry["id"]] = entry

counts = Counter()
for date in exams:
    exam_id = f"n2-{date}"
    exam = jload(build / "items" / f"{exam_id}.json")
    combined = build / "gemini" / f"{exam_id}.vi.json"
    merged = jload(combined) if combined.exists() else {}
    absent = []
    for md in exam["mondai"]:
        for item in md["items"]:
            item_id = item["id"]
            if item_id not in merged:
                absent.append(item_id)
                continue
            if item_id not in answered:
                continue
            checked, errors = check_item(item, merged[item_id])
            if errors:
                print(item_id, errors)
                continue
            quote_text = [line["ja"] for line in item["script"]]
            for quote in re.findall(r"「([^」]+)」", checked["explain_vi"]):
                if not any(quote in line for line in quote_text):
                    print(item_id, "Trích dẫn không khớp:", quote)
            if not re.search(rf"đáp án đúng là phương án số {item['answer']}\b", checked["explain_vi"], re.I):
                print(item_id, "Thiếu câu nêu đáp án")
            expected = [n for n in range(1, len(item["options"]) + 1) if n != item["answer"]]
            traps = list(map(int, re.findall(r"^Phương án (\d+):", checked["traps_vi"], re.M)))
            if traps != expected:
                print(item_id, "Phương án nhiễu:", traps, "cần:", expected)
            counts[date] += 1
    print(date, f"dịch mới {counts[date]}", f"thiếu trong bản gộp {len(absent)}", ", ".join(absent))

asr_count = len(list((cache / "asr_to_script").glob("*.out.txt")))
print(f"Prompt: {asr_count} ASR + {len(paths)} dịch")
exam = jload(build / "items" / "n2-2025-12.json")
for md in exam["mondai"]:
    cache_path = build / "asr_script" / "2025-12" / f"m{md['n']}.json"
    sections = jload(cache_path)
    for item in md["items"]:
        if item.get("script_asr") and sections[item["id"]]["script"] != item["script"]:
            print(item["id"], "Script trong items khác script đã kiểm")
print(f"2025-12 status.script = {exam['status']['script']}")
