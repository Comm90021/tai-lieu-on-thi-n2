"""Run CPU whisper.cpp for a JLPT exam, or all exams missing dialogue in their PDFs."""

import argparse
import csv
import json
import re
import runpy
import shutil
import stat
import subprocess
import sys
import time
import wave
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
OUTPUT = ROOT / "build" / "asr"
TOOLS = ROOT.parent / "_cong_cu" / "whisper"
RELEASES = "https://api.github.com/repos/ggml-org/whisper.cpp/releases"
MODEL_URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/"
MODELS = {"turbo": "ggml-large-v3-turbo-q5_0.bin", "small": "ggml-small.bin"}
VAD_MODEL = "ggml-silero-v6.2.0.bin"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def source_file(exam):
    return RAW / exam["ky"] / exam["mp3"]["name"]


def inventory():
    from pypdf import PdfReader

    selected = []
    waiting = []
    with (RAW / "download_log.tsv").open(encoding="utf-8-sig", newline="") as log:
        entries = {(row["ky"], row["file"]): row for row in csv.DictReader(log, delimiter="\t")}
    dialogue = re.compile(r"[男女]\s*[:：]")
    for exam in read_json(RAW / "manifest.json")["exams"]:
        ky = exam["ky"]
        folder = RAW / ky
        if not folder.is_dir():
            continue
        counts = []
        missing_pdf = False
        for pdf in exam["script_pdf"]:
            path = folder / pdf["name"]
            if not path.is_file():
                missing_pdf = True
                continue
            counts.append(sum(
                bool(dialogue.search(line))
                for page in PdfReader(path).pages
                for line in (page.extract_text() or "").splitlines()
            ))
        count = max(counts, default=0)
        if count >= 50:
            print(f"{ky} PDF={count}", flush=True)
            continue
        mp3 = exam["mp3"]
        entry = entries.get((ky, mp3["name"])) if mp3 else None
        ready = (
            entry and entry["status"] == "ok" and source_file(exam).is_file()
            and source_file(exam).stat().st_size == int(entry["bytes"])
        )
        print(f"{ky} PDF={count} audio={'ok' if ready else 'pending'}"
              f"{' (script pending)' if missing_pdf else ''}", flush=True)
        if ready and not missing_pdf:
            selected.append(exam)
        else:
            waiting.append(ky)
    selected.sort(key=lambda exam: (exam["ky"] != "2025-12", exam["ky"]))
    return selected, waiting


def remote(url):
    return urlopen(Request(url, headers={"User-Agent": "JLPT-ASR-whisper.cpp"}), timeout=60)


def download(url, path):
    if path.is_file():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(path.suffix + ".part")
    print(f"Downloading {path.name}", flush=True)
    try:
        with remote(url) as response, partial.open("wb") as output:
            size = response.headers.get("Content-Length")
            shutil.copyfileobj(response, output, length=1 << 20)
        if not partial.stat().st_size or (size and partial.stat().st_size != int(size)):
            raise OSError(f"Incomplete download: {path.name}")
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)
    return path


def whisper_exe():
    folder = TOOLS / "bin"
    for name in ("whisper-cli.exe", "main.exe"):
        exe = next(folder.rglob(name), None)
        if exe:
            return exe
    with remote(RELEASES + "?per_page=20") as response:
        releases = json.load(response)
    assets = [asset for release in releases if not release["draft"] for asset in release["assets"]]
    asset = next(asset for asset in assets if asset["name"] == "whisper-bin-x64.zip")
    archive = download(asset["browser_download_url"], folder / asset["name"])
    with ZipFile(archive) as zipped:
        zipped.extractall(folder)
    for name in ("whisper-cli.exe", "main.exe"):
        exe = next(folder.rglob(name), None)
        if exe:
            return exe
    raise FileNotFoundError(f"No whisper.cpp CLI in {archive}")


def model_file(which):
    name = MODELS[which]
    return download(MODEL_URL + name, TOOLS / "models" / name)


def wav_duration(path):
    with wave.open(str(path), "rb") as wav:
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (16000, 1, 2):
            raise ValueError(f"Expected 16 kHz mono PCM16: {path}")
        return wav.getnframes() / wav.getframerate()


def wav_file(exam, ffmpeg, ffprobe):
    source = source_file(exam)
    if not source.is_file():
        raise FileNotFoundError(source)
    directory = OUTPUT / exam["ky"]
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "full.wav"
    temp = directory / "full.tmp.wav"
    if target.is_file() and target.stat().st_mtime >= source.stat().st_mtime:
        return target, wav_duration(target)
    try:
        subprocess.run([
            ffmpeg, "-nostdin", "-v", "error", "-xerror", "-y", "-i", str(source),
            "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(temp),
        ], check=True)
        duration = wav_duration(temp)
        if ffprobe:
            try:
                probe = subprocess.run([
                    ffprobe, "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1", str(source),
                ], check=True, capture_output=True, text=True)
            except (FileNotFoundError, PermissionError):
                print("ffprobe unavailable; validated PCM format with wave", flush=True)
            else:
                if abs(float(probe.stdout) - duration) > 1:
                    raise ValueError(f"MP3/WAV duration mismatch: {source}")
        temp.replace(target)
        return target, duration
    finally:
        temp.unlink(missing_ok=True)


def whisper(exe, model, wav, *options):
    started = time.monotonic()
    subprocess.run([
        str(exe), "-m", str(model), "-f", str(wav), "-ng", "-l", "ja", "-t", "4", *options,
    ], stdout=subprocess.DEVNULL, check=True)
    return time.monotonic() - started


def vad_options():
    url = "https://huggingface.co/ggml-org/whisper-vad/resolve/main/" + VAD_MODEL
    model = download(url, TOOLS / "models" / VAD_MODEL)
    return ("--vad", "-vm", str(model), "-vt", "0.35", "-vspd", "120", "-vsd", "500", "-vp", "150")


def transcribe(exam, wav, duration, exe, model, options):
    ky = exam["ky"]
    prefix = wav.parent / "full"
    temp = wav.parent / "pending"
    print(f"START {ky} {model.name} audio_s={duration:.2f}", flush=True)
    try:
        elapsed = whisper(exe, model, wav, *options, "-pp", "-oj", "-osrt", "-of", str(temp))
        json_path, srt_path = temp.with_suffix(".json"), temp.with_suffix(".srt")
        if not json_path.stat().st_size or not srt_path.stat().st_size:
            raise ValueError(f"Empty Whisper output: {ky}")
        json_path.replace(prefix.with_suffix(".json"))
        srt_path.replace(prefix.with_suffix(".srt"))
        subprocess.run([
            sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("asr_to_lines.py")),
            str(prefix.with_suffix(".json")),
        ], check=True)
        print(f"DONE {ky} audio_s={duration:.2f} asr_s={elapsed:.2f}"
              f" rtf={elapsed / duration:.4f}", flush=True)
    finally:
        temp.with_suffix(".json").unlink(missing_ok=True)
        temp.with_suffix(".srt").unlink(missing_ok=True)


def verify(ky, converter):
    directory = OUTPUT / ky
    lines = read_json(directory / "lines.json")
    raw = read_json(directory / "full.json")
    if raw.get("result", {}).get("language") != "ja":
        raise ValueError(f"{ky}: Whisper JSON language is not ja")
    if not lines or lines != converter["clean_lines"](raw["transcription"]):
        raise ValueError(f"{ky}: lines.json differs from Whisper JSON")
    starts = [line["start"] for line in lines]
    wav = directory / "full.wav"
    if (starts != sorted(starts) or
            (wav.is_file() and max(line["end"] for line in lines) > wav_duration(wav) + 0.1)):
        raise ValueError(f"{ky}: segment times are outside audio or out of order")
    srt = (directory / "full.srt").read_text(encoding="utf-8-sig")
    if not re.search(r"\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}", srt):
        raise ValueError(f"{ky}: no timed SRT cues")
    cues = list(converter["markers"](lines))
    if not any(section and item is None for section, item, _ in cues):
        raise ValueError(f"{ky}: no 問題 cue found")
    if not any(section and item is not None for section, item, _ in cues):
        raise ValueError(f"{ky}: no 番 cue found after a 問題 cue")
    print(f"VERIFIED {ky} lines={len(lines)} cues={len(cues)}", flush=True)


def safe_path(path, expected):
    if path.resolve() != expected:
        raise ValueError(f"Cleanup path resolves outside its intended location: {path}")
    if getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Cleanup path is a reparse point: {path}")


def cleanup(exams):
    wavs = [OUTPUT / exam["ky"] / "full.wav" for exam in exams]
    wavs = [wav for wav in wavs if wav.is_file()]
    tool_entries = []
    if TOOLS.is_dir():
        safe_path(TOOLS, ROOT.parent / "_cong_cu" / "whisper")
        tool_entries = list(TOOLS.rglob("*"))
        for entry in tool_entries:
            safe_path(entry, TOOLS / entry.relative_to(TOOLS))
    for wav in wavs:
        safe_path(wav, OUTPUT / wav.parent.name / "full.wav")
    tool_bytes = sum(path.stat().st_size for path in tool_entries if path.is_file())
    wav_bytes = sum(wav.stat().st_size for wav in wavs)
    for wav in wavs:
        wav.unlink()
    if TOOLS.is_dir():
        shutil.rmtree(TOOLS)
    print(f"CLEANED tool_bytes={tool_bytes} wav_count={len(wavs)} wav_bytes={wav_bytes}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("ky", nargs="?", help="Exam date YYYY-MM from raw/manifest.json")
    target.add_argument("--all-missing", action="store_true", help="Scan all downloaded script PDFs")
    parser.add_argument("--model", choices=["auto", *MODELS], default="auto")
    parser.add_argument("--ffmpeg", help="Override the executable in tools.json")
    parser.add_argument("--vad", action="store_true", help="Use Silero to trim silence with original timestamps")
    parser.add_argument("--resume", action="store_true", help="Skip exams with existing JSON, SRT and lines")
    parser.add_argument("--cleanup", action="store_true", help="Delete Whisper and WAVs after verifying the batch")
    args = parser.parse_args()
    if args.cleanup and not args.all_missing:
        parser.error("--cleanup requires --all-missing")
    if args.all_missing:
        exams, waiting = inventory()
    else:
        exams = [exam for exam in read_json(RAW / "manifest.json")["exams"] if exam["ky"] == args.ky]
        if not exams:
            parser.error(f"Unknown exam: {args.ky}")
        waiting = []
    config = read_json(ROOT / "tools.json")
    ffmpeg = args.ffmpeg or config["ffmpeg"]
    model_choice = args.model
    exe = model = None
    options = ()
    failed = []
    started = time.monotonic()
    converter = runpy.run_path(str(Path(__file__).with_name("asr_to_lines.py")))
    for exam in exams:
        ky = exam["ky"]
        if args.resume:
            try:
                verify(ky, converter)
            except (OSError, ValueError, KeyError, TypeError):
                pass
            else:
                continue
        try:
            wav, duration = wav_file(exam, ffmpeg, config.get("ffprobe"))
            if exe is None:
                exe = whisper_exe()
                print(f"CLI {exe}", flush=True)
            if args.vad and not options:
                options = vad_options()
            if model is None:
                selected_model = "turbo" if model_choice == "auto" else model_choice
                model = model_file(selected_model)
                if model_choice == "auto":
                    sample = min(duration, 60)
                    elapsed = whisper(exe, model, wav, "-d", str(round(sample * 1000)))
                    ratio = elapsed / sample
                    print(f"BENCH {ky} model={model.name} seconds={elapsed:.2f} rtf={ratio:.4f}", flush=True)
                    if ratio > 1.5:
                        model = model_file("small")
                    model_choice = "small" if model.name == MODELS["small"] else "turbo"
            transcribe(exam, wav, duration, exe, model, options)
            verify(ky, converter)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"FAILED {ky}: {error}", file=sys.stderr, flush=True)
            failed.append(ky)
    print(f"BATCH_SECONDS {time.monotonic() - started:.2f}", flush=True)
    if waiting or failed:
        print(f"PENDING {', '.join(waiting + failed)}", file=sys.stderr, flush=True)
        return 1
    if args.cleanup and exams:
        cleanup(exams)
    return 0


if __name__ == "__main__":
    sys.exit(main())
