# -*- coding: utf-8 -*-
# Opus: xuat De du doan chot (doc m1-9 + dap an doc hieu + nghe) thanh markdown, khuc <= 6 KB
import json, re, os

W = r'd:\N2\JLPT N2 - 32 đề web\data'
OUTDIR = r'd:\N2\_tai_lieu_chot\ban_nhap\tab7'
os.makedirs(OUTDIR, exist_ok=True)
TAG = re.compile(r'<[^>]+>')
URL = 'https://comm90021.github.io/tai-lieu-on-thi-n2/JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/'


def L(p):
    s = open(p, encoding='utf-8').read()
    return json.loads(s[s.index('= {') + 2:].rstrip().rstrip(';'))


def ja(t):
    t = TAG.sub('', (t or '').replace('<u>', '【').replace('</u>', '】'))
    t = re.sub(r'(?<=[\u3000-\u9fff\uff00-\uffef])[ \u3000]+(?=[\u3000-\u9fff\uff00-\uffef])', '', t)
    return re.sub(r'\s+', ' ', t).strip().replace('|', '/')


def short(t, n=230):
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'


D = L(os.path.join(W, 'du-doan-chot.js'))
N = L(os.path.join(W, 'nghe', 'du-doan-chot.js'))
CIRC = '①②③④'
chunks, cur = [], ''


def add(s):
    global cur
    if len((cur + s).encode('utf-8')) > 5800 and cur:
        chunks.append(cur)
        cur = ''
    cur += s


def label(q):
    src = q.get('src') or {}
    return src.get('label', '')


# d1: cach lam + bang dap an
ans = {}
for sec in D['sections']:
    for m in sec['mondai']:
        ans[int(m['n'])] = ''.join(str(q['a']) for q in m['qs'])
nans = {int(m['n']): ''.join(str(it['answer']) for it in m['items']) for m in N['mondai']}
d1 = '## Cách làm và bảng đáp án\n\n'
d1 += f'Làm trên web trước, có giờ và audio: [Làm đề chốt (105 phút + nghe)]({URL}#/lam/du-doan-chot). Đề ghép từ câu thật của các kỳ trước, chọn theo quy luật ra đề. Làm xong mới đọc phần dưới.\n\n'
d1 += '| Phần | Mondai | Đáp án theo thứ tự câu |\n| --- | --- | --- |\n'
for n in sorted(ans):
    d1 += f'| Đọc | 問題{n} | {" ".join(ans[n])} |\n'
for n in sorted(nans):
    d1 += f'| Nghe | 問題{n} | {" ".join(nans[n])} |\n'
open(os.path.join(OUTDIR, 'd1.md'), 'w', encoding='utf-8').write(d1)

# d2: ngon ngu m1-9
first = True
for sec in D['sections']:
    if sec['key'] == 'dokkai':
        continue
    for m in sec['mondai']:
        n = int(m['n'])
        head = f'## 問題{n} {m.get("ja", "")}\n\n' if not first else f'## 言語知識 — 問題{n} {m.get("ja", "")}\n\n'
        first = False
        if n == 9:
            pid = str(m['qs'][0].get('p') or m.get('p') or '')
            ps = D['passages'].get(pid) if pid else None
            if ps is None and D['passages']:
                ps = [v for k, v in D['passages'].items() if 'du-doan-chot' in k and '9' in k[-3:]] or None
                ps = ps[0] if ps else None
            if ps:
                head += 'Bài:\n\n' + '\n\n'.join(ja(x) for x in ps['p']) + '\n\n'
        add(head)
        for q in m['qs']:
            a = int(q['a'])
            ops = [ja(o['t']) for o in q['o']]
            s = ja(q.get('s', ''))
            line = f'- **{q["no"]}.** {s}' if s else f'- **{q["no"]}.**'
            line += f' ({label(q)})\n' if label(q) else '\n'
            line += '    - ' + ' '.join(f'{CIRC[i]} {t}' for i, t in enumerate(ops)) + '\n'
            if n == 8 and q.get('tt'):
                order = ' → '.join(ops[i - 1] for i in q['tt'])
                line += f'    - Đáp án ★ = {CIRC[a-1]} {ops[a-1]} · thứ tự: {order}\n'
            else:
                line += f'    - Đáp án {CIRC[a-1]} {ops[a-1]} — {short(q.get("gn") or q["o"][a-1].get("r", ""), 200)}\n'
            add(line)
        add('\n')

# dap an doc hieu ngan
dk = [m for sec in D['sections'] if sec['key'] == 'dokkai' for m in sec['mondai']]
s = '## 読解 問題10–14 — đáp án và lý do 1 dòng\n\nBài đọc đầy đủ ở trên web.\n\n'
add(s)
for m in dk:
    for q in m['qs']:
        a = int(q['a'])
        add(f'- **{q["no"]}** (問題{m["n"]}) {ja(q.get("s",""))[:80]} → {CIRC[a-1]} {ja(q["o"][a-1]["t"])[:60]}\n')
add('\n')
chunks.append(cur)
cur = ''
for i, c in enumerate(chunks, 1):
    open(os.path.join(OUTDIR, f'd2_{i:02d}.md'), 'w', encoding='utf-8').write(c)
n2 = len(chunks)

# d3: nghe
chunks = []
add('## Nghe — câu hỏi, đáp án, câu then chốt\n\nCách luyện: nghe câu đó trên web, rồi đọc dòng "Then chốt" ở đây, nghe lại lần 2 và bắt cho được đúng câu đó. Câu then chốt thường nằm ở 1/3 cuối đoạn hội thoại.\n\n')
for m in N['mondai']:
    add(f'### 問題{m["n"]} {m.get("kind","")}\n\n')
    for it in m['items']:
        a = int(it['answer'])
        ops = it['options']
        at = next((o for o in ops if int(o['so']) == a), None)
        q = it.get('question_ja') or ''
        if int(m['n']) == 4:
            q = '「' + q + '」'
        line = f'- **{it["no"]}.** {q}\n'
        if at:
            line += f'    - Đáp án {a}: {at["text"]} ({at.get("vi","")})\n'
        line += f'    - Then chốt: {short(it.get("explain_vi",""), 420)}\n'
        tr = (it.get('traps_vi') or '').split('\n')[0]
        if tr:
            line += f'    - Bẫy: {short(tr, 200)}\n'
        add(line)
    add('\n')
chunks.append(cur)
for i, c in enumerate(chunks, 1):
    open(os.path.join(OUTDIR, f'd3_{i:02d}.md'), 'w', encoding='utf-8').write(c)
print('d2 khuc', n2, 'd3 khuc', len(chunks))
