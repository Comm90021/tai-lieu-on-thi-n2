import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
BUILD = ROOT / "build"
WEB = ROOT.parent / "JLPT N2 - 32 đề web"


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def inputs(ky):
    manifest = json.loads((RAW / "manifest.json").read_text(encoding="utf-8-sig"))
    row = next(r for r in manifest["exams"] if r["ky"] == ky)
    folder = RAW / ky
    def pick(files):
        return next(folder / f["name"] for f in files if (folder / f["name"]).is_file())
    return (pick(row["script_pdf"]), pick(sorted(row["de_pdf"], key=lambda f: ("260603" in f["name"], f.get("update", False)), reverse=True)), folder / row["mp3"]["name"], RAW / "_dap_an" / manifest["answer_pdf"]["name"])


def run(ky):
    import importlib.util, os
    if importlib.util.find_spec("pypdfium2") is None or importlib.util.find_spec("numpy") is None:
        bundled=Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
        if not bundled.is_file():
            raise RuntimeError("Install pypdfium2, Pillow and numpy in the selected interpreter")
        import subprocess
        subprocess.run([str(bundled),"-I","-X","utf8",__file__,ky],check=True)
        return
    from parse_script import parse
    from parse_options import printed, read_key
    from segment_audio import cut
    from make_items import make
    from validate_nghe import validate
    dest=BUILD/ky;dest.mkdir(parents=True,exist_ok=True)
    script,paper,mp3,answer=inputs(ky)
    blocks=parse(ky,script,dest)
    counts={n:sum(max(1,len(b["subs"])) for (m,no),b in blocks.items() if n==m) for n in range(1,6)}
    if not all(counts.values()):raise ValueError(f"missing section: {counts}")
    source=printed(paper,ky,blocks,WEB)
    keys=read_key(answer,ky,counts)
    seg=cut(ky,mp3,blocks,dest)
    root,diffs,warnings=make(ky,blocks,source,keys,seg)
    save(dest/"audit.json",dict(counts=counts,diffs=diffs,warnings=warnings,official=keys))
    save(dest/"candidate.json",root)
    result=validate(ky,root)
    if result["errors"]:raise ValueError(f'{len(result["errors"])} validation errors')
    save(BUILD/"items"/f"n2-{ky}.json",root)
    return result


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    choice=cli.add_mutually_exclusive_group(required=True)
    choice.add_argument("ky",nargs="?",choices=None)
    choice.add_argument("--all-downloaded",action="store_true")
    args=cli.parse_args()
    exams=[e["ky"] for e in json.loads((RAW/"manifest.json").read_text("utf-8-sig"))["exams"] if "2020-12"<=e["ky"]<="2026-07" and (RAW/e["ky"]).is_dir()] if args.all_downloaded else [args.ky]
    failed=False
    for ky in exams:
        try:run(ky)
        except Exception:
            import traceback
            traceback.print_exc();failed=True
            if ky=="2026-07":break
    sys.exit(int(failed))
