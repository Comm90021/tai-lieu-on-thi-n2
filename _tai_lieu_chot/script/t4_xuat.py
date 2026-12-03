# -*- coding: utf-8 -*-
# Opus: xuat Tu 4 (tu kana) thanh markdown, chia khuc <= 6 KB
import json, re, os

D = json.load(open(r'd:\N2\_tai_lieu_chot\ban_nhap\t4_kana_raw.json', encoding='utf-8'))
OUTDIR = r'd:\N2\_tai_lieu_chot\ban_nhap\tab4'
os.makedirs(OUTDIR, exist_ok=True)
GAN = ('2025-07', '2025-12', '2026-07')
de, sach = D['de'], D['sach']


def ky_label(x):
    y, m = x.split('/')[0].split('-')
    return f'{int(m)}/{y[2:]}'


def clean(s):
    s = re.sub(r'\s+', ' ', s or '').strip().replace('|', '/')
    return s[:70]


def nghia_of(k):
    for x in sach.get(k, []):
        if x['sach'] in ('Mimikara_N2', '2500TANGO_N2') and x['nghia']:
            return clean(x['nghia'])
    ns = de.get(k, {}).get('nghia', [])
    ns = [n for n in ns if not n.lower().startswith('cách đọc sai')]
    if ns:
        return clean(min(ns, key=len) if len(ns) > 1 else ns[0])
    for x in sach.get(k, []):
        if x['nghia']:
            return clean(x['nghia'])
    return ''


def mon_label(lst):
    names = {'m3': 'Q3', 'm4': 'Q4', 'm5': 'Q5', 'm6': 'Q6'}
    out = []
    for x in lst:
        ky, m = x.split('/')
        out.append(f'{ky_label(x)} {names.get(m, m)}')
    return ', '.join(sorted(set(out)))


A_h, A_k, B_h, B_k = [], [], [], []
for k, v in de.items():
    if not v['dap_an']:
        continue
    if any(x.split('/')[0] in GAN for x in v['dap_an']):
        continue
    row = (len(v['dap_an']), k, nghia_of(k), mon_label(v['dap_an']))
    (A_h if v['kind'] == 'hira' else A_k).append(row)

seen = {k for k, v in de.items() if v['dap_an']}
pool = set()
for k, lst in sach.items():
    if any(x['sach'] in ('Mimikara_N2', '2500TANGO_N2') for x in lst):
        pool.add(k)
for k, v in de.items():
    if v['nhieu'] and not v['dap_an']:
        pool.add(k)
for k in pool:
    if k in seen:
        continue
    kind = 'kata' if re.match(r'^[\u30a0-\u30ff]', k) else 'hira'
    n = nghia_of(k)
    if not n:
        continue
    nh = de.get(k, {}).get('nhieu', [])
    note = 'nhiễu ' + ky_label(sorted(nh)[-1]) if nh else ''
    (B_h if kind == 'hira' else B_k).append((len(nh), k, n, note))

A_h.sort(key=lambda r: (-r[0], r[1])); A_k.sort(key=lambda r: (-r[0], r[1]))
B_h.sort(key=lambda r: (-r[0], r[1])); B_k.sort(key=lambda r: (-r[0], r[1]))


def table(rows, head3):
    lines = ['| Từ | Nghĩa | ' + head3 + ' |', '| --- | --- | --- |']
    for r in rows:
        lines.append(f'| {r[1]} | {r[2]} | {r[3]} |')
    return lines


parts = []
parts.append(('A1', '## Hiragana — đã từng là đáp án (học trước)\n\nCột cuối = kỳ và mondai đã hỏi (Q4 = 文脈規定, Q5 = 言い換え, Q6 = 用法). Đã bỏ từ vừa hỏi ở 7/2025, 12/2025, 7/2026.\n\n', table(A_h, 'Đã hỏi')))
parts.append(('A2', '## Katakana — đã từng là đáp án\n\n', table(A_k, 'Đã hỏi')))
parts.append(('B1', '## Hiragana — trong sách N2 hoặc từng làm nhiễu, chưa là đáp án\n\nLướt cột Nghĩa, dừng ở từ không nhận ra.\n\n', table(B_h, 'Ghi chú')))
parts.append(('B2', '## Katakana — trong sách N2 hoặc từng làm nhiễu, chưa là đáp án\n\n', table(B_k, 'Ghi chú')))

idx = 0
summary = []
for name, head, lines in parts:
    chunk = head + lines[0] + '\n' + lines[1] + '\n'
    first = True
    for ln in lines[2:]:
        if len((chunk + ln + '\n').encode('utf-8')) > 6000:
            idx += 1
            open(os.path.join(OUTDIR, f'{idx:02d}_{name}.md'), 'w', encoding='utf-8').write(chunk)
            chunk = lines[0] + '\n' + lines[1] + '\n'
        chunk += ln + '\n'
    idx += 1
    open(os.path.join(OUTDIR, f'{idx:02d}_{name}.md'), 'w', encoding='utf-8').write(chunk)
    summary.append((name, len(lines) - 2))
print(summary, 'so khuc', idx)
