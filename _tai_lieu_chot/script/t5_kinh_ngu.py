# -*- coding: utf-8 -*-
# Opus: xuat phan kinh ngu Tu 5: bang dong tu dac biet + kinh ngu da ra (問題7 + nghe 問題4) kem cau that
import json, re, os, glob, collections

W = r'd:\N2\JLPT N2 - 32 đề web\data'
NH = r'd:\N2\_du_doan\nhan'
OUTDIR = r'd:\N2\_tai_lieu_chot\ban_nhap\tab5'
os.makedirs(OUTDIR, exist_ok=True)
TAG = re.compile(r'<[^>]+>')
CIRC = '①②③④'


def L(p):
    s = open(p, encoding='utf-8').read()
    return json.loads(s[s.index('= {') + 2:].rstrip().rstrip(';'))


def ja(t):
    t = TAG.sub('', t or '')
    t = re.sub(r'(?<=[\u3000-\u9fff\uff00-\uffef])[ \u3000]+(?=[\u3000-\u9fff\uff00-\uffef])', '', t)
    t = t.replace('()', '（　）').replace('( )', '（　）')
    return re.sub(r'\s+', ' ', t).strip().replace('|', '/')


def short(t, n=200):
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'


g = json.load(open(os.path.join(NH, 'ngu_phap.json'), encoding='utf-8'))
n4 = json.load(open(os.path.join(NH, 'nghe_m4.json'), encoding='utf-8'))
kg = {k: v for k, v in g.items() if 'kinh' in v['nhom'] or 'kinh' in v.get('loai', '')}
k4 = {k: v for k, v in n4.items() if v.get('kinh_ngu')}

QD = {}
for fp in glob.glob(os.path.join(W, 'n2-*.js')):
    o = L(fp)
    for sec in o['sections']:
        for m in sec['mondai']:
            for q in m['qs']:
                QD[q['id']] = (o, q)
ND = {}
for fp in glob.glob(os.path.join(W, 'nghe', 'n2-*.js')):
    o = L(fp)
    for m in o['mondai']:
        for it in m['items']:
            ND[it['id']] = (o, it)


def kyl(i):
    y, m = i[3:10].split('-')
    return f'{int(m)}/{y}'


# tan suat bieu hien (gom theo goc)
def goc(b):
    for k in ('越し', '覧', 'おいで', '呼び', '遠慮', 'いらっしゃ', 'させていただ', 'いただけるとありがた', 'いただけると助か', '申し上げ', '承', 'どうかされ', '構いなく', '見え', 'まい', '伺', 'ございま', 'いたす', 'お待たせ', 'お〜になる', 'お〜です', 'お〜して'):
        if k in b:
            return k
    return b


cnt = collections.Counter()
ex = collections.defaultdict(set)
for k, v in list(kg.items()) + list(k4.items()):
    b = v.get('diem_np') or v.get('bieu_hien')
    cnt[goc(b)] += 1
    ex[goc(b)].add(b)

out = []
s = '## Kính ngữ đã ra trong 32 kỳ\n\n'
s += f'Kính ngữ chiếm {len(kg)} câu 問題7 và {len(k4)} câu nghe 問題4 trong 32 kỳ (khoảng 1 câu 問題7 + 1,5 câu nghe mỗi kỳ). Ở 問題7 nó hay rơi vào câu 9–12. Bảng xếp theo số lần ra:\n\n'
s += '| Biểu hiện (các dạng đã ra) | Số lần |\n| --- | --- |\n'
for k, c in cnt.most_common():
    s += f'| {" · ".join(sorted(ex[k]))} | {c} |\n'
out.append(s)

s = '## Câu kính ngữ thật — 問題7\n\nĐọc câu, đoán trước rồi xem đáp án. Hỏi trước tiên: ai làm hành động? Người trên làm → tôn kính (お〜になる, いらっしゃる). Mình làm → khiêm nhường (お〜する, 伺う, 参る).\n\n'
for k in sorted(kg, key=lambda x: x):
    if k not in QD:
        continue
    o, q = QD[k]
    a = int(q['a'])
    ops = [ja(x['t']) for x in q['o']]
    item = f'- **{kyl(k)}** {ja(q["s"])}\n'
    item += '    - ' + ' '.join(f'{CIRC[i]} {t}' for i, t in enumerate(ops)) + '\n'
    item += f'    - Đáp án {CIRC[a-1]} {ops[a-1]}: {short(q["o"][a-1].get("r", ""), 230)}\n'
    if len((s + item).encode('utf-8')) > 5800:
        out.append(s)
        s = ''
    s += item
out.append(s)

s = '## Kính ngữ trong nghe 問題4\n\nCâu nói của người kia, rồi câu đáp đúng. Bẫy hay gặp: câu đáp dùng kính ngữ sai vai (mình tự dùng tôn kính cho mình).\n\n'
for k in sorted(k4):
    if k not in ND:
        continue
    o, it = ND[k]
    a = int(it['answer'])
    at = next((x for x in it['options'] if int(x['so']) == a), None)
    item = f'- **{kyl(k)}** 「{ja(it.get("question_ja", ""))}」 ({k4[k]["bieu_hien"]}: {k4[k].get("nghia", "")})\n'
    if at:
        item += f'    - Đáp: {ja(at["text"])} ({at.get("vi", "")})\n'
    if len((s + item).encode('utf-8')) > 5800:
        out.append(s)
        s = ''
    s += item
out.append(s)
for i, c in enumerate(out, 1):
    open(os.path.join(OUTDIR, f'k{i:02d}.md'), 'w', encoding='utf-8').write(c)
print('khuc', len(out), [len(c.encode()) for c in out])
