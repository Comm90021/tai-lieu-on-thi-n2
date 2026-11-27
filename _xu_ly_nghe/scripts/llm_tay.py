"""Chạy pipeline nghe với câu trả lời JSON lưu tại build/llm_tay."""

import hashlib
import importlib
import os
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
BUILD = HERE.parent / "build"
CACHE = BUILD / "llm_tay"
MODULES = {"asr_to_script", "gemini_nghe"}
RETRY_HEADER = "\n\nLẦN TRẢ LỜI TRƯỚC BỊ LỖI KIỂM TRA:\n"


def load_chunks(module, directory):
    entries = {}
    for path in sorted(directory.glob("m*.json")):
        entries.update(module.jload(path))
    return entries


def install_responder(module):
    directory = CACHE / module.__name__
    directory.mkdir(parents=True, exist_ok=True)
    original_build_prompt = module.build_prompt
    waiting = False

    def key_for(prompt):
        return hashlib.sha1(prompt.encode("utf-8")).hexdigest()[:16]

    def build_prompt(*args, **kwargs):
        prompt = original_build_prompt(*args, **kwargs)
        if RETRY_HEADER not in prompt:
            key = key_for(prompt)
            retry_path = directory / f"{key}.retry"
            if retry_path.is_file() and not (directory / f"{key}.out.txt").is_file():
                retry_key = retry_path.read_text(encoding="ascii")
                retry_prompt = directory / f"{retry_key}.prompt.md"
                if retry_prompt.is_file():
                    return retry_prompt.read_text(encoding="utf-8")
        return prompt

    def call_agy(prompt):
        nonlocal waiting
        key = key_for(prompt)
        response = directory / f"{key}.out.txt"
        base_prompt, retry_header, _ = prompt.partition(RETRY_HEADER)
        if retry_header:
            # A partial result may shrink the next run's initial prompt to
            # the same items as this retry, without the diagnostic suffix.
            (directory / f"{key_for(base_prompt)}.retry").write_text(key, encoding="ascii")
        waiting = not response.is_file()
        if not waiting:
            return 0, response.read_text(encoding="utf-8"), ""
        (directory / f"{key}.prompt.md").write_text(prompt, encoding="utf-8")
        return 1, "", "cho tra loi"

    def attempts(count):
        nonlocal waiting
        waiting = False
        for attempt in range(count):
            yield attempt
            if waiting:
                break

    module.call_agy = call_agy
    module.build_prompt = build_prompt
    module.range = attempts
    module.WORKERS = 1
    module.CWD = str(directory)
    module.time.sleep = lambda _: None


def configure_asr(module, exam_id):
    directory = BUILD / "asr_script" / exam_id
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "loi.tsv").unlink(missing_ok=True)
    staging = CACHE / "asr_to_script" / exam_id
    staging.mkdir(parents=True, exist_ok=True)
    errors = staging / "loi.tsv"
    errors.unlink(missing_ok=True)
    original = module.run_lot
    original_window = module.asr_window
    recovery_path = staging / "asr_recovered.json"
    recovered = module.jload(recovery_path) if recovery_path.exists() else {}

    def asr_window(item, segments, lines):
        if item["id"] in recovered:
            return recovered[item["id"]]
        return original_window(item, segments, lines)

    def run_lot(ky, number, kind, items, outdir, name):
        path = Path(outdir) / f"{name}.json"
        cached = module.jload(path) if path.exists() else {}
        good = {}
        pending = []
        for item in items:
            item_id = item["id"]
            entry = cached.get(item_id)
            if number <= 3 and item.get("script"):
                entry = {"script": item["script"]}
            checked, _ = module.check_item(item, entry, item["_need_opts"])
            if checked is None:
                pending.append(item)
            else:
                good[item_id] = entry
        if pending:
            fresh = original(ky, number, kind, pending, str(staging), name)
            good.update(fresh)
            if fresh:
                module.jsave(path, good)
                shutil.copyfile(staging / f"{name}.raw.txt", Path(outdir) / f"{name}.raw.txt")
        return good

    module.run_lot = run_lot
    module.asr_window = asr_window
    return errors, directory / "loi.tsv"


def configure_gemini(module):
    original_log = module.log
    original_run = module.run_chunk
    original_save = module.jsave
    original_make_chunks = module.make_chunks
    changed = {}
    active_path = None

    def log(message):
        module.LOG = str(CACHE / "gemini_nghe" / "run.log")
        original_log(message)

    def save(path, data):
        if Path(path) == active_path:
            old = module.jload(path) if os.path.exists(path) else {}
            for item_id, value in data.items():
                if old.get(item_id) != value:
                    changed.setdefault(active_path.parent.name, {})[item_id] = value
            data = old | data
            if data == old:
                return
        original_save(path, data)

    def run_chunk(template, exam_id, outdir, name, md, items):
        nonlocal active_path
        path = Path(outdir) / f"{name}.json"
        local = module.jload(path) if path.exists() else {}
        candidates = load_chunks(module, Path(outdir))
        pending = [
            item for item in items
            if item["id"] in local or module.check_item(item, candidates.get(item["id"]))[0] is None
        ]
        if not pending:
            return True
        active_path = path
        try:
            return original_run(template, exam_id, outdir, name, md, pending)
        finally:
            active_path = None

    def make_chunks(template, exam):
        outdir = Path(module.LOG).parent / sys.argv[1]
        (outdir / "loi.tsv").unlink(missing_ok=True)
        return original_make_chunks(template, exam)

    def merge(exam_id, outdir):
        directory = Path(outdir)
        path = directory / f"{exam_id}.vi.json"
        existing = module.jload(path) if path.exists() else {}
        merged = load_chunks(module, directory / exam_id) | existing | changed.get(exam_id, {})
        if merged != existing or not path.exists():
            temp = path.with_suffix(".json.tmp")
            original_save(temp, merged)
            temp.replace(path)
        return len(merged)

    if len(sys.argv) > 1 and not any(
        flag in sys.argv for flag in ("--all", "--only", "--force")
    ) and not any(arg.startswith("--only=") for arg in sys.argv):
        module.make_chunks = make_chunks
    module.log = log
    module.run_chunk = run_chunk
    module.jsave = save
    module.merge = merge


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in MODULES:
        raise SystemExit("Dùng: llm_tay.py <asr_to_script|gemini_nghe> <đối số gốc>")
    sys.dont_write_bytecode = True
    name = sys.argv.pop(1)
    module = importlib.import_module(name)
    install_responder(module)
    if name == "asr_to_script":
        errors, target = configure_asr(module, sys.argv[1])
        module.main()
        target.write_bytes(errors.read_bytes() if errors.exists() else b"")
    else:
        if sys.argv[1][:1].isdigit():
            sys.argv[1] = "n2-" + sys.argv[1]
        # argparse dùng giá trị --workers cuối cùng nếu đối số đã được truyền.
        sys.argv.extend(["--workers", "1"])
        configure_gemini(module)
        module.main()


if __name__ == "__main__":
    main()
