"""Do va phan loai khuon doc audio JLPT N2, chi doc audio goc."""
import argparse
import concurrent.futures
import json
import re
import statistics
import sys
import time
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cat_theo_moc as cat
import kiem_moc_cat as check
from run_ky import BUILD, inputs, save

# Nguong gan kieu, de sua khi doi quy tac.
FULL_GUIDES = 4
FULL_RATIO = 0.8
NUMBER_RATIO_B = 0.6
OUT = BUILD / "phan_loai"
WAV = OUT / "wav"
OUTSIDE = re.compile(r"チャンネル|登録|動画|ご視聴|YouTube|字幕", re.I)
TWO_Q = re.compile(r"2つの質問|質問[１２12]")


def read(path):
    return json.loads(path.read_bytes().decode("utf-8-sig", errors="replace"))


def text_of(rows):
    return "".join(r.get("text", "") for r in rows)


def probe_tags(text):
    n = cat.normalize(text)
    tags = []
    for m in re.finditer(r"問題([1-5])", n):
        tags.append(f"MONDAI:{m.group(1)}")
    # norm() from kiem_moc_cat maps Arabic, kanji and spoken hiragana forms.
    z = check.norm(n)
    tags.extend(f"SO:{k}" for k in re.findall(r"(?<!\d)(\d{1,2})番(?!目|線|号|街|地)", z))
    if cat.INSTRUCTION.search(n): tags.append("HD")
    if re.search(r"例題|例(?:[。:：、]|$)", n): tags.append("VD")
    if cat.ANNOTATION.search(n): tags.append("CHUONG")
    if cat.END.search(n): tags.append("HET")
    if TWO_Q.search(n): tags.append("HAI_CH")
    if OUTSIDE.search(n): tags.append("NGOAI")
    if not n.strip(): tags.append("RONG")
    return list(dict.fromkeys(tags))


def run_whisper(wavs, log_path):
    cmd = [str(check.WHISPER), "-m", str(check.MODEL), "-l", "ja", "-t", "2",
           "-ng", "-np", "-oj", "-ac", "624", "-bs", "1", "-bo", "1", "-nf"]
    for w in wavs: cmd.extend(("-f", str(w)))
    with log_path.open("w", encoding="utf-8") as log:
        import subprocess
        subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)


def transcribe_cached(source, folder, jobs, log_name):
    """jobs are (key, start, duration, wav-path); one whisper batch per call."""
    import subprocess
    folder.mkdir(parents=True, exist_ok=True)
    missing = []
    for key, start, dur, wav in jobs:
        jp = Path(str(wav) + ".json")
        if not jp.exists():
            if not wav.exists(): cat.extract(source, wav, start, dur)
            missing.append((key, start, dur, wav))
    if missing:
        run_whisper([j[3] for j in missing], folder / log_name)
    results = {}
    for key, start, dur, wav in jobs:
        results[key] = check.read_whisper_json(wav)
    return results


def transcribe_long(source, folder, key, start, dur):
    wav = folder / f"{key}.wav"
    jp = Path(str(wav) + ".json")
    if not jp.exists():
        if not wav.exists(): cat.extract(source, wav, start, dur)
        run_whisper([wav], folder / f"{key}.log")
    data = read(jp)
    rows = []
    for row in data.get("transcription", []):
        off = row.get("offsets", {})
        # whisper.cpp JSON offsets are milliseconds relative to the clip.
        t = start + float(off.get("from", 0)) / 1000
        rows.append({"t": round(t, 2), "text": row.get("text", "").strip()})
    return rows


def non_silent_after(t, duration, gaps):
    silent = sum(max(0.0, min(duration, b) - max(t, a)) for a, b in gaps)
    return round(max(0.0, duration - t - silent), 2)


def process(ky):
    started = time.monotonic()
    source = inputs(ky)[2]
    work = BUILD / "tmp_I" / ky
    sil = cat.detect(source, work)
    duration, gaps = float(sil["duration"]), [tuple(map(float, x)) for x in sil["gaps"]]
    folder = WAV / ky
    points = sorted({0.0, *(b for a, b in gaps if b - a >= 3.0 and b < duration - 7)})
    jobs = [(round(t * 1000), t, min(7.0, duration-t), folder / f"{round(t*1000)}.wav") for t in points]
    texts = transcribe_cached(source, folder, jobs, "whisper.log")
    head = transcribe_long(source, folder, "head", 0.0, min(120.0, duration))
    tail_start = max(0.0, duration - 120.0)
    tail = transcribe_long(source, folder, "tail", tail_start, min(120.0, duration))
    itemroot = read(BUILD / "items" / f"n2-{ky}.json")
    expected = {str(int(g["n"])): len(g["items"]) for g in itemroot["mondai"]}
    probes = []
    for key, t, _dur, _wav in jobs:
        raw = texts[key]
        probes.append({"t": round(t, 2), "gap": 0.0 if t == 0 else round(next((b-a for a,b in gaps if abs(b-t)<.002),0),2),
                       "text": raw, "tags": probe_tags(raw)})
    # Ghép SO theo thứ tự phát; heading chuyển section, SO:1 có thể tự mở section kế.
    found = set(); section = 1; last_num = 0
    guide_sections = set(); example_sections = set(); twoq_seen = False
    for p in probes:
        heads = [int(x.split(":")[1]) for x in p["tags"] if x.startswith("MONDAI:")]
        if heads:
            section = heads[-1]; last_num = 0
        if "HD" in p["tags"]: guide_sections.add(section)
        if "VD" in p["tags"]: example_sections.add(section)
        if section == 5 and "HAI_CH" in p["tags"]: twoq_seen = True
        nums = [int(x.split(":")[1]) for x in p["tags"] if x.startswith("SO:")]
        for num in nums:
            if num == 1 and last_num > 1 and section < 5:
                # Dùng mốc đọc số để chuyển mục ở các bản thiếu heading.
                section += 1; last_num = 0
            if str(section) in expected and 1 <= num <= expected[str(section)] and num > last_num:
                found.add((section, num)); last_num = num
    total = sum(expected.values())
    ratio = len(found) / total if total else 0.0
    missing = [f"m{n}-{i}" for n, count in expected.items() for i in range(1, count+1) if (int(n),i) not in found]
    feature_head = "".join(r["text"] for r in head)
    head_outside = bool(OUTSIDE.search(feature_head))
    pre_exam_outside = bool(head and OUTSIDE.search(feature_head) and
                            min((r["t"] for r in head if OUTSIDE.search(r["text"])), default=999) <
                            min((p["t"] for p in probes if any(x.startswith("MONDAI:") or x.startswith("SO:") for x in p["tags"])), default=999))
    feature_tail = "".join(r["text"] for r in tail)
    tail_outside = bool(OUTSIDE.search(feature_tail))
    head_text = "".join(r["text"] for r in head)
    first_exam = min((r["t"] for r in head if re.search(r"問題[1１]|(?:一|1)番", check.norm(cat.normalize(r["text"])))), default=120.0)
    pre_exam_lines = [r for i, r in enumerate(head) if r["t"] < first_exam and OUTSIDE.search(r["text"])]
    pre_exam_s = sum(max(0.0, min(first_exam, head[i+1]["t"] if i+1 < len(head) else 120.0)-r["t"])
                     for i, r in enumerate(head) if r in pre_exam_lines)
    pre_exam_outside = pre_exam_s >= 10
    early = [p for p in probes if p["t"] < 120]
    has_1 = "問題1" in check.norm(cat.normalize(head_text)) or any("MONDAI:1" in p["tags"] for p in early)
    has_guide = bool(cat.INSTRUCTION.search(cat.normalize(head_text))) or any("HD" in p["tags"] for p in early)
    starts_with_number = any("SO:1" in p["tags"] for p in early[:3])
    intro = "ngoai_de" if pre_exam_outside else ("chuan" if has_1 and has_guide else ("vao_thang" if starts_with_number else "chuan"))
    mondai = {str(n): any(f"MONDAI:{n}" in p["tags"] for p in probes) for n in range(1,6)}
    guides = {str(n): n in guide_sections for n in range(1,6)}
    examples = {str(n): n in example_sections for n in range(1,6)}
    ends = [p["t"] for p in probes if "HET" in p["tags"]]
    het = max(ends) if ends else None
    cutoff = het if het is not None else (max((r["t"] for r in tail), default=duration))
    trailing = non_silent_after(cutoff, duration, gaps)
    alltext = "".join(p["text"] for p in probes)
    spoken_alt = bool(re.search(r"[一二三四五六七八九十]|いちばん|にばん|さんばん|よんばん|ごばん|ろくばん|ななばん|はちばん|きゅうばん|じゅうばん", alltext))
    has_bell = any("CHUONG" in p["tags"] for p in probes)
    twoq = twoq_seen
    guide_count = sum(guides.values())
    kind = "A" if guide_count >= FULL_GUIDES and ratio >= FULL_RATIO else ("B" if guide_count <= 1 and ratio >= NUMBER_RATIO_B else ("C" if ratio < NUMBER_RATIO_B else "M"))
    head_outside_s = 0.0
    for i, row in enumerate(head):
        if OUTSIDE.search(row["text"]):
            next_t = head[i+1]["t"] if i+1 < len(head) else min(120.0, duration)
            head_outside_s += max(0.0, min(120.0, next_t) - row["t"])
    tail_outside_s = 0.0
    for i, row in enumerate(tail):
        if OUTSIDE.search(row["text"]):
            next_t = tail[i+1]["t"] if i+1 < len(tail) else duration
            tail_outside_s += max(0.0, next_t - row["t"])
    sub = (["+NGOAI"] if head_outside_s >= 10 or tail_outside_s >= 10 else [])
    if twoq: sub.append("+2Q")
    if spoken_alt: sub.append("+KANJI")
    if has_bell: sub.append("+CHUONG")
    report = {"ky":ky,"duration":round(duration,2),"expected":expected,
      "gaps":{"n_ge_3s":sum(b-a>=3 for a,b in gaps),"n_ge_8s":sum(b-a>=8 for a,b in gaps),"median_ge_3s":round(statistics.median([b-a for a,b in gaps if b-a>=3]),2) if any(b-a>=3 for a,b in gaps) else 0.0},
      "head":head,"tail":tail,"probes":probes,
      "features":{"mo_dau":intro,"mondai_doc":mondai,"huong_dan":guides,"vi_du":examples,"so_cau_doc_ty_le":round(ratio,3),"so_cau_thieu":missing,"so_kanji_hira":spoken_alt,"chuong":has_bell,"het_tai":round(het,2) if het is not None else None,"duoi_ngoai_de_s":tail_outside_s if tail_outside_s >= 10 else (trailing if het is not None else 0.0),"dau_ngoai_de_s":round(pre_exam_s,2),"m5_hai_cau_hoi":twoq},
      "kieu":kind,"kieu_phu":sub,"ghi_chu":[]}
    OUT.mkdir(parents=True, exist_ok=True); save(OUT / f"{ky}.json", report)
    print(f"Xong {ky}: {time.monotonic()-started:.1f}s", flush=True)
    return report


def summary():
    rows=[]
    for path in sorted(OUT.glob("????-??.json")):
        try: rows.append(read(path))
        except (ValueError, OSError): continue
    lines=["| ky | kiểu | kiểu phụ | mở đầu | 問題 có đọc | hướng dẫn | 例 | tỷ lệ số câu | câu thiếu | het_tai | đuôi ngoài đề s |",
           "|---|---|---|---|---|---|---|---:|---|---:|---:|"]
    for r in rows:
        f=r["features"]
        show=lambda d: ",".join(k for k,v in d.items() if v) or "—"
        lines.append(f"| {r['ky']} | {r['kieu']} | {', '.join(r['kieu_phu']) or '—'} | {f['mo_dau']} | {show(f['mondai_doc'])} | {show(f['huong_dan'])} | {show(f['vi_du'])} | {f['so_cau_doc_ty_le']:.3f} | {', '.join(f['so_cau_thieu']) or '—'} | {f['het_tai'] if f['het_tai'] is not None else '—'} | {f['duoi_ngoai_de_s']:.1f} |")
    counts={k:sum(r["kieu"]==k for r in rows) for k in "ABCM"}
    lines += ["", "Đếm kiểu: " + " | ".join(f"{k}: {v}" for k,v in counts.items())]
    (OUT / "tong_hop.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ky",nargs="*",choices=None)
    ap.add_argument("--all",action="store_true")
    ap.add_argument("--jobs",type=int,default=2)
    a=ap.parse_args(); valid=check.list_ky()
    if a.jobs<1: ap.error("--jobs phải >= 1")
    if a.all == bool(a.ky): ap.error("chọn danh sách kỳ hoặc --all")
    kys=valid if a.all else a.ky
    bad=[k for k in kys if k not in valid]
    if bad: ap.error("kỳ không hợp lệ: "+", ".join(bad))
    OUT.mkdir(parents=True,exist_ok=True); WAV.mkdir(parents=True,exist_ok=True)
    errors=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        futures={pool.submit(process,k):k for k in kys}
        for fut in concurrent.futures.as_completed(futures):
            try: fut.result()
            except Exception as exc:
                errors.append((futures[fut], exc))
    summary()
    if errors:
        for ky, exc in errors: print(f"Lỗi {ky}: {exc}", file=sys.stderr)
        raise SystemExit(1)

if __name__=="__main__": main()
