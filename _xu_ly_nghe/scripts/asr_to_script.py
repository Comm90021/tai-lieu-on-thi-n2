r"""Bien ban chep loi ASR (whisper) thanh script chuan cho tung cau de nghe N2 (Gemini qua agy).

Chay:  py -I -X utf8 asr_to_script.py <ky>        vd: py -I -X utf8 asr_to_script.py 2025-12

Dau vao : build\asr\<ky>\lines.json        [{start, end, text}] (giay theo mp3 goc)
          build\<ky>\segments.json          {segments: [{file, start, end}]} (moc cat tung cau)
          build\items\n2-<ky>.json          schema HOP_DONG muc 4 (script rong)
Dau ra  : build\asr_script\<ky>\<mondai>.json  (ket qua da kiem, {item_id: {script, options?}})
          build\asr_script\<ky>\<mondai>.raw.txt (stdout tho lan cuoi)
          build\asr_script\<ky>\loi.tsv        (cau hong sau khi het retry)
          build\items\n2-<ky>.before_asr.json  (sao luu items cu, chi tao 1 lan)
          build\items\n2-<ky>.json             (ghi script, status.script = true neu du)
"""
import json, os, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

ROOT = r'd:\N2\_xu_ly_nghe'
AGY = r'C:\Users\user\AppData\Local\agy\bin\agy.exe'
MODEL = 'gemini-3.8-flash-high'
CWD = os.path.join(ROOT, 'build', 'gemini_cwd')
MAX_PROMPT = 19000
MAX_RETRY = 2
WORKERS = 5
SP_RE = re.compile(r'^(ナ|男\d?|女\d?)$')
OPT_COUNT = {3: 4, 4: 3}   # 問題3: 4 phuong an, 問題4: 3 cau dap

_lock = threading.Lock()


def log(msg):
    with _lock:
        print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)


def jload(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def jsave(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(o, f, ensure_ascii=False, indent=1)


def parse_json(text):
    t = text.strip()
    m = re.search(r'```(?:json)?\s*(.*?)```', t, re.S)
    if m:
        t = m.group(1).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    a, b = t.find('{'), t.rfind('}')
    if a != -1 and b > a:
        return json.loads(t[a:b + 1])
    raise ValueError('khong parse duoc JSON')


def asr_window(item, segs, lines):
    """Cac dong ASR co trung diem thoi gian nam trong [start, end] cua file cau."""
    fname = os.path.basename(item['audio'])
    seg = segs.get(fname)
    if seg is None:
        return None
    out = []
    for l in lines:
        mid = (float(l['start']) + float(l['end'])) / 2
        if seg[0] <= mid <= seg[1]:
            out.append(l['text'].strip())
    return out


def check_item(it, r, need_opts):
    errs = []
    if not isinstance(r, dict):
        return None, ['muc khong phai object']
    sc = r.get('script')
    if not isinstance(sc, list) or len(sc) < 2:
        errs.append('script can it nhat 2 dong')
        sc = None
    else:
        for x in sc:
            if not (isinstance(x, dict) and isinstance(x.get('sp'), str) and SP_RE.match(x['sp'].strip())
                    and isinstance(x.get('ja'), str) and x['ja'].strip()):
                errs.append('dong script sai sp/ja: ' + str(x)[:60])
                sc = None
                break
    opts = None
    if need_opts:
        ov = r.get('options')
        want = OPT_COUNT[it['_mondai_n']]
        if not isinstance(ov, list) or len(ov) != want or not all(isinstance(x, str) and x.strip() for x in ov):
            errs.append(f'options can {want} muc chuoi khac rong')
        else:
            opts = [x.strip() for x in ov]
    if errs:
        return None, errs
    res = {'script': [{'sp': x['sp'].strip(), 'ja': x['ja'].strip()} for x in sc]}
    if need_opts:
        res['options'] = opts
    return res, []


INSTR = """Bạn là biên tập viên script đề nghe JLPT N2.
Dưới đây là BẢN NGHE CHÉP TỰ ĐỘNG (whisper, có thể sai chữ) của các câu thuộc MỘT mondai đề nghe N2.
Mỗi câu có: id, câu hỏi (question_ja), phương án in sẵn (printed_options, có thể rỗng), đáp án đúng (answer, số thứ tự), và asr_lines (các dòng chép lời).

NHIỆM VỤ: viết lại SCRIPT CHUẨN cho từng câu, đúng phong cách script đề JLPT:
- Các mondai 1, 2, 3, 5: dòng đầu là người dẫn, sp "ナ", nói tình huống và câu hỏi (theo ASR).
- Các lượt thoại tách theo người nói: sp "男" hoặc "女"; khi có từ 3 người trở lên dùng "男1", "男2", "女1", "女2"...
- Nếu ASR có câu hỏi lặp lại ở cuối, giữ lại thành dòng sp "ナ".
- 問題4 (即時応答): KHÔNG có người dẫn. Dòng đầu là câu nói của người thứ nhất; các dòng sau là 3 câu đáp, mỗi câu một dòng, sp theo người nói.
- Chỉ sửa lỗi nhận dạng rõ ràng dựa vào ngữ cảnh (chữ Hán/kana sai, đồng âm). KHÔNG bịa thêm nội dung không có trong ASR. Giữ đúng thứ tự nội dung trong ASR. Không dịch sang tiếng Việt ở bước này.
- Mỗi câu phải có ít nhất 2 dòng script.
- Chỉ với câu có printed_options RỖNG: trả thêm "options" là mảng chữ các phương án đọc trong audio (mondai 3: 4 phương án; mondai 4: 3 câu đáp). Câu đã có printed_options thì KHÔNG trả "options".

QUY TẮC ĐẦU RA: chỉ trả JSON, không dùng công cụ, không giải thích, không markdown.
Định dạng:
{"<id>": {"script": [{"sp": "ナ", "ja": "..."}, {"sp": "男", "ja": "..."}]}, "<id khác>": {"script": [...], "options": ["...", "...", "..."]}}
"""


def build_prompt(mondai_n, mondai_kind, items, extra=''):
    data = []
    for it in items:
        d = {'id': it['id'], 'question_ja': it.get('question_ja') or '',
             'printed_options': [o.get('text') or '' for o in it.get('options', [])],
             'answer': it['answer'], 'asr_lines': it['_asr']}
        data.append(d)
    head = f"MONDAI {mondai_n} ({mondai_kind})\n\n"
    return INSTR + '\n' + head + 'DU LIEU:\n' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + extra


def call_agy(prompt):
    r = subprocess.run([AGY, '-p', prompt, '--model', MODEL, '--print-timeout', '300s'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=CWD, timeout=360)
    return r.returncode, r.stdout, r.stderr


def pack(mondai_n, kind, items):
    """Chia lo sao cho prompt <= MAX_PROMPT."""
    lots, cur = [], []
    for it in items:
        if cur and len(build_prompt(mondai_n, kind, cur + [it])) > MAX_PROMPT:
            lots.append(cur)
            cur = []
        cur.append(it)
    if cur:
        lots.append(cur)
    return lots


def run_lot(ky, mondai_n, kind, items, outdir, name):
    good, errs_by_id, pending = {}, {}, list(items)
    for attempt in range(MAX_RETRY + 1):
        if not pending:
            break
        extra = ''
        if errs_by_id:
            extra = ('\n\nLẦN TRẢ LỜI TRƯỚC BỊ LỖI KIỂM TRA:\n' +
                     '\n'.join(f'- {i}: {"; ".join(e)[:200]}' for i, e in list(errs_by_id.items())[:8]) +
                     '\nHãy trả lại JSON ĐẦY ĐỦ cho các id trên, đã sửa lỗi (chỉ JSON, không công cụ).')
        prompt = build_prompt(mondai_n, kind, pending, extra)
        try:
            code, out, serr = call_agy(prompt)
        except Exception as e:
            code, out, serr = -1, '', f'{type(e).__name__}: {e}'
        with open(os.path.join(outdir, name + '.raw.txt'), 'w', encoding='utf-8') as f:
            f.write(out)
        if code != 0 or not out.strip():
            log(f'{name} lan {attempt + 1}: agy loi code={code} {serr[:200]}')
            errs_by_id = {it['id']: ['agy loi/rong'] for it in pending}
            continue
        try:
            d = parse_json(out)
            if isinstance(d, list):
                d = {x.get('id'): x for x in d if isinstance(x, dict)}
        except Exception as e:
            log(f'{name} lan {attempt + 1}: JSON hong ({e})')
            errs_by_id = {it['id']: ['JSON hong'] for it in pending}
            continue
        errs_by_id, still = {}, []
        for it in pending:
            r = d.get(it['id'])
            res, errs = check_item(it, r, it['_need_opts']) if r is not None else (None, ['thieu trong ket qua'])
            if res is not None:
                good[it['id']] = res
            else:
                errs_by_id[it['id']] = errs
                still.append(it)
        pending = still
        log(f'{name} lan {attempt + 1}: {len(items) - len(pending)}/{len(items)} cau dat')
        for i, e in errs_by_id.items():
            log(f'   {i}: {"; ".join(e)[:300]}')
    jsave(os.path.join(outdir, name + '.json'), good)
    if pending:
        with open(os.path.join(outdir, 'loi.tsv'), 'a', encoding='utf-8') as f:
            for it in pending:
                f.write(f'{ky}\t{name}\t{it["id"]}\t{"; ".join(errs_by_id.get(it["id"], ["?"]))}\n')
    return good


def main():
    if len(sys.argv) < 2:
        print('dung: asr_to_script.py <ky>  (vd 2025-12)')
        sys.exit(2)
    ky = sys.argv[1]
    b = os.path.join(ROOT, 'build')
    items_path = os.path.join(b, 'items', f'n2-{ky}.json')
    lines = jload(os.path.join(b, 'asr', ky, 'lines.json'))
    segs_raw = jload(os.path.join(b, ky, 'segments.json'))['segments']
    segs = {s['file']: (float(s['start']), float(s['end'])) for s in segs_raw}
    exam = jload(items_path)
    outdir = os.path.join(b, 'asr_script', ky)
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(CWD, exist_ok=True)

    jobs, missing = [], []
    for md in exam['mondai']:
        cand = []
        for it in md['items']:
            asr = asr_window(it, segs, lines)
            if asr is None:
                missing.append(it['id'] + ' (khong co moc cat)')
                continue
            if not asr:
                missing.append(it['id'] + ' (khong co dong ASR)')
                continue
            it['_asr'] = asr
            it['_mondai_n'] = md['n']
            it['_need_opts'] = (md['n'] in OPT_COUNT) and not any((o.get('text') or '').strip() for o in it.get('options', []))
            cand.append(it)
        for k, lot in enumerate(pack(md['n'], md.get('kind', ''), cand), 1):
            jobs.append((md, lot, f'm{md["n"]}' + (f'p{k}' if k > 1 else '')))
    for m in missing:
        log('THIEU: ' + m)
    log(f'bat dau: {len(jobs)} lo, workers={WORKERS}, model={MODEL}')

    def work(job):
        md, lot, name = job
        return run_lot(ky, md['n'], md.get('kind', ''), lot, outdir, name)

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        results = list(ex.map(work, jobs))
    got = {}
    for r in results:
        got.update(r)
    # Ghi ket qua da kiem vao items
    bak = items_path.replace('.json', '.before_asr.json')
    if not os.path.exists(bak):
        shutil.copyfile(items_path, bak)
    n_ok = 0
    for md in exam['mondai']:
        for it in md['items']:
            for k in ('_asr', '_mondai_n', '_need_opts'):
                it.pop(k, None)
            res = got.get(it['id'])
            if res is None:
                continue
            it['script'] = res['script']
            if 'options' in res:
                it['options'] = [{'so': i + 1, 'text': t, 'vi': '', 'img': None} for i, t in enumerate(res['options'])]
            it['script_asr'] = True
            it.pop('ocr_loi', None)
            n_ok += 1
    total = sum(len(md['items']) for md in exam['mondai'])
    exam['status']['script'] = (n_ok == total)
    jsave(items_path, exam)
    jsave(os.path.join(outdir, 'all.json'), got)
    log(f'XONG {time.time() - t0:.0f}s: co script {n_ok}/{total} cau; status.script={exam["status"]["script"]}')


if __name__ == '__main__':
    main()
