# -*- coding: utf-8 -*-
# Opus: trich tu viet bang kana (hiragana / katakana) tu 32 de (moji m3-6) + 4 sach
import json, re, glob, os, collections

DATA = r'd:\N2\JLPT N2 - 32 đề web\data'
TV = r'd:\N2\tu vung'
OUT = r'd:\N2\_tai_lieu_chot\ban_nhap\t4_kana_raw.json'

TAG = re.compile(r'<[^>]+>')
HIRA = re.compile(r'^[\u3041-\u309f\u30fc]{2,}$')
KATA = re.compile(r'^[\u30a0-\u30ff\u30fc・]{2,}$')
U = re.compile(r'<u>(.*?)</u>')


def load_js(p):
    s = open(p, encoding='utf-8').read()
    i = s.index('= {')
    return json.loads(s[i + 2:].rstrip().rstrip(';'))


def norm(w):
    w = TAG.sub('', w or '').strip()
    w = re.sub(r'[\s\u3000]+', '', w)
    return w


def stem(w):
    # bo duoi bien hoa thuong gap de gom
    for suf in ('している', 'した', 'して', 'する'):
        if w.endswith(suf) and len(w) - len(suf) >= 2:
            return w[:-len(suf)]
    return w


rec = collections.defaultdict(lambda: {'dap_an': [], 'nhieu': [], 'nghia': set(), 'vi_du': []})
for fp in sorted(glob.glob(os.path.join(DATA, 'n2-*.js'))):
    o = load_js(fp)
    ky = o['label'] if 'label' in o else o['id']
    for sec in o['sections']:
        if sec['key'] != 'moji':
            continue
        for m in sec['mondai']:
            n = m['n']
            if n not in (3, 4, 5, 6):
                continue
            for q in m['qs']:
                words = []
                if n == 6:
                    # dung phap: tu nam o tieu de cau
                    w = norm(q.get('w') or q.get('word') or q.get('s', ''))
                    words.append((w, True, ''))
                    if not HIRA.match(w) and not KATA.match(w):
                        words = []
                if n == 5:
                    mm = U.search(q.get('s', ''))
                    if mm:
                        words.append((norm(mm.group(1)), True, q.get('gn', '')))
                if n in (4, 5):
                    for i, op in enumerate(q['o'], 1):
                        words.append((norm(op['t']), i == int(q['a']) if n == 4 else False, op.get('m', '')))
                for w, is_ans, nghia in words:
                    if not w:
                        continue
                    kind = 'hira' if HIRA.match(w) else 'kata' if KATA.match(w) else None
                    if not kind:
                        continue
                    k = stem(w)
                    r = rec[k]
                    r['kind'] = kind
                    (r['dap_an'] if is_ans else r['nhieu']).append(f"{o['id'][3:]}/m{n}")
                    if nghia:
                        r['nghia'].add(nghia[:80])
                    if is_ans and len(r['vi_du']) < 2:
                        r['vi_du'].append({'s': TAG.sub('', q.get('s', ''))[:120], 'vi': q.get('vi', '')[:160], 'ky': o['id'][3:], 'm': n})

# sach
sach = collections.defaultdict(list)
for f, cw, cr, cn in (('Mimikara_N2.md', 2, 1, 4), ('2500TANGO_N2.md', None, None, None), ('TANGO_3000.md', 1, 2, 4), ('1170_MIMIKARA_N1.md', 2, 1, 4)):
    p = os.path.join(TV, f)
    lines = open(p, encoding='utf-8').read().splitlines()
    hdr = None
    for ln in lines:
        if not ln.startswith('|'):
            continue
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        if hdr is None or cells[0] == 'STT':
            hdr = cells
            continue
        if set(cells[0]) <= set('-: '):
            continue
        d = dict(zip(hdr, cells))
        kanji = d.get('KANJI') or d.get('Từ vựng') or d.get('Từ') or ''
        hira = d.get('HIRAGANA') or d.get('Cách đọc') or ''
        nghia = d.get('NGHĨA') or d.get('Nghĩa') or ''
        w = norm(kanji) or norm(hira)
        if kanji in ('', '-', '—'):
            w = norm(hira)
        if HIRA.match(w) or KATA.match(w):
            sach[stem(w)].append({'sach': f.split('.')[0], 'w': w, 'nghia': nghia[:80]})

out = {'de': {}, 'sach': {}}
for k, r in rec.items():
    out['de'][k] = {'kind': r['kind'], 'dap_an': r['dap_an'], 'nhieu': r['nhieu'], 'nghia': sorted(r['nghia']), 'vi_du': r['vi_du'], 'trong_sach': [x['sach'] for x in sach.get(k, [])]}
for k, v in sach.items():
    out['sach'][k] = v
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
de = out['de']
print('tu kana trong de:', len(de), 'hira', sum(v['kind'] == 'hira' for v in de.values()), 'kata', sum(v['kind'] == 'kata' for v in de.values()))
print('la dap an:', sum(bool(v['dap_an']) for v in de.values()))
print('tu kana trong sach:', len(sach), collections.Counter(x[0]['sach'] for x in sach.values()))
top = sorted(de.items(), key=lambda kv: -(len(kv[1]['dap_an']) * 2 + len(kv[1]['nhieu'])))
for k, v in top[:40]:
    print(k, v['kind'], len(v['dap_an']), len(v['nhieu']), v['nghia'][:1])
