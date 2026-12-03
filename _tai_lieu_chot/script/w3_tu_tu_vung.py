# W3: tu vung (問題1-6) -> ban_nhap/w3_tu_tu_vung.md
import json, re, glob, os
from collections import defaultdict

BASE = r'd:\N2\JLPT N2 - 32 đề web\data'
TV = r'd:\N2\_du_doan\nhan\tu_vung.json'
OUT = r'd:\N2\_tai_lieu_chot\ban_nhap\w3_tu_tu_vung.md'
RECENT = [(2025, 7), (2025, 12), (2026, 7)]
RECENT_SET = set(RECENT)
WARN = []

def load_js(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('= {')
    return json.loads(s.rstrip().rstrip(';')[i + 2:])

def order(k):
    return k[0] * 100 + k[1]

def lab(k):
    return f"{k[1]}/{k[0]}"

TAG = re.compile(r'<[^>]+>')
JP = r'[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]'
JSPACE = re.compile(r'(?<=%s)\s+(?=%s)' % (JP, JP))
BLANK = re.compile(r'\(\s*\)|（[\s\u3000]*）')

def clean(t):
    t = TAG.sub('', t)
    t = JSPACE.sub('', t)
    return t.strip()

def underlined(s):
    m = re.search(r'<u>(.*?)</u>', s)
    return clean(m.group(1)) if m else None

# nap du lieu de (ky, so cau) -> cau hoi
qmap = {}
for f in glob.glob(os.path.join(BASE, 'n2-*.js')):
    mt = re.fullmatch(r'n2-(\d{4})-(\d{2})\.js', os.path.basename(f))
    if not mt:
        continue
    y, m = int(mt[1]), int(mt[2])
    obj = load_js(f)
    for sec in obj['sections']:
        for md in sec['mondai']:
            for q in md['qs']:
                if q['id'] != f'n2-{y}-{m:02d}-{q["no"]}':
                    WARN.append(f'id lech: {q["id"]} tai {f}')
                qmap[(y, m, q['no'])] = (sec['key'], md['n'], q)

def ans_of(q):
    return clean(q['o'][q['a'] - 1]['t'])

def wrong_of(q):
    a = q['a']
    return [clean(o['t']) for i, o in enumerate(q['o']) if i != a - 1]

def fill(s, ans):
    s2 = TAG.sub('', s)
    mt = BLANK.search(s2)
    if not mt:
        WARN.append(f'khong co o trong: {s}')
        return None
    a, b = mt.start(), mt.end()
    while a > 0 and s2[a - 1] in ' 　':
        a -= 1
    while b < len(s2) and s2[b] in ' 　':
        b += 1
    s2 = s2[:a] + '**' + ans + '**' + s2[b:]
    return JSPACE.sub('', s2).strip()

# nap tu_vung
tv = json.load(open(TV, encoding='utf-8'))
rows = []
for rid, r in tv.items():
    mt = re.fullmatch(r'n2-(\d{4})-(\d{2})-(\d+)', rid)
    if not mt:
        WARN.append(f'id tu vung la: {rid}')
        continue
    k = (int(mt[1]), int(mt[2]))
    no = int(mt[3])
    hit = qmap.get((k[0], k[1], no))
    if hit is None:
        WARN.append(f'khong thay cau trong de: {rid}')
        q = None
    else:
        q = hit[2]
        if hit[1] != r['m']:
            WARN.append(f'm lech {rid}: tu_vung m={r["m"]} de n={hit[1]}')
    rows.append(dict(id=rid, k=k, no=no, m=r['m'], lemma=r['lemma'], doc=r['doc'],
                     nghia=r['nghia'], tu_loai=r.get('tu_loai', ''), q=q))

rows.sort(key=lambda x: (order(x['k']), x['no']))
print('so dong tu vung:', len(rows))

def by_lemma(sel):
    d = defaultdict(list)
    for r in sel:
        d[r['lemma']].append(r)
    return d

# Nhom A: phu to (m == 3)
m3 = [r for r in rows if r['m'] == 3]
A_map = by_lemma(m3)
A_items = []
for lem, occ in A_map.items():
    last = occ[-1]
    recent = any(r['k'] in RECENT_SET for r in occ)
    A_items.append((-len(occ), -order(last['k']), lem, occ, recent))
A_items.sort(key=lambda x: (x[0], x[1]))
A_lemmas = set(A_map.keys())

A_lines = []
for _, _, lem, occ, recent in A_items:
    last = occ[-1]
    q = last['q']
    ks = ', '.join(lab(r['k']) for r in occ)
    head = f"**{lem}**"
    if last['doc']:
        head += f" ({last['doc']})"
    head += f" — {last['nghia']} · {len(occ)} lần: {ks}"
    if recent:
        head += ' · vừa ra, khả năng thấp'
    A_lines.append(head)
    if q is not None:
        ans = ans_of(q)
        if ans != lem:
            WARN.append(f'A: dap an {ans} khac lemma {lem} ({last["id"]})')
        ex = fill(q['s'], ans)
        if ex is not None:
            A_lines.append(f"    - Ví dụ: {ex}")
        A_lines.append(f"    - Bẫy cùng câu: {', '.join(wrong_of(q))}")
    A_lines.append('')

# Nhom B: tu da hoi >= 2 ky, khong ra 3 ky gan nhat, khong phai phu to nhom A
all_by = by_lemma(rows)
B_items = []
for lem, occ in all_by.items():
    if lem in A_lemmas:
        continue
    kys = {r['k'] for r in occ}
    if len(kys) < 2 or (kys & RECENT_SET):
        continue
    last = occ[-1]
    B_items.append((-len(occ), -order(last['k']), lem, occ))
B_items.sort(key=lambda x: (x[0], x[1]))

B_lines = []
for _, _, lem, occ in B_items:
    last = occ[-1]
    ks = ', '.join(f"{lab(r['k'])} (問題{r['m']})" for r in occ)
    head = f"**{lem}**"
    if last['doc']:
        head += f" ({last['doc']})"
    head += f" — {last['nghia']} · {len(occ)} lần: {ks}"
    B_lines.append(head)
    B_lines.append('')

# Nhom C: cach doc (m == 1), tru 3 ky gan nhat
C_lines = []
nC = 0
for r in sorted([r for r in rows if r['m'] == 1 and r['k'] not in RECENT_SET],
                key=lambda x: (-order(x['k']), x['no'])):
    q = r['q']
    if q is None:
        continue
    target = underlined(q['s']) or r['lemma']
    ans = ans_of(q)
    if ans != r['doc']:
        WARN.append(f'C: dap an {ans} khac doc {r["doc"]} ({r["id"]})')
    C_lines.append(f"**{target}** → {ans} (sai: {', '.join(wrong_of(q))}) · {lab(r['k'])}")
    C_lines.append('')
    nC += 1

# Nhom D: chu Han (m == 2), tru 3 ky gan nhat
D_lines = []
nD = 0
for r in sorted([r for r in rows if r['m'] == 2 and r['k'] not in RECENT_SET],
                key=lambda x: (-order(x['k']), x['no'])):
    q = r['q']
    if q is None:
        continue
    target = underlined(q['s']) or r['doc']
    ans = ans_of(q)
    if ans != r['lemma']:
        WARN.append(f'D: dap an {ans} khac lemma {r["lemma"]} ({r["id"]})')
    D_lines.append(f"**{target}** → {ans} (sai: {', '.join(wrong_of(q))}) · {lab(r['k'])}")
    D_lines.append('')
    nD += 1

# Nhom E: tu dich cua 3 ky gan nhat
E_lines = []
nE = 0
for k in RECENT:
    seen = []
    for r in sorted([r for r in rows if r['k'] == k], key=lambda x: x['no']):
        if r['lemma'] in [s for s, _ in seen]:
            continue
        seen.append((r['lemma'], r['doc']))
    nE += len(seen)
    items = [f"{l} ({d})" if d else l for l, d in seen]
    E_lines.append(f"{lab(k)}: " + ', '.join(items))
    E_lines.append('')

print('so muc: A=%d B=%d C=%d D=%d E=%d (tu)' % (len(A_items), len(B_items), nC, nD, nE))

out = ['### Tủ từ vựng (問題1–6)', '',
       '#### A. Tiền tố / hậu tố 語形成 (問題3)',
       '問題3 chỉ có 3 câu nhưng phụ tố lặp lại rất nhiều: học hết danh sách này mất khoảng 30 phút.', '']
out += A_lines
out += ['#### B. Từ đã hỏi ≥ 2 lần, không ra ở 3 kỳ gần nhất (問題1–6)',
        'Luật nghỉ 3 kỳ: một từ đã hỏi gần như không bị hỏi lại trong 3 kỳ kế tiếp (chỉ 3 ngoại lệ trong 32 kỳ), sau đó trở lại bình thường. Đây là các từ đủ điều kiện ra lại.', '']
out += B_lines
out += ['#### C. Cách đọc 漢字読み đã ra (問題1), trừ 3 kỳ gần nhất',
        'Đọc lướt để quen kiểu bẫy: thêm/bớt trường âm (う), âm ngắt (っ), hàng đục (゛).', '']
out += C_lines
out += ['#### D. Chữ Hán 表記 đã ra (問題2), trừ 3 kỳ gần nhất',
        'Bẫy là chữ cùng âm hoặc giống hình; nhìn nghĩa từng chữ để chọn.', '']
out += D_lines
out += ['#### E. Danh sách bỏ qua: từ đích của 3 kỳ gần nhất',
        'Khoảng 90 từ này gần như chắc không bị hỏi lại ở 12/2026 (luật nghỉ 3 kỳ: trong 32 kỳ chỉ 3 ngoại lệ). Không cần ôn.', '']
out += E_lines

# Nhom F: tu tuong thanh / tuong hinh (moi m 1-6)
F_rows = [r for r in rows if r['tu_loai'] == 'tu_tuong_thanh']
F_kys = {r['k'] for r in F_rows}
print('F: so dong =', len(F_rows), '; so ky co tu tuong thanh =', len(F_kys), '/', len(set(r['k'] for r in rows)))
# ky co dong m == 4 la tu tuong thanh (kiem tra cau 21/32)
F_items = []
for lem, occ in by_lemma(F_rows).items():
    last = occ[-1]
    recent = any(r['k'] in RECENT_SET for r in occ)
    F_items.append((-len(occ), -order(last['k']), lem, occ, recent))
F_items.sort(key=lambda x: (x[0], x[1]))
F_lines = []
for _, _, lem, occ, recent in F_items:
    last = occ[-1]
    ks = ', '.join(f"{lab(r['k'])} (問題{r['m']})" for r in occ)
    head = f"**{lem}** — {last['nghia']} · {len(occ)} lần: {ks}"
    if recent:
        head += ' · vừa ra'
    F_lines.append(head)
    F_lines.append('')
out += ['#### F. Từ tượng thanh/tượng hình đã ra (mọi 問題1–6)',
        'Từ tượng thanh/tượng hình xuất hiện ở 28/32 kỳ. Học nhóm này để nhận ra nghĩa khi gặp lại.', '']
out += F_lines

# Nhom G: cap dong nghia 言い換え (m == 5), tru 3 ky gan nhat
G_rows = [r for r in rows if r['m'] == 5]
tot = 0
hit = 0
for r in G_rows:
    if r['k'] not in RECENT_SET:
        pass
# kiem tra cau 52%: 10 ky gan nhat, cau m == 5 ma lemma da tung hoi o ky truoc
ky_sorted = sorted(set(r['k'] for r in rows), key=order)
last10 = ky_sorted[-10:]
for r in G_rows:
    if r['k'] in last10:
        tot += 1
        earlier = [x for x in rows if x['lemma'] == r['lemma'] and order(x['k']) < order(r['k'])]
        if earlier:
            hit += 1
print('G kiem tra: 10 ky gan nhat, cau m5 =', tot, ', lemma da hoi truoc =', hit, '=', round(100 * hit / tot, 1) if tot else 0, '%')
G_lines = []
nG = 0
for r in sorted([r for r in G_rows if r['k'] not in RECENT_SET],
                key=lambda x: (-order(x['k']), x['no'])):
    q = r['q']
    if q is None:
        continue
    target = underlined(q['s']) or r['lemma']
    ans = ans_of(q)
    G_lines.append(f"**{target}** → {ans} (sai: {', '.join(wrong_of(q))}) · {lab(r['k'])} — nghĩa: {r['nghia']}")
    G_lines.append('')
    nG += 1
print('so muc: F=%d G=%d' % (len(F_items), nG))
out += ['#### G. Cặp đồng nghĩa 言い換え (問題5), trừ 3 kỳ gần nhất',
        '52% câu 問題5 của 10 kỳ gần nhất là từ đã từng bị hỏi. Học cặp từ → cách nói lại.', '']
out += G_lines

text = '\n'.join(out).rstrip() + '\n'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)
print('WARN:', len(WARN))
for w in WARN[:60]:
    print(' -', w)
