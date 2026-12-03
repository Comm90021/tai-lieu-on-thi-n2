# -*- coding: utf-8 -*-
# W1: tu ket xuat "Tu 即時応答 (nghe 問題4)" -> _tai_lieu_chot/ban_nhap/w1_tu_l4.md
import json, re, glob
from collections import defaultdict

BASE = "d:/N2"
NGHE_DIR = BASE + "/JLPT N2 - 32 đề web/data/nghe"
N4_PATH = BASE + "/_du_doan/nhan/nghe_m4.json"
L4_PATH = BASE + "/_du_doan/ket_qua/danh_sach_on.json"
OUT = BASE + "/_tai_lieu_chot/ban_nhap/w1_tu_l4.md"

BAY = {
    "hieu_nguoc": "hiểu ngược nghĩa biểu hiện",
    "sai_vai": "đáp như thể mình là người kia (nhầm vai)",
    "lac_de": "đáp lạc đề, chỉ giống từ",
    "sai_thoi_diem": "nhầm thời điểm (đã/chưa xảy ra)",
    "lap_tu": "lặp lại từ của câu nói",
}

JA = r'\u3000-\u9fff\uff00-\uffef'


def norm(s):
    return re.sub(r'[〜～\s]', '', s or '')


def clean_ja(s):
    s = re.sub(r'<[^>]+>', '', s or '')
    s = re.sub(r'(?<=[%s])\s+(?=[%s])' % (JA, JA), '', s)
    return s.strip()


def clean_vi(s):
    s = re.sub(r'<[^>]+>', '', s or '')
    return re.sub(r'\s+', ' ', s).strip()


def label(ky):
    return "%d/%s" % (int(ky[5:]), ky[:4])


def load_js(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('= {')
    return json.loads(s.rstrip().rstrip(';')[i + 2:])


# --- nguon ---
items = {}
for p in sorted(glob.glob(NGHE_DIR + "/n2-????-??.js")):
    obj = load_js(p)
    for m in obj['mondai']:
        if m['n'] == 4:
            for it in m['items']:
                items[it['id']] = it

n4 = json.load(open(N4_PATH, encoding='utf-8'))
L4 = json.load(open(L4_PATH, encoding='utf-8'))['L4']


def ky_of(rid):
    return rid[3:10]


def no_of(rid):
    return int(rid.split('-m4-')[1])


by_norm = defaultdict(list)
for rid, rec in n4.items():
    by_norm[norm(rec['bieu_hien'])].append(rid)


def latest_id(key):
    ids = by_norm.get(key, [])
    if not ids:
        return None
    return max(ids, key=lambda r: (ky_of(r), no_of(r)))


missing = []


def sample_block(sample_id, nghia, so_lan_text, header_bold=None):
    """Tra ve list dong markdown cho 1 muc, hoac None neu thieu du lieu."""
    rec = n4[sample_id]
    it = items.get(sample_id)
    if it is None:
        missing.append((sample_id, "không có câu trong file nghe"))
        return None
    try:
        opt = it['options'][it['answer'] - 1]
        q = clean_ja(it['question_ja'])
        ans = clean_ja(opt['text'])
        dich = clean_vi(it['script'][0]['vi'])
        dich_opt = clean_vi(opt['vi'])
    except (KeyError, IndexError, TypeError):
        missing.append((sample_id, "thiếu trường dữ liệu"))
        return None
    if not q or not ans or not dich or not dich_opt:
        missing.append((sample_id, "câu rỗng"))
        return None
    ky = ky_of(sample_id)
    bold = header_bold or rec['bieu_hien']
    lines = [
        "**%s** — %s · %s, gần nhất %s" % (bold, nghia, so_lan_text, label(ky)),
        "    - Đề %s câu %s: 「%s」 → đáp đúng: 「%s」" % (label(ky), it['no'], q, ans),
        "    - Dịch: %s → %s" % (dich, dich_opt),
    ]
    bay = BAY.get(rec.get('bay'))
    if bay:
        lines.append("    - Bẫy hay gặp: %s" % bay)
    return lines


out = []
out.append("### Tủ 即時応答 (nghe 問題4)")
out.append("")

# ---- Nhom A ----
out.append("#### A. Nhịp 3 kỳ: ưu tiên số 1")
out.append("")
out.append("Biểu hiện 即時応答 hay quay lại đúng sau 3 kỳ (1,5 năm): 16 kỳ gần nhất có 20 lần lấy lại từ kỳ cách 3 lượt, chỉ 2 lần từ kỳ liền trước. Kỳ cách 12/2026 ba lượt là 7/2025.")
out.append("")
a_ids = sorted([k for k in n4 if k.startswith('n2-2025-07-m4-')], key=no_of)
a_keys = set()
a_count = 0
L4_by_norm = {norm(x['khoa']): x for x in L4}
for rid in a_ids:
    key = norm(n4[rid]['bieu_hien'])
    if key in a_keys:
        continue
    a_keys.add(key)
    sid = latest_id(key)
    rec = n4[sid]
    if key in L4_by_norm:
        so_lan = L4_by_norm[key]['so_lan']
    else:
        so_lan = len(by_norm[key])
    blk = sample_block(sid, n4[rid]['nghia'], "ra %d lần" % so_lan)
    if blk:
        out.extend(blk)
        out.append("")
        a_count += 1

# ---- Nhom B ----
out.append("#### B. Ra nhiều nhất")
out.append("")
out.append("Danh sách xếp theo tần suất (đã bỏ biểu hiện vừa ra ở 12/2025, 7/2026). Kiểm ngược trên 5 kỳ gần nhất: danh sách đứng đầu trúng khoảng 40% số câu 問題4.")
out.append("")
b_count = 0
b_skip_gan = 0
b_skip_a = 0
for x in L4:
    if b_count >= 40:
        break
    if x['gan_nhat'] in ('2025-12', '2026-07'):
        b_skip_gan += 1
        continue
    key = norm(x['khoa'])
    if key in a_keys:
        b_skip_a += 1
        continue
    sid = latest_id(key)
    if sid is None:
        missing.append((x['khoa'], "không khớp biểu hiện nào trong nghe_m4.json"))
        continue
    blk = sample_block(sid, x['nghia'], "ra %d lần" % x['so_lan'])
    if blk:
        out.extend(blk)
        out.append("")
        b_count += 1

# ---- Nhom C ----
out.append("#### C. Vừa ra ở 12/2025 và 7/2026: để cuối")
out.append("")
out.append("Biểu hiện vừa ra ở 2 kỳ gần nhất gần như không lặp lại ngay (12% so với 25% nếu ngẫu nhiên). Học cuối cùng nếu còn giờ.")
out.append("")
c_count = 0
for ky in ('2025-12', '2026-07'):
    ids = sorted([k for k in n4 if ky_of(k) == ky], key=no_of)
    seen = set()
    parts = []
    for rid in ids:
        rec = n4[rid]
        key = norm(rec['bieu_hien'])
        if key in seen:
            continue
        seen.add(key)
        parts.append("%s (%s)" % (rec['bieu_hien'], rec['nghia']))
    out.append("**%s**: %s" % (label(ky), " · ".join(parts)))
    out.append("")
    c_count += len(parts)

text = "\n".join(out).rstrip() + "\n"
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)

print("A:", a_count, "muc")
print("B:", b_count, "muc; bo do gan_nhat:", b_skip_gan, "; bo do da o A:", b_skip_a)
print("C: ", c_count, "bieu hien (2 ky)")
print("Thieu du lieu:", missing)
print("Ghi:", OUT)
