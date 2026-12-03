# -*- coding: utf-8 -*-
# W2: xuat Tu ngu phap (mondai 7-9) -> _tai_lieu_chot/ban_nhap/w2_tu_ngu_phap.md
import json, re, os, glob

DU_DOAN = r'd:\N2\_du_doan\ket_qua\danh_sach_on.json'
NHAN = r'd:\N2\_du_doan\nhan\ngu_phap.json'
DATA_DIR = r'd:\N2\JLPT N2 - 32 đề web\data'
OUT = r'd:\N2\_tai_lieu_chot\ban_nhap\w2_tu_ngu_phap.md'

TAG = re.compile(r'<[^>]+>')
SPACE_JA = re.compile(r'(?<=[\u3000-\u9fff\uff00-\uffef])[ \u3000]+(?=[\u3000-\u9fff\uff00-\uffef])')
BLANK = re.compile(r'\(\s*\)|（[\s\u3000]*）')


def clean_ja(t):
    t = TAG.sub('', t or '')
    t = SPACE_JA.sub('', t)
    return t.strip()


def norm_key(t):
    t = t or ''
    t = t.replace('〜', '').replace('～', '')
    t = re.sub(r'[\s\u3000]+', '', t)
    return t


def load_js(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('= {')
    return json.loads(s.rstrip().rstrip(';')[i + 2:])


# Chi so cau hoi bunpou theo id
qs_by_id = {}
for fp in sorted(glob.glob(os.path.join(DATA_DIR, 'n2-*.js'))):
    base = os.path.basename(fp)
    if base in ('index.js', 'du_doan.js') or base.startswith('du-doan'):
        continue
    obj = load_js(fp)
    for sec in obj.get('sections', []):
        if sec.get('key') != 'bunpou':
            continue
        for mon in sec.get('mondai', []):
            for q in mon.get('qs', []):
                qs_by_id[q['id']] = q

# Nguon diem ngu phap cho 問題7 (theo id cau)
nhan = json.load(open(NHAN, encoding='utf-8'))
cands = {}  # norm diem -> list of (ky, id)
for qid, v in nhan.items():
    if v.get('m') != 7:
        continue
    ky = qid[3:10]  # n2-2015-07-33 -> 2015-07
    cands.setdefault(norm_key(v.get('diem_np')), []).append((ky, qid))
for k in cands:
    cands[k].sort(reverse=True)  # ky moi nhat truoc

danh = json.load(open(DU_DOAN, encoding='utf-8'))['G']
assert len(danh) == 100, len(danh)


def ky_text(ky):
    y, m = ky.split('-')
    return f'{int(m)}/{y}'


def cut_vi(vi, limit=120):
    vi = (vi or '').strip()
    if len(vi) <= limit:
        return vi
    parts = re.split(r'(?<=[.。!?！？])\s+', vi)
    out = ''
    for p in parts:
        if len(out) + len(p) + (1 if out else 0) <= limit:
            out = (out + ' ' + p).strip()
        else:
            break
    return out


def example(khoa):
    """Tra ve (ky, cau_da_dien, dich) hoac None."""
    key = norm_key(khoa)
    skipped = []
    for ky, qid in cands.get(key, []):
        q = qs_by_id.get(qid)
        if not q:
            skipped.append(qid + ' (khong thay cau)')
            continue
        ans_i = q.get('a', 0) - 1
        opts = q.get('o', [])
        if not (0 <= ans_i < len(opts)):
            skipped.append(qid + ' (dap an loi)')
            continue
        ans = clean_ja(opts[ans_i]['t'])
        s = clean_ja(q['s'])
        if '\n' in s or '\n' in (q.get('s') or '').strip():
            skipped.append(qid + ' (hoi thoai nhieu dong)')
            continue
        if '/' in ans or not ans:
            skipped.append(qid + ' (dap an dang ghep ' + ans + ')')
            continue
        mm = BLANK.search(s)
        if not mm:
            skipped.append(qid + ' (khong co o trong)')
            continue
        filled = s[:mm.start()] + '**' + ans + '**' + s[mm.end():]
        dich = cut_vi(q.get('vi', ''))
        if not dich:
            skipped.append(qid + ' (thieu vi)')
            continue
        return ky, filled, dich, ans, skipped
    return None, None, None, None, skipped


lines = ['### Tủ ngữ pháp (問題7–9)', '',
         'Ngữ pháp không có nhịp lặp theo kỳ; chỉ tần suất là có ích. Kiểm ngược trên 5 kỳ gần nhất: danh sách điểm ngữ pháp ra nhiều nhất trúng 18% số câu ngữ pháp, gấp đôi chọn ngẫu nhiên (10%). Khoảng một nửa số câu ngữ pháp của một kỳ là điểm đã từng hỏi trong 32 đề.', '']

groups = [(1, 25, 'Hạng 1–25 (học kỹ)'), (26, 50, 'Hạng 26–50'),
          (51, 75, 'Hạng 51–75'), (76, 100, 'Hạng 76–100 (lướt)')]

report = {'co_vi_du': 0, 'bo_vi_du': [], 'khong_khop_nhan': [], 'dap_an_khong_khop_khoa': [], 'bo_qua_ghi_chu': []}
for lo, hi, title in groups:
    lines.append(f'#### {title}')
    lines.append('')
    for idx in range(lo - 1, hi):
        it = danh[idx]
        khoa = it['khoa']
        hang = idx + 1
        ky_gn = ky_text(it['gan_nhat'])
        nghia = (it.get('nghia') or '').strip()
        head = f"**{khoa}** — {nghia} · ra {it['so_lan']} lần, gần nhất {ky_gn}"
        lines.append(head)
        ky, filled, dich, ans, skipped = example(khoa)
        if skipped:
            report['bo_qua_ghi_chu'].append(f'Hạng {hang} {khoa}: bỏ qua {skipped}')
        if filled is None:
            report['bo_vi_du'].append(f'Hạng {hang} {khoa}')
        else:
            report['co_vi_du'] += 1
            if norm_key(ans) != norm_key(khoa) and norm_key(khoa) not in norm_key(ans) and norm_key(ans) not in norm_key(khoa):
                report['dap_an_khong_khop_khoa'].append(f'Hạng {hang} {khoa} -> đáp án {ans}')
            lines.append(f'    - Ví dụ (問題7, {ky_text(ky)}): {filled}')
            lines.append(f'    - Dịch: {dich}')
        lines.append('')
    lines.append('')

text = '\n'.join(lines).rstrip() + '\n'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)

print('co vi du:', report['co_vi_du'], '/ 100')
print('bo vi du (khong co cau 問題7 hop le):', len(report['bo_vi_du']))
for x in report['bo_vi_du']:
    print('   ', x)
print('dap an khong khop khoa (kiem tay):', len(report['dap_an_khong_khop_khoa']))
for x in report['dap_an_khong_khop_khoa']:
    print('   ', x)
print('ghi chu bo qua cau:', len(report['bo_qua_ghi_chu']))
for x in report['bo_qua_ghi_chu'][:40]:
    print('   ', x)
print('ghi:', OUT)
