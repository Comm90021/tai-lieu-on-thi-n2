import html
import json
import os
import re
import sys
import time
import urllib.request

ROOT_ID = "1Gh1A9KASgurEu1-EEYswxyTN7f8ABz-9"
OUT = r"d:\N2\_xu_ly_nghe\raw\manifest.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def fetch(folder_id):
    url = "https://drive.google.com/embeddedfolderview?id=" + folder_id
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", errors="replace")


def list_entries(folder_id):
    time.sleep(1.0)
    page = fetch(folder_id)
    entries = []
    chunks = page.split('class="flip-entry" id="entry-')[1:]
    for ch in chunks:
        m_href = re.search(r'drive\.google\.com/(drive/folders|file/d)/([\w-]+)', ch)
        m_title = re.search(r'flip-entry-title">(.*?)</div>', ch, re.S)
        if not m_href or not m_title:
            continue
        kind = "folder" if m_href.group(1) == "drive/folders" else "file"
        name = html.unescape(m_title.group(1)).strip()
        entries.append({"kind": kind, "id": m_href.group(2), "name": name})
    return entries


def norm_ky(folder_name):
    m = re.search(r"N2\s*(\d{1,2})[-.](\d{4})", folder_name)
    if not m:
        return None
    month, year = int(m.group(1)), int(m.group(2))
    return f"{year}-{month:02d}"


def main():
    root = list_entries(ROOT_ID)
    answer = None
    folders = []
    for e in root:
        if e["kind"] == "file" and e["name"].upper().startswith("ĐÁP ÁN") or \
           (e["kind"] == "file" and "ĐÁP ÁN" in e["name"].upper()):
            answer = e
        elif e["kind"] == "folder":
            folders.append(e)
    if answer is None:
        print("WARN: khong tim thay file dap an o goc")

    exams = []
    for f in folders:
        ky = norm_ky(f["name"])
        if ky is None:
            print("WARN: bo qua thu muc khong nhan dien duoc ky:", f["name"])
            continue
        mp3, scripts, des, other = [], [], [], []
        for e in list_entries(f["id"]):
            if e["kind"] != "file":
                continue
            low = e["name"].lower()
            item = {"name": e["name"], "id": e["id"]}
            if low.endswith(".rar"):
                continue
            if low.endswith(".mp3"):
                mp3.append(item)
            elif low.endswith(".pdf") and "script" in low:
                scripts.append(item)
            elif low.endswith(".pdf") and "đáp án" not in low and "dap an" not in low:
                d = dict(item)
                d["update"] = "update" in low
                des.append(d)
            else:
                other.append(item)
        exams.append({
            "ky": ky,
            "exam_id": "n2-" + ky,
            "folder_name": f["name"],
            "folder_id": f["id"],
            "mp3": mp3[0] if len(mp3) == 1 else (mp3 or None),
            "script_pdf": scripts,
            "de_pdf": des,
            "other": other,
        })

    exams.sort(key=lambda x: x["ky"], reverse=True)
    manifest = {
        "answer_pdf": {"name": answer["name"], "id": answer["id"]} if answer else None,
        "exams": exams,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    print(f"So ky: {len(exams)}")
    print(f"{'ky':<9}{'mp3':<6}{'script':<8}{'de':<6}{'other':<7}problems")
    problems_total = 0
    for x in exams:
        mp3_n = 1 if isinstance(x["mp3"], dict) else (len(x["mp3"]) if x["mp3"] else 0)
        probs = []
        if mp3_n != 1:
            probs.append(f"mp3={mp3_n}")
        if not x["script_pdf"]:
            probs.append("thieu script")
        if not x["de_pdf"]:
            probs.append("thieu de")
        problems_total += len(probs)
        print(f"{x['ky']:<9}{mp3_n:<6}{len(x['script_pdf']):<8}{len(x['de_pdf']):<6}"
              f"{len(x['other']):<7}{'; '.join(probs)}")
    print("Tong so ky:", len(exams), "| so van de:", problems_total)
    print("Manifest:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
