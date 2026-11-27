"""Sửa tay một ranh giới cắt (Opus 25/11/2026), dùng lại encode() của cat_theo_moc.

  sua_ranh_gioi.py <ky> start <file> <giay>         : đổi start của <file> (nối liền với file trước nếu có)
  sua_ranh_gioi.py <ky> bien <fileA> <fileB> <giay> : ranh giới A|B (A.end = B.start = giay)
  sua_ranh_gioi.py <ky> end <file> <giay>           : đổi end của <file> (dùng cho file cuối, Haiku 25/11)

Mã hóa lại các file bị ảnh hưởng từ mp3 gốc, cập nhật segments.json (+ items dur/answer_gap).
answer_gap = độ dài lặng cuối file (≤ 12 s) đo bằng silencedetect trên đoạn gốc. Sao lưu trước khi ghi.
"""
import json, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cat_theo_moc as C  # noqa: E402
from run_ky import BUILD, WEB, inputs  # noqa: E402
from segment_audio import ff  # noqa: E402


def trailing_silence(source, start, dur):
    r = subprocess.run([ff(), "-nostdin", "-nostats", "-ss", str(start), "-t", str(dur), "-i", str(source),
                        "-af", "silencedetect=noise=-35dB:d=0.8", "-f", "null", "-"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace")
    last_start, last_end = None, None
    for line in r.stderr.splitlines():
        if "silence_start:" in line:
            last_start = float(line.split("silence_start:")[1].split()[0]); last_end = None
        elif "silence_end:" in line:
            last_end = float(line.split("silence_end:")[1].split()[0])
    # lặng cuối: chưa có silence_end, hoặc silence_end trùng cuối đoạn (ffmpeg mới in cả ở EOF)
    if last_start is not None and (last_end is None or last_end >= dur - 0.25):
        return round(min(12.0, dur - last_start), 3)
    return 0.0


def main():
    ky, mode = sys.argv[1], sys.argv[2]
    dest = BUILD / ky
    segp = dest / "segments.json"
    plan = json.loads(segp.read_text(encoding="utf-8"))
    rows = {r["file"]: r for r in plan["segments"]}
    order = [r["file"] for r in plan["segments"]]
    if mode == "start":
        f, t = sys.argv[3], float(sys.argv[4])
        changed = [f]
        rows[f]["start"] = t
        i = order.index(f)
        if i > 0 and t < rows[order[i - 1]]["end"]:
            rows[order[i - 1]]["end"] = t; changed.append(order[i - 1])
    elif mode == "end":  # (Haiku 25/11) đổi END của file (thường là file cuối đề)
        f, t = sys.argv[3], float(sys.argv[4])
        changed = [f]
        rows[f]["end"] = t
    else:
        a, b, t = sys.argv[3], sys.argv[4], float(sys.argv[5])
        rows[a]["end"] = t; rows[b]["start"] = t; changed = [a, b]
    source = inputs(ky)[2]
    bak = BUILD / "tmp_I" / "sua_tay" / ky
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(segp, bak / "segments.json")
    items_p = BUILD / "items" / f"n2-{ky}.json"
    shutil.copy2(items_p, bak / items_p.name)
    stage = bak / "stage"; stage.mkdir(exist_ok=True)
    for f in changed:
        r = rows[f]
        r["start"] = round(r["start"], 3); r["end"] = round(r["end"], 3)
        r["dur"] = round(r["end"] - r["start"], 3)
        r["answer_gap"] = trailing_silence(source, r["start"], r["dur"])
        shutil.copy2(WEB / "audio" / ky / f, bak / f)
        C.encode(source, stage, r)
        (stage / f).replace(WEB / "audio" / ky / f)
        print(f, r)
    # tính lại các đoạn bỏ (giống make_plan): khoảng hở giữa các segment + phần sau segment cuối
    discard, prev = [], 0
    for r in sorted(plan["segments"], key=lambda r: r["start"]):
        if r["start"] > prev:
            discard.append([prev, r["start"]])
        prev = max(prev, r["end"])
    if prev < plan["source_duration"]:
        discard.append([prev, plan["source_duration"]])
    plan["discarded"] = discard
    segp.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    root = json.loads(items_p.read_text(encoding="utf-8"))
    for md in root["mondai"]:
        for it in md["items"]:
            fn = Path(it["audio"]).name
            if fn in changed:
                it["dur"] = rows[fn]["dur"]; it["answer_gap"] = rows[fn]["answer_gap"]
    items_p.write_text(json.dumps(root, ensure_ascii=False, indent=1), encoding="utf-8")
    print("xong", ky, changed)


if __name__ == "__main__":
    main()
