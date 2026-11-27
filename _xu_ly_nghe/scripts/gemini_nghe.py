r"""Dich + giai thich script nghe N2 bang Gemini (agy CLI).

Chay:  py -I -X utf8 gemini_nghe.py <exam_id|--all> [--workers 6] [--only m4] [--force]
       [--items-dir DIR] [--out-dir DIR]     (mac dinh: build\items -> build\gemini)
Mau :  py -I -X utf8 gemini_nghe.py n2-sample --items-dir ..\build\sample --out-dir ..\build\sample\gemini

Dau vao : <items-dir>\<exam_id>.json (schema HOP_DONG muc 4)
Dau ra  : <out-dir>\<exam_id>\<chunk>.json  (da kiem, {item_id: ket qua})
          <out-dir>\<exam_id>\<chunk>.raw.txt (stdout tho lan cuoi)
          <out-dir>\<exam_id>\loi.tsv (cau hong sau khi het retry)
          <out-dir>\<exam_id>.vi.json  = {item_id: {script_vi, options_vi, explain_vi, traps_vi, vocab}}
"""
import argparse, glob, json, os, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AGY = r'C:\Users\user\AppData\Local\agy\bin\agy.exe'
MODEL = 'gemini-3.8-flash-medium'
MAX_RETRY = 2
MAX_PROMPT = 19000          # gioi han dong lenh Windows ~20000 ky tu
SOFT_CHUNK = 18000          # lo > muc nay (ca prompt) thi chia nho
PROMPT_FILE = os.path.join(HERE, 'prompt_nghe.md')
CWD = os.path.join(ROOT, 'build', 'gemini_cwd')

KIND_HINT = {
    1: '問題1 課題理解: hỏi nhân vật phải làm gì (trước tiên / sau đó).',
    2: '問題2 ポイント理解: hỏi lý do / điểm chính.',
    3: '問題3 概要理解: nghe cả đoạn rồi nêu ý chính.',
    4: '問題4 即時応答: một câu nói đầu và 3 câu đáp; chọn câu đáp phù hợp nhất.',
    5: '問題5 統合理解: nghe dài, so sánh nhiều thông tin để chọn.',
}

_lock = threading.Lock()
stats = {'calls': 0, 'retries': 0, 'ok': 0, 'fail': 0}
LOG = None


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    with _lock:
        print(line, flush=True)
        if LOG:
            with open(LOG, 'a', encoding='utf-8') as f:
                f.write(line + '\n')


def jload(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def jsave(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(o, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- kiem tra
_CJK = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]')
_QUOTE = re.compile(r'「[^」]*」|『[^』]*』')
_KANA = re.compile(r'^[\u3040-\u309f\u30a0-\u30ffー・～〜\s]+$')


def foreign(s):
    """Chu Han/kana nam ngoai 「」 trong phan tieng Viet."""
    m = _CJK.search(_QUOTE.sub('', s))
    return m.group(0) if m else None


def parse_json(text):
    t = text.strip()
    m = re.search(r'```(?:json)?\s*(.*?)```', t, re.S)
    if m:
        t = m.group(1).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    a, b = t.find('['), t.rfind(']')
    if a != -1 and b > a:
        return json.loads(t[a:b + 1])
    raise ValueError('khong parse duoc JSON')


def check_item(it, r):
    """Tra ve (ket qua da chuan hoa, danh sach loi)."""
    errs = []
    if not isinstance(r, dict):
        return None, ['muc khong phai object']
    n_sc, n_op = len(it['script']), len(it['options'])
    sv, ov = r.get('script_vi'), r.get('options_vi')
    if not isinstance(sv, list) or len(sv) != n_sc:
        errs.append(f'script_vi can {n_sc} dong, co {len(sv) if isinstance(sv, list) else "khong phai mang"}')
        sv = None
    elif not all(isinstance(x, str) and x.strip() for x in sv):
        errs.append('script_vi co dong rong/khong phai chuoi'); sv = None
    if not isinstance(ov, list) or len(ov) != n_op:
        errs.append(f'options_vi can {n_op} muc, co {len(ov) if isinstance(ov, list) else "khong phai mang"}')
        ov = None
    elif not all(isinstance(x, str) and x.strip() for x in ov):
        errs.append('options_vi co muc rong'); ov = None
    ex = r.get('explain_vi')
    if not isinstance(ex, str) or len(ex.strip()) < 30:
        errs.append('explain_vi rong/qua ngan'); ex = None
    else:
        ans = it['answer']
        if not re.search(r'(?<![0-9０-９])' + str(ans) + r'(?![0-9０-９])', ex):
            errs.append(f'explain_vi khong nhac dap an dung (so {ans})')
        if '「' not in ex:
            errs.append('explain_vi khong trich nguyen van tieng Nhat trong 「」')
    tr = r.get('traps_vi')
    if isinstance(tr, list):
        tr = '\n'.join(str(x) for x in tr)
    if not isinstance(tr, str) or (n_op > 1 and not tr.strip()):
        errs.append('traps_vi rong'); tr = None
    vc = r.get('vocab')
    if not isinstance(vc, list) or not 3 <= len(vc) <= 8:
        errs.append(f'vocab can 3-8 muc, co {len(vc) if isinstance(vc, list) else "khong phai mang"}')
        vc = None
    else:
        for v in vc:
            if not (isinstance(v, dict) and all(isinstance(v.get(k), str) and v[k].strip() for k in ('w', 'r', 'vi'))):
                errs.append('vocab thieu w/r/vi'); vc = None; break
            if not _KANA.match(v['r']):
                errs.append(f'vocab r khong phai kana: {v["r"]}'); vc = None; break
    vi_parts = (sv or []) + (ov or []) + [ex or '', tr or ''] + [v['vi'] for v in (vc or [])]
    for p in vi_parts:
        bad = foreign(p)
        if bad:
            errs.append(f'chu Han/kana ngoai 「」 trong phan Viet: "{bad}" ({p[:30]})'); break
    if errs:
        return None, errs
    return {'script_vi': [x.strip() for x in sv], 'options_vi': [x.strip() for x in ov],
            'explain_vi': ex.strip(), 'traps_vi': tr.strip(),
            'vocab': [{'w': v['w'].strip(), 'r': v['r'].strip(), 'vi': v['vi'].strip()} for v in vc]}, []


# ---------------------------------------------------------------- chia lo / prompt
def slim(it):
    return {'id': it['id'], 'question': it.get('question_ja') or '',
            'options': [o.get('text') or '' for o in it['options']], 'answer': it['answer'],
            'script': [[l.get('sp', ''), l.get('ja', '')] for l in it['script']]}


def build_prompt(template, mondai, items, extra=''):
    data = json.dumps([slim(i) for i in items], ensure_ascii=False, separators=(',', ':'))
    p = (template.replace('{{KIND}}', f"問題{mondai['n']} {mondai.get('kind', '')} ({mondai.get('kind_vi', '')})")
         .replace('{{KIND_HINT}}', KIND_HINT.get(mondai['n'], ''))
         .replace('{{DATA}}', data))
    return p + extra


def make_chunks(template, exam):
    chunks = []
    for md in exam['mondai']:
        items = [i for i in md['items'] if i.get('script')]
        cur = []
        for it in items:
            if cur and len(build_prompt(template, md, cur + [it])) > SOFT_CHUNK:
                chunks.append((md, cur)); cur = []
            cur.append(it)
        if cur:
            chunks.append((md, cur))
    cnt = {}
    for md, _ in chunks:
        cnt[md['n']] = cnt.get(md['n'], 0) + 1
    seen, out = {}, []
    for md, its in chunks:
        k = seen[md['n']] = seen.get(md['n'], 0) + 1
        out.append((f"m{md['n']}" if cnt[md['n']] == 1 else f"m{md['n']}p{k}", md, its))
    return out


# ---------------------------------------------------------------- goi agy
def call_agy(prompt):
    r = subprocess.run([AGY, '-p', prompt, '--model', MODEL, '--print-timeout', '300s'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=CWD, timeout=360)
    return r.returncode, r.stdout, r.stderr


def chunk_done(path, items):
    if not os.path.exists(path):
        return False
    try:
        d = jload(path)
        return all(it['id'] in d and check_item(it, d[it['id']])[0] is not None for it in items)
    except Exception:
        return False


def run_chunk(template, exam_id, outdir, name, md, items):
    jp = os.path.join(outdir, name + '.json')
    good = {}
    if os.path.exists(jp):  # giu cac cau da dat, chi lam lai cau hong
        try:
            old = jload(jp)
            for it in items:
                if it['id'] in old and check_item(it, old[it['id']])[0] is not None:
                    good[it['id']] = old[it['id']]
        except Exception:
            pass
    pending = [it for it in items if it['id'] not in good]
    errs_by_id = {}
    t0 = time.time()
    for attempt in range(MAX_RETRY + 1):
        if not pending:
            break
        extra = ''
        if errs_by_id:
            extra = '\n\nLẦN TRẢ LỜI TRƯỚC BỊ LỖI KIỂM TRA:\n' + '\n'.join(
                f'- {i}: {"; ".join(e)[:200]}' for i, e in list(errs_by_id.items())[:8]) + \
                '\nHãy trả lại JSON ĐẦY ĐỦ, đã sửa các lỗi trên (vẫn chỉ JSON, không công cụ).'
        prompt = build_prompt(template, md, pending, extra)
        if len(prompt) > MAX_PROMPT:
            prompt = build_prompt(template, md, pending)
        with _lock:
            stats['calls'] += 1
            stats['retries'] += 1 if attempt else 0
        ta = time.time()
        try:
            code, out, serr = call_agy(prompt)
        except Exception as e:
            code, out, serr = -1, '', f'{type(e).__name__}: {e}'
        with open(os.path.join(outdir, name + '.raw.txt'), 'w', encoding='utf-8') as f:
            f.write(out)
        if code != 0 or not out.strip():
            log(f'{exam_id}/{name} lan {attempt + 1}: agy loi code={code} {serr[:200]}')
            errs_by_id = {it['id']: ['agy loi/rong'] for it in pending}
            continue
        try:
            arr = parse_json(out)
            if isinstance(arr, dict):
                arr = arr.get('items') or list(arr.values())
            byid = {x.get('id'): x for x in arr if isinstance(x, dict)}
        except Exception as e:
            log(f'{exam_id}/{name} lan {attempt + 1}: JSON hong ({e}) {time.time() - ta:.0f}s')
            errs_by_id = {it['id']: ['JSON hong'] for it in pending}
            continue
        errs_by_id, still = {}, []
        for it in pending:
            r = byid.get(it['id'])
            res, errs = check_item(it, r) if r is not None else (None, ['thieu trong ket qua'])
            if res is not None:
                good[it['id']] = res
            else:
                errs_by_id[it['id']] = errs
                still.append(it)
        pending = still
        jsave(jp, good)
        log(f'{exam_id}/{name} lan {attempt + 1}: {len(items) - len(pending)}/{len(items)} cau dat, '
            f'{time.time() - ta:.0f}s, prompt {len(prompt)} ky tu')
        for i, e in errs_by_id.items():
            log(f'   {i}: {"; ".join(e)[:300]}')
    if good:
        jsave(jp, good)
    with _lock:
        stats['ok'] += len(good)
        stats['fail'] += len(pending)
        if pending:
            with open(os.path.join(outdir, 'loi.tsv'), 'a', encoding='utf-8') as f:
                for it in pending:
                    f.write(f'{exam_id}\t{name}\t{it["id"]}\t{"; ".join(errs_by_id.get(it["id"], ["?"]))}\n')
    log(f'{exam_id}/{name} {"XONG" if not pending else "CON HONG " + str(len(pending))} trong {time.time() - t0:.0f}s')
    return not pending


def merge(exam_id, outdir):
    res = {}
    for p in sorted(glob.glob(os.path.join(outdir, exam_id, 'm*.json'))):
        res.update(jload(p))
    jsave(os.path.join(outdir, exam_id + '.vi.json'), res)
    return len(res)


def main():
    global LOG
    ap = argparse.ArgumentParser()
    ap.add_argument('exam', nargs='?')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--only', help='vd m4 (chi mondai do)')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--items-dir', default=os.path.join(ROOT, 'build', 'items'))
    ap.add_argument('--out-dir', default=os.path.join(ROOT, 'build', 'gemini'))
    a = ap.parse_args()
    if not a.all and not a.exam:
        ap.error('can <exam_id> hoac --all')
    ids = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(a.items_dir, 'n2-*.json'))) \
        if a.all else [a.exam]
    os.makedirs(a.out_dir, exist_ok=True); os.makedirs(CWD, exist_ok=True)
    LOG = os.path.join(a.out_dir, 'run.log')
    template = open(PROMPT_FILE, encoding='utf-8').read()
    only = int(a.only.lstrip('mM')) if a.only else None
    jobs = []
    for eid in ids:
        exam = jload(os.path.join(a.items_dir, eid + '.json'))
        outdir = os.path.join(a.out_dir, eid)
        os.makedirs(outdir, exist_ok=True)
        for name, md, items in make_chunks(template, exam):
            if only is not None and md['n'] != only:
                continue
            jp = os.path.join(outdir, name + '.json')
            if a.force and os.path.exists(jp):
                os.remove(jp)
            if not chunk_done(jp, items):
                jobs.append((eid, outdir, name, md, items))
    log(f'bat dau: {len(jobs)} lo can chay, workers={a.workers}, model={MODEL}')
    t0 = time.time()

    def safe(j):
        try:
            return run_chunk(template, j[0], j[1], j[2], j[3], j[4])
        except Exception as e:
            log(f'{j[0]}/{j[2]} NGOAI LE: {type(e).__name__}: {e}')
            return False
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        res = list(ex.map(safe, jobs))
    for eid in ids:
        n = merge(eid, a.out_dir)
        log(f'{eid}.vi.json: {n} cau')
    log(f'xong {time.time() - t0:.0f}s: lo OK {sum(res)}/{len(jobs)}, goi {stats["calls"]}, '
        f'goi lai {stats["retries"]}, cau dat {stats["ok"]}, cau hong {stats["fail"]}')


if __name__ == '__main__':
    main()

