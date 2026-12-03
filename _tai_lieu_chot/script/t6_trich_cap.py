# -*- coding: utf-8 -*-
# Opus: tim cau 問題7 co dap an va mot phuong an sai gan giong nhau (cap de nham)
import json, re, glob, os, difflib

DATA = r'd:\N2\JLPT N2 - 32 đề web\data'
OUT = r'd:\N2\_tai_lieu_chot\ban_nhap\t6_cap_raw.json'
TAG = re.compile(r'<[^>]+>')


def load_js(p):
    s = open(p, encoding='utf-8').read()
    return json.loads(s[s.index('= {') + 2:].rstrip().rstrip(';'))


def norm(t):
    return re.sub(r'[\s\u3000]+', '', TAG.sub('', t or ''))


rows = []
for fp in sorted(glob.glob(os.path.join(DATA, 'n2-*.js'))):
    o = load_js(fp)
    for sec in o['sections']:
        if sec['key'] != 'bunpou':
            continue
        for m in sec['mondai']:
            if m['n'] != 7:
                continue
            for q in m['qs']:
                a = int(q['a'])
                ops = [norm(x['t']) for x in q['o']]
                ca = ops[a - 1]
                best = None
                for i, t in enumerate(ops, 1):
                    if i == a:
                        continue
                    r = difflib.SequenceMatcher(None, ca, t).ratio()
                    if best is None or r > best[0]:
                        best = (r, i)
                rows.append({'id': q['id'], 'ky': o['id'][3:], 'no': q['no'], 's': norm(q['s']), 'vi': q.get('vi', ''),
                             'o': ops, 'a': a, 'gan': best[1], 'do_giong': round(best[0], 2),
                             'r_dung': q['o'][a - 1].get('r', ''), 'r_gan': q['o'][best[1] - 1].get('r', ''),
                             'm_dung': q['o'][a - 1].get('m', ''), 'm_gan': q['o'][best[1] - 1].get('m', ''),
                             'gn': q.get('gn', ''), 'ex': q.get('ex', '')})
rows.sort(key=lambda r: -r['do_giong'])
json.dump(rows, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(rows), 'cau m7')
import collections
print(collections.Counter(round(r['do_giong'], 1) for r in rows))
for r in rows[:80]:
    print(r['do_giong'], r['ky'], r['o'][r['a'] - 1], '|', r['o'][r['gan'] - 1])
