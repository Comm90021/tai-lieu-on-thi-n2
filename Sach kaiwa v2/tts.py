"""Đọc bài kaiwa (bai\\<id>.json) thành mp3 bằng edge-tts.

Dùng:
  py -I -X utf8 "d:\\N2\\Sach kaiwa v2\\tts.py" [id ...] [--bai-dir DIR] [--audio-dir DIR]
  (không đối số = mọi file bai\\*.json)

Đầu ra: audio\\<id>\\h<ii>.mp3 (lượt hội thoại), b<j>_sgk.mp3 / b<j>_tn.mp3 / b<j>_kheo.mp3 (ba tầng),
        audio\\<id>\\manifest.json {tên file: "giọng|pitch|chuỗi đã đọc"}.
"""
import argparse
import asyncio
import glob
import json
import os
import site
import sys

# Chạy với -I nên user site-packages không có trên sys.path; thêm vào tay.
sys.path.insert(0, site.getusersitepackages())
import edge_tts  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_PAR = 4
RETRIES = 3
TANG_VOICE = "ja-JP-NanamiNeural"
PREFER = ("ja-JP-NanamiNeural", "ja-JP-KeitaNeural")


def log(msg):
    print(msg, flush=True)


async def load_voices():
    """Trả về {"nu": [giọng nữ ja-JP...], "nam": [giọng nam ja-JP...]}, giọng ưu tiên đứng trước."""
    vs = await edge_tts.list_voices()
    ja = [v for v in vs if v["Locale"].startswith("ja-JP")]

    def key(v):
        n = v["ShortName"]
        return (PREFER.index(n) if n in PREFER else len(PREFER), n)

    out = {"nu": [], "nam": []}
    for v in sorted(ja, key=key):
        if v["Gender"] == "Female":
            out["nu"].append(v["ShortName"])
        elif v["Gender"] == "Male":
            out["nam"].append(v["ShortName"])
    return out


def assign_voices(chars, voices):
    """{ten: (giọng, pitch)}. Người cùng giới thứ hai trở đi dùng giọng đầu + pitch ±10Hz nếu thiếu giọng."""
    res = {}
    count = {"nu": 0, "nam": 0}
    for c in chars:
        g = c.get("gioi")
        if g not in voices:
            raise ValueError(f"gioi không hợp lệ: {c.get('ten')} -> {g!r}")
        pool = voices[g]
        if not pool:
            raise ValueError(f"không có giọng ja-JP cho giới {g}")
        k = count[g]
        count[g] += 1
        if k < len(pool):
            res[c["ten"]] = (pool[k], "+0Hz")
        else:
            res[c["ten"]] = (pool[0], "+10Hz" if g == "nu" else "-10Hz")
    return res


def build_tasks(bai, voices):
    """Danh sách (tên file, text, giọng, pitch). Ba tầng luôn đọc bằng Nanami."""
    speakers = assign_voices(bai.get("nhan_vat", []), voices)
    tasks = []
    for i, lt in enumerate(bai.get("hoi_thoai", []), 1):
        ten = lt.get("nguoi")
        if ten not in speakers:
            raise ValueError(f"hoi_thoai[{i}].nguoi không khớp nhan_vat: {ten!r}")
        voice, pitch = speakers[ten]
        tasks.append((f"h{i:02d}.mp3", lt.get("ja", ""), voice, pitch))
    for j, bt in enumerate(bai.get("ba_tang", [])[:3], 1):
        tasks.append((f"b{j}_sgk.mp3", bt.get("sgk", ""), TANG_VOICE, "+0Hz"))
        tasks.append((f"b{j}_tn.mp3", bt.get("tu_nhien", ""), TANG_VOICE, "+0Hz"))
        tasks.append((f"b{j}_kheo.mp3", bt.get("kheo", ""), TANG_VOICE, "+0Hz"))
    return tasks


def remove_quietly(path):
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


async def synth(text, voice, pitch, path):
    """Ghi vào file tạm rồi đổi tên; thử lại RETRIES lần."""
    tmp = path + ".tmp"
    last = None
    for attempt in range(1, RETRIES + 1):
        try:
            await edge_tts.Communicate(text, voice, pitch=pitch).save(tmp)
            if os.path.getsize(tmp) <= 0:
                raise RuntimeError("file rỗng")
            os.replace(tmp, path)
            return
        except Exception as e:  # noqa: BLE001
            last = e
            remove_quietly(tmp)
            if attempt < RETRIES:
                await asyncio.sleep(2 * attempt)
    raise last


async def run_bai(json_path, audio_root, voices, sem, stats):
    bid = os.path.splitext(os.path.basename(json_path))[0]
    try:
        with open(json_path, encoding="utf-8-sig") as f:
            bai = json.load(f)
    except (OSError, ValueError) as e:
        log(f"[CẢNH BÁO] bỏ qua {json_path}: JSON hỏng: {e}")
        stats["json_hong"] += 1
        return

    try:
        tasks = build_tasks(bai, voices)
    except (ValueError, AttributeError, TypeError) as e:
        log(f"[LỖI] bài {bid}: {e}")
        stats["loi"] += 1
        return

    out_dir = os.path.join(audio_root, bid)
    os.makedirs(out_dir, exist_ok=True)
    man_path = os.path.join(out_dir, "manifest.json")
    try:
        with open(man_path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}

    manifest = {}
    jobs = []
    for name, text, voice, pitch in tasks:
        if not text or not text.strip():
            log(f"[CẢNH BÁO] bài {bid} {name}: chuỗi rỗng, bỏ qua")
            continue
        value = f"{voice}|{pitch}|{text}"
        fpath = os.path.join(out_dir, name)
        if os.path.isfile(fpath) and os.path.getsize(fpath) > 0 and old.get(name) == value:
            manifest[name] = value
            stats["bo_qua"] += 1
            continue
        jobs.append((name, fpath, value, text, voice, pitch))

    async def one(job):
        name, fpath, value, text, voice, pitch = job
        async with sem:
            try:
                await synth(text, voice, pitch, fpath)
                return name, value, True, None
            except Exception as e:  # noqa: BLE001
                return name, value, False, e

    for name, value, ok, err in await asyncio.gather(*(one(j) for j in jobs)):
        if ok:
            manifest[name] = value
            stats["moi"] += 1
        else:
            stats["loi"] += 1
            log(f"[LỖI] bài {bid} {name}: {err}")

    tmp = man_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    os.replace(tmp, man_path)
    log(f"bài {bid}: {len(manifest)} file có trong manifest")


async def main_async(files, audio_root, stats):
    voices = await load_voices()
    log(f"giọng nữ: {voices['nu']} | giọng nam: {voices['nam']}")
    if not voices["nu"] or not voices["nam"]:
        log("[LỖI] thiếu giọng nữ hoặc nam ja-JP")
        return False
    sem = asyncio.Semaphore(MAX_PAR)
    for f in files:
        await run_bai(f, audio_root, voices, sem, stats)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--bai-dir", default=os.path.join(HERE, "bai"))
    ap.add_argument("--audio-dir", default=os.path.join(HERE, "audio"))
    a = ap.parse_args()

    stats = {"moi": 0, "bo_qua": 0, "loi": 0, "json_hong": 0}
    if a.ids:
        files = []
        for i in a.ids:
            name = i.zfill(2) if i.isdigit() else i
            p = os.path.join(a.bai_dir, name + ".json")
            if os.path.isfile(p):
                files.append(p)
            else:
                log(f"[LỖI] không thấy {p}")
                stats["loi"] += 1
    else:
        files = sorted(glob.glob(os.path.join(a.bai_dir, "*.json")))

    if not files:
        log("Không có bài nào để đọc.")
        print(f"Xong: file mới 0, bỏ qua 0, lỗi {stats['loi']}")
        return 1 if stats["loi"] else 0

    ok = asyncio.run(main_async(files, a.audio_dir, stats))
    if not ok:
        return 1
    log(f"Xong: file mới {stats['moi']}, bỏ qua {stats['bo_qua']}, lỗi {stats['loi']}"
        f" (JSON hỏng {stats['json_hong']})")
    return 1 if (stats["loi"] or stats["json_hong"]) else 0


if __name__ == "__main__":
    sys.exit(main())
