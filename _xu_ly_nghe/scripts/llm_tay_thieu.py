"""Liệt kê các câu chưa có bản dịch hợp lệ trong các file m*.json."""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from gemini_nghe import check_item, jload

BUILD = HERE.parent / "build"


def main():
    print("Kỳ\tThiếu/Tổng\tID và lỗi")
    total_missing = 0
    for path in sorted((BUILD / "items").glob("n2-*.json")):
        if not re.fullmatch(r"n2-\d{4}-\d{2}", path.stem):
            continue
        exam = jload(path)
        items = [item for md in exam["mondai"] for item in md["items"]]
        candidates = {}
        for chunk in sorted((BUILD / "gemini" / path.stem).glob("m*.json")):
            try:
                for item_id, result in jload(chunk).items():
                    candidates.setdefault(item_id, []).append(result)
            except (OSError, ValueError, AttributeError) as error:
                print(f"{path.stem}\t{chunk.name}: {error}")
        missing = []
        for item in items:
            item_id = item["id"]
            if not item.get("script"):
                missing.append(f"{item_id} (chưa có script)")
                continue
            errors = ["chưa có bản dịch"]
            for candidate in candidates.get(item_id, []):
                result, errors = check_item(item, candidate)
                if result is not None:
                    break
            if errors:
                missing.append(f"{item_id} ({'; '.join(errors)})")
        total_missing += len(missing)
        print(f"{path.stem}\t{len(missing)}/{len(items)}\t{', '.join(missing)}")
    print(f"Tổng: {total_missing} câu thiếu")


if __name__ == "__main__":
    main()
