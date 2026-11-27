import argparse, glob, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from validate import validate, star_mismatches

OUT = os.path.join(BUILD, 'gemini')
CWD = os.path.join(BUILD, 'gemini_cwd')  # thư mục trống riêng
LOG = os.path.join(OUT, 'run.log')
MAX_RETRY = 2
_lock = threading.Lock()
stats = {'calls': 0, 'retries': 0, 'ok': 0, 'fail': 0, 'warn': 0}


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    with _lock:
        print(line, flush=True)
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(line + '\n')


def call_agy(prompt):
    r = subprocess.run([AGY, '-p', prompt, '--model', MODEL, '--print-timeout', '480s'],
                       capture_output=True, encoding='utf-8', errors='replace', cwd=CWD, timeout=540)
    return r.returncode, r.stdout, r.stderr


def already_ok(name):
    jp, cp = os.path.join(OUT, name + '.json'), os.path.join(BUILD, 'chunks', name + '.json')
    if not os.path.exists(jp): return False
    try:
        raw = os.path.join(OUT, name + '.raw.txt')
        d, e, w = validate(load(cp), open(raw, encoding='utf-8').read())
        return d is not None
    except Exception:
        return False


def run_chunk(name):
    cp = os.path.join(BUILD, 'chunks', name)
    chunk = load(cp + '.json')
    base = open(cp + '.prompt.txt', encoding='utf-8').read()
    err = None
    t0 = time.time()
    for attempt in range(MAX_RETRY + 1):
        prompt = base if not err else base + "\n\nLẦN TRẢ LỜI TRƯỚC BỊ LỖI KIỂM TRA:\n" + err[:700] + \
            "\nHãy trả lại JSON ĐẦY ĐỦ và đã sửa các lỗi trên (vẫn chỉ JSON, không công cụ)."
        with _lock:
            stats['calls'] += 1
            if attempt: stats['retries'] += 1
        try:
            code, out, serr = call_agy(prompt)
        except Exception as e:
            code, out, serr = -1, '', f'{type(e).__name__}: {e}'
        with open(os.path.join(OUT, name + '.raw.txt'), 'w', encoding='utf-8') as f:
            f.write(out)
        if code != 0 or not out.strip():
            err = f'agy lỗi code={code}: {serr[:300]}'
            log(f'{name} lần {attempt + 1}: {err}')
            continue
        data, errs, warns = validate(chunk, out)
        for w in warns:
            log(f'{name} CẢNH BÁO: {w}')
        if data is not None:
            save(os.path.join(OUT, name + '.json'), data)
            mm = star_mismatches(chunk, data)
            if mm:
                with _lock, open(os.path.join(OUT, 'star_mismatch.tsv'), 'a', encoding='utf-8') as f:
                    for no, x, y in mm:
                        f.write(f'{chunk["id"]}\t{no}\t{x}\t{y}\n')
            with _lock:
                stats['ok'] += len(chunk['qs']); stats['warn'] += len(warns)
            log(f'{name} OK lần {attempt + 1} ({len(chunk["qs"])} câu, {time.time() - t0:.0f}s, prompt {len(prompt)} ký tự)')
            return True
        err = '; '.join(errs)
        log(f'{name} lần {attempt + 1} KHÔNG ĐẠT: {err[:600]}')
    with _lock:
        stats['fail'] += len(chunk['qs'])
    log(f'{name} THẤT BẠI sau {MAX_RETRY + 1} lần')
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', nargs='*')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    if not a.all and not a.ids:
        ap.error('cần --ids hoặc --all')
    ids = [i for i, _ in n2_ids()] if a.all else a.ids
    os.makedirs(OUT, exist_ok=True); os.makedirs(CWD, exist_ok=True)
    names = []
    for eid in ids:
        names += sorted((os.path.basename(p)[:-5] for p in glob.glob(os.path.join(BUILD, 'chunks', eid + '__*.json'))
                         if not p.endswith('.prompt.txt')), key=lambda n: int(n.split('__')[1]))
    todo = [n for n in names if not already_ok(n)]
    log(f'bắt đầu: {len(names)} chunk, cần chạy {len(todo)}, workers={a.workers}')
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        def safe(n):
            try:
                return run_chunk(n)
            except Exception as e:  # lỗi bất ngờ: ghi log, chạy tiếp các chunk khác
                log(f'{n} NGOẠI LỆ: {type(e).__name__}: {e}')
                return False
        res = list(ex.map(safe, todo))
    log(f'xong trong {time.time() - t0:.0f}s: chunk OK {sum(res)}/{len(todo)}, gọi {stats["calls"]}, gọi lại {stats["retries"]}, '
        f'câu đạt {stats["ok"]}, câu hỏng {stats["fail"]}')


if __name__ == '__main__':
    main()
