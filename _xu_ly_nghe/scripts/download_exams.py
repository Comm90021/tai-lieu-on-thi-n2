import json
import os
import subprocess
import sys
import time

RAW = r"d:\N2\_xu_ly_nghe\raw"
MANIFEST = os.path.join(RAW, "manifest.json")
TOOLS = r"d:\N2\_xu_ly_nghe\tools.json"
LOG = os.path.join(RAW, "download_log.tsv")
URL = "https://drive.usercontent.google.com/download?id={}&export=download&confirm=t"


def ensure_log():
    if not os.path.exists(LOG):
        with open(LOG, "w", encoding="utf-8") as fh:
            fh.write("ky\tfile\tbytes\tstatus\n")


def log_row(ky, fname, nbytes, status):
    ensure_log()
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(f"{ky}\t{fname}\t{nbytes}\t{status}\n")


def download(file_id, dest):
    time.sleep(1.0)
    cmd = ["curl.exe", "-L", "-fsS", "--retry", "3", "-o", dest, URL.format(file_id)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return False, f"curl exit {r.returncode}: {r.stderr.strip()[:200]}"
    return True, ""


def check_file(path, kind):
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        head = fh.read(4)
        fh.seek(0)
        sample = fh.read(2048).lower()
    if b"<html" in sample or b"<!doctype html" in sample:
        return False, size, "tra ve HTML (trang canh bao Google), khong phai file"
    if kind == "pdf":
        if head != b"%PDF":
            return False, size, "magic khong phai %PDF"
        if size <= 100 * 1024:
            return False, size, "pdf <= 100 KB"
    else:
        ok_magic = head[:3] == b"ID3" or (head[0:1] == b"\xff" and head[1:2] in (b"\xfb", b"\xf3", b"\xf2"))
        if not ok_magic:
            return False, size, "magic khong phai mp3"
        if size <= 10 * 1024 * 1024:
            return False, size, "mp3 <= 10 MB"
    return True, size, "ok"


def probe_mp3(ffprobe, path):
    cmd = [ffprobe, "-v", "error", "-show_entries",
           "format=duration,bit_rate:stream=codec_name,channels,sample_rate",
           "-of", "json", path]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return {"error": r.stderr.strip()[:300]}
    d = json.loads(r.stdout)
    s = (d.get("streams") or [{}])[0]
    f = d.get("format") or {}
    return {
        "duration_s": float(f.get("duration", 0)),
        "bitrate_bps": int(f.get("bit_rate", 0) or 0),
        "channels": s.get("channels"),
        "sample_rate": s.get("sample_rate"),
        "codec": s.get("codec_name"),
    }


def main(argv):
    kys = [a for a in argv if not a.startswith("--")]
    with open(MANIFEST, encoding="utf-8") as fh:
        man = json.load(fh)
    with open(TOOLS, encoding="utf-8-sig") as fh:
        ffprobe = json.load(fh)["ffprobe"]

    jobs = []  # (ky, dir, name, id, kind)
    if "--answer" in argv:
        ans = man["answer_pdf"]
        jobs.append(("_dap_an", os.path.join(RAW, "_dap_an"), ans["name"], ans["id"], "pdf"))
    exams = {e["ky"]: e for e in man["exams"]}
    for ky in kys:
        e = exams[ky]
        d = os.path.join(RAW, ky)
        jobs.append((ky, d, e["mp3"]["name"], e["mp3"]["id"], "mp3"))
        for s in e["script_pdf"]:
            jobs.append((ky, d, s["name"], s["id"], "pdf"))
        for x in e["de_pdf"]:
            jobs.append((ky, d, x["name"], x["id"], "pdf"))

    results = []
    for ky, d, name, fid, kind in jobs:
        os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, name)
        ok, err = download(fid, dest)
        if not ok:
            log_row(ky, name, 0, "loi: " + err)
            results.append((ky, name, 0, "LOI", err, None))
            continue
        good, size, msg = check_file(dest, kind)
        extra = None
        if good and kind == "mp3":
            extra = probe_mp3(ffprobe, dest)
        status = "ok" if good else "loi: " + msg
        log_row(ky, name, size, status)
        results.append((ky, name, size, "OK" if good else "LOI", msg, extra))

    print(f"{'ky':<9}{'MB':>8}  {'st':<4} file | ghi chu / mp3")
    for ky, name, size, st, msg, extra in results:
        extra_s = ""
        if extra:
            if "error" in extra:
                extra_s = " | ffprobe loi: " + extra["error"]
            else:
                extra_s = (f" | {extra['duration_s']:.1f}s, {extra['bitrate_bps']//1000} kbps, "
                           f"{extra['channels']} ch, {extra['sample_rate']} Hz, {extra['codec']}")
        print(f"{ky:<9}{size/1048576:>8.2f}  {st:<4} {name} | {msg}{extra_s}")
    bad = [r for r in results if r[3] != "OK"]
    print(f"Tong: {len(results)} file, loi: {len(bad)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
