r"""Soat chat luong ban dich + giai thich nghe N2 bang model manh hon (agy).

Chay:  py -I -X utf8 qa_nghe.py <exam_id|--all> [--workers 4] [--only m4] [--model claude-sonnet-4-6]
       [--apply] [--force]
Dau vao : build\items\<exam_id>.json  +  build\gemini\<exam_id>.vi.json (goc: .vi.before_qa.json neu da --apply)
Dau ra  : build\qa\<exam_id>\<chunk>.json  (da kiem, {item_id: {ok, fixes}})
          build\qa\<exam_id>\<chunk>.raw.txt (stdout tho lan cuoi), loi.tsv (cau hong sau retry)
          build\qa\<exam_id>.qa.json (gop), build\qa\tong_hop.tsv (exam,item,field,why),
          build\qa\nghi_dap_an.tsv (exam,item,note)
--apply : sao luu .vi.json -> .vi.before_qa.json (lan dau), roi ap fix script_vi/options_vi/explain_vi/traps_vi
          tu ban goc. Fix answer chi ghi vao nghi_dap_an.tsv, khong sua dap an.
"""
import argparse, glob, json, os, re, shutil, subprocess, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AGY = r'C:\Users\user\AppData\Local\agy\bin\agy.exe'
MODEL = 'claude-sonnet-4-6'
MAX_RETRY = 2
MAX_PROMPT = 19000          # gioi han dong lenh Windows ~20000 ky tu
SOFT_CHUNK = 17000          # lo > muc nay (ca prompt) thi chia nho
PROMPT_FILE = os.path.join(HERE, 'prompt_qa.md')
CWD = os.path.join(ROOT, 'build', 'gemini_cwd')
QA_DIR = os.path.join(ROOT, 'build', 'qa')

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


def clean(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


# ---------------------------------------------------------------- kiem tra
_CJK = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]')
_QUOTE = re.compile(r'「[^」]*」|『[^』]*』')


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
    for o, c in (('{', '}'), ('[', ']')):
        a, b = t.find(o), t.rfind(c)
        if a != -1 and b > a:
            try:
                return json.loads(t[a:b + 1])
            except Exception:
                pass
    raise ValueError('khong parse duoc JSON')


def to_byid(x):
    if isinstance(x, dict):
        if isinstance(x.get('items'), list):
            x = x['items']
        else:
            return x
    return {y.get('id'): y for y in x if isinstance(y, dict)}


def qa_item(it, vi):
    """Du lieu gui cho model: cau goc + ban dich Gemini hien tai (chi so i tu 0)."""
    v = vi.get(it['id'], {})
    sv = v.get('script_vi') or []
    ov = v.get('options_vi') or []
    return {
        'id': it['id'],
        'cau_hoi': it.get('question_ja') or '',
        'phuong_an': [{'i': k, 'ja': o.get('text') or '', 'vi': ov[k] if k < len(ov) else ''}
                      for k, o in enumerate(it['options'])],
        'dap_an_so': it['answer'],
        'hoi_thoai': [{'i': k, 'sp': l.get('sp', ''), 'ja': l.get('ja', ''),
                       'vi': sv[k] if k < len(sv) else ''} for k, l in enumerate(it['script'])],
        'explain_vi': v.get('explain_vi') or '',
        'traps_vi': v.get('traps_vi') or '',
    }


def norm(it, r):
    """Tra ve (ket qua chuan hoa, danh sach loi cau truc). Ket qua None = phai lam lai."""
    if not isinstance(r, dict):
        return None, ['muc khong phai object']
    fx_in = r.get('fixes', [])
    if fx_in is None:
        fx_in = []
    if not isinstance(fx_in, list):
        return None, ['fixes khong phai mang']
    n_sc, n_op = len(it['script']), len(it['options'])
    out = []
    for f in fx_in:
        if not isinstance(f, dict):
            continue
        fld = f.get('field')
        why = clean(f.get('why'))
        if fld == 'answer':
            note = clean(f.get('note'))
            if note:
                out.append({'field': 'answer', 'note': note, 'why': why})
        elif fld in ('script_vi', 'options_vi'):
            i = f.get('i')
            if isinstance(i, str) and i.strip().isdigit():
                i = int(i.strip())
            lim = n_sc if fld == 'script_vi' else n_op
            if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < lim:
                continue
            new = f.get('new')
            if not isinstance(new, str) or not new.strip():
                continue
            e = {'field': fld, 'i': i, 'new': new.strip(), 'why': why}
            if fld == 'script_vi' and isinstance(f.get('old'), str) and f['old'].strip():
                e['old'] = f['old'].strip()
            out.append(e)
        elif fld in ('explain_vi', 'traps_vi'):
            new = f.get('new')
            if isinstance(new, str) and new.strip():
                out.append({'field': fld, 'new': new.strip(), 'why': why})
    ok = r.get('ok')
    if not isinstance(ok, bool):
        ok = not out
    return {'ok': ok, 'fixes': out}, []


# ---------------------------------------------------------------- chia lo / prompt
def build_prompt(template, md, items, vi, extra=''):
    data = json.dumps([qa_item(i, vi) for i in items], ensure_ascii=False, separators=(',', ':'))
    p = (template.replace('{{KIND}}', f"問題{md['n']} {md.get('kind', '')} ({md.get('kind_vi', '')})")
         .replace('{{KIND_HINT}}', KIND_HINT.get(md['n'], ''))
         .replace('{{DATA}}', data))
    return p + extra


def make_chunks(template, exam, vi):
    chunks = []
    for md in exam['mondai']:
        items = [i for i in md['items'] if i.get('script') and i['id'] in vi]
        cur = []
        for it in items:
            if cur and len(build_prompt(template, md, cur + [it], vi)) > SOFT_CHUNK:
                chunks.append((md, cur))
                cur = []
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
def call_agy(prompt, model):
    r = subprocess.run([AGY, '-p', prompt, '--model', model, '--print-timeout', '300s'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace',
                       cwd=CWD, timeout=360)
    return r.returncode, r.stdout, r.stderr


def chunk_done(path, items):
    if not os.path.exists(path):
        return False
    try:
        d = jload(path)
        return all(it['id'] in d and norm(it, d[it['id']])[0] is not None for it in items)
    except Exception:
        return False


def run_chunk(template, vi, exam_id, outdir, name, md, items, model):
    jp = os.path.join(outdir, name + '.json')
    good = {}
    if os.path.exists(jp):  # giu cau da dat, chi lam lai cau hong
        try:
            old = jload(jp)
            for it in items:
                if it['id'] in old:
                    res, _ = norm(it, old[it['id']])
                    if res is not None:
                        good[it['id']] = res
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
            extra = '\n\nLẦN TRẢ LỜI TRƯỚC BỊ LỖI:\n' + '\n'.join(
                f'- {i}: {"; ".join(e)[:200]}' for i, e in list(errs_by_id.items())[:8]) + \
                '\nHãy trả lại JSON ĐẦY ĐỦ cho mọi câu trên (vẫn chỉ JSON, không công cụ).'
        prompt = build_prompt(template, md, pending, vi, extra)
        if len(prompt) > MAX_PROMPT:
            prompt = build_prompt(template, md, pending, vi)
        if len(prompt) > MAX_PROMPT:
            log(f'{exam_id}/{name} CANH BAO prompt {len(prompt)} ky tu > {MAX_PROMPT}')
        with _lock:
            stats['calls'] += 1
            stats['retries'] += 1 if attempt else 0
        ta = time.time()
        try:
            code, out, serr = call_agy(prompt, model)
        except Exception as e:
            code, out, serr = -1, '', f'{type(e).__name__}: {e}'
        with open(os.path.join(outdir, name + '.raw.txt'), 'w', encoding='utf-8') as f:
            f.write(out)
        if code != 0 or not out.strip():
            log(f'{exam_id}/{name} lan {attempt + 1}: agy loi code={code} {serr[:200]}')
            errs_by_id = {it['id']: ['agy loi/rong'] for it in pending}
            continue
        try:
            byid = to_byid(parse_json(out))
        except Exception as e:
            log(f'{exam_id}/{name} lan {attempt + 1}: JSON hong ({e}) {time.time() - ta:.0f}s')
            errs_by_id = {it['id']: ['JSON hong'] for it in pending}
            continue
        errs_by_id, still = {}, []
        for it in pending:
            r = byid.get(it['id'])
            res, errs = norm(it, r) if r is not None else (None, ['thieu trong ket qua'])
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
    log(f'{exam_id}/{name} {"XONG" if not pending else "CON HONG " + str(len(pending))} '
        f'trong {time.time() - t0:.0f}s')
    return not pending


def merge(exam_id, out_dir):
    res = {}
    for p in sorted(glob.glob(os.path.join(out_dir, exam_id, 'm*.json'))):
        res.update(jload(p))
    jsave(os.path.join(out_dir, exam_id + '.qa.json'), res)
    return res


# ---------------------------------------------------------------- ap sua
def apply_fix(v, f):
    fld = f['field']
    if 'không có lỗi' in f.get('why', '').lower():
        return False, 'model tu ghi khong co loi'
    if fld in ('script_vi', 'options_vi'):
        arr = list(v.get(fld) or [])
        i = f['i']
        if not 0 <= i < len(arr):
            return False, 'chi so ngoai pham vi'
        line = arr[i]
        if f.get('old'):
            if f['old'] not in line:
                return False, 'old khong khop'
            new = line.replace(f['old'], f['new'], 1).strip()
        else:
            new = f['new'].strip()
        if not new:
            return False, 'rong'
        if new == line:
            return False, 'khong doi'
        if foreign(new):
            return False, 'chu Nhat ngoai 「」'
        arr[i] = new
        v[fld] = arr
        return True, ''
    if fld in ('explain_vi', 'traps_vi'):
        new = f['new'].strip()
        if not new:
            return False, 'rong'
        if new == (v.get(fld) or '').strip():
            return False, 'khong doi'
        if foreign(new):
            return False, 'chu Nhat ngoai 「」'
        if fld == 'explain_vi' and '「' not in new:
            return False, 'explain thieu 「」'
        v[fld] = new
        return True, ''
    return False, 'field khong ap duoc: ' + fld


def apply_exam(eid, vi_dir, res):
    vp = os.path.join(vi_dir, eid + '.vi.json')
    bp = os.path.join(vi_dir, eid + '.vi.before_qa.json')
    if not os.path.exists(bp):
        shutil.copyfile(vp, bp)
    vi = jload(bp)  # luon ap tu ban goc de chay lai khong bi ap doi
    applied, skipped = 0, []
    for iid, r in res.items():
        if iid not in vi:
            continue
        for f in r.get('fixes', []):
            if f['field'] == 'answer':
                continue
            ok, reason = apply_fix(vi[iid], f)
            if ok:
                applied += 1
            else:
                skipped.append(f"{iid} {f['field']}: {reason}")
    jsave(vp, vi)
    log(f'{eid}: ap {applied} fix, bo qua {len(skipped)}')
    for s in skipped[:10]:
        log('   bo qua ' + s)


def write_summary(out_dir):
    tong = ['exam\titem\tfield\twhy']
    nghi = ['exam\titem\tnote']
    for p in sorted(glob.glob(os.path.join(out_dir, 'n2-*.qa.json'))):
        eid = os.path.basename(p)[:-len('.qa.json')]
        for iid, r in sorted(jload(p).items()):
            for f in r.get('fixes', []):
                why = clean(f.get('why'))
                if f['field'] == 'answer':
                    note = clean(f.get('note'))
                    nghi.append(f'{eid}\t{iid}\t{note}')
                    tong.append(f'{eid}\t{iid}\tanswer\t{note} | {why}')
                else:
                    tong.append(f'{eid}\t{iid}\t{f["field"]}\t{why}')
    for name, lines in (('tong_hop.tsv', tong), ('nghi_dap_an.tsv', nghi)):
        with open(os.path.join(out_dir, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')


def main():
    global LOG
    ap = argparse.ArgumentParser()
    ap.add_argument('exam', nargs='?')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--only', help='vd m4 (chi mondai do)')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--model', default=MODEL)
    ap.add_argument('--items-dir', default=os.path.join(ROOT, 'build', 'items'))
    ap.add_argument('--vi-dir', default=os.path.join(ROOT, 'build', 'gemini'))
    ap.add_argument('--out-dir', default=QA_DIR)
    a = ap.parse_args()
    if not a.all and not a.exam:
        ap.error('can <exam_id> hoac --all')
    if a.all:
        ids = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(a.items_dir, 'n2-*.json'))
                     if os.path.exists(os.path.join(a.vi_dir, os.path.basename(p)[:-5] + '.vi.json')))
    else:
        ids = [a.exam]
    os.makedirs(a.out_dir, exist_ok=True)
    os.makedirs(CWD, exist_ok=True)
    LOG = os.path.join(a.out_dir, 'run.log')
    template = open(PROMPT_FILE, encoding='utf-8').read()
    only = int(a.only.lstrip('mM')) if a.only else None
    jobs = []
    for eid in ids:
        exam = jload(os.path.join(a.items_dir, eid + '.json'))
        base = os.path.join(a.vi_dir, eid + '.vi.before_qa.json')
        if not os.path.exists(base):
            base = os.path.join(a.vi_dir, eid + '.vi.json')
        vi = jload(base)  # QA luon doi chieu ban goc Gemini
        outdir = os.path.join(a.out_dir, eid)
        os.makedirs(outdir, exist_ok=True)
        for name, md, items in make_chunks(template, exam, vi):
            if only is not None and md['n'] != only:
                continue
            jp = os.path.join(outdir, name + '.json')
            if a.force and os.path.exists(jp):
                os.remove(jp)
            if not chunk_done(jp, items):
                jobs.append((eid, outdir, name, md, items, vi))
    log(f'bat dau: {len(jobs)} lo can chay, workers={a.workers}, model={a.model}, apply={a.apply}')
    t0 = time.time()

    def safe(j):
        try:
            return run_chunk(template, j[5], j[0], j[1], j[2], j[3], j[4], a.model)
        except Exception as e:
            log(f'{j[0]}/{j[2]} NGOAI LE: {type(e).__name__}: {e}')
            return False

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        res = list(ex.map(safe, jobs))
    results = {}
    for eid in ids:
        results[eid] = merge(eid, a.out_dir)
        n_ok = sum(1 for r in results[eid].values() if r['ok'] and not r['fixes'])
        n_loi = len(results[eid]) - n_ok
        log(f'{eid}.qa.json: {len(results[eid])} cau, ok {n_ok}, co loi/ghi chu {n_loi}')
    if a.apply:
        for eid in ids:
            apply_exam(eid, a.vi_dir, results[eid])
    write_summary(a.out_dir)
    samples = [(eid, iid, f) for eid in ids for iid, r in sorted(results[eid].items())
               for f in r['fixes'] if f['field'] != 'answer'][:5]
    for eid, iid, f in samples:
        if f.get('old'):
            log(f'MAU {eid} {iid} {f["field"]}[{f["i"]}]: "{f["old"][:80]}" -> "{f["new"][:80]}" ({f["why"][:120]})')
        else:
            log(f'MAU {eid} {iid} {f["field"]}: "{f["new"][:120]}" ({f["why"][:120]})')
    log(f'xong {time.time() - t0:.0f}s: lo OK {sum(res)}/{len(jobs)}, goi {stats["calls"]}, '
        f'goi lai {stats["retries"]}, cau dat {stats["ok"]}, cau hong {stats["fail"]}')


if __name__ == '__main__':
    main()
