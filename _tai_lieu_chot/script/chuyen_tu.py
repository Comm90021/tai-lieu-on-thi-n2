# Chuyển 3 file tủ (w1, w2, w3) sang định dạng danh sách cho Claude Docs và chia khúc <= 12 KB.
# Kết quả: d:\N2\_tai_lieu_chot\ban_nhap\tab\t1_01.md ... (t1 = tủ 即時応答, t2 = ngữ pháp, t3 = từ vựng)
import re
import pathlib

BN = pathlib.Path(r'd:\N2\_tai_lieu_chot\ban_nhap')
OUT = BN / 'tab'
OUT.mkdir(exist_ok=True)
for cu in OUT.glob('t*.md'):
    cu.unlink()

CJK = re.compile(r'[\u4e00-\u9fff]')


def bo_doc_thua(line):
    # "スタイル (すたいる)" -> "スタイル": bỏ cách đọc khi từ không có chữ Hán
    def f(m):
        return m.group(0) if CJK.search(m.group(1)) else m.group(1)
    return re.sub(r'([^\s,()]+) \(([^)]+)\)', f, line)


def chuyen(src):
    lines = src.read_text(encoding='utf-8').splitlines()
    out = []
    for i, ln in enumerate(lines):
        if i == 0 and ln.startswith('### '):
            continue  # tiêu đề tab do Opus viết sẵn
        if ln.startswith('#### '):
            out.append('## ' + ln[5:])
        elif ln.startswith('### '):
            out.append('## ' + ln[4:])
        elif ln.startswith('**'):
            out.append('- ' + ln)
        elif re.match(r'^(7|12)/20\d\d: ', ln):
            out.append(bo_doc_thua(ln))
        else:
            out.append(ln)
    return '\n'.join(out).strip('\n') + '\n'


def chia(text, lim=12000):
    khoi = re.split(r'\n\n(?=## |- \*\*)', text.strip('\n'))
    chunks, cur = [], ''
    for b in khoi:
        cand = (cur + '\n\n' + b) if cur else b
        if cur and len(cand.encode('utf-8')) > lim:
            chunks.append(cur)
            cur = b
        else:
            cur = cand
    if cur:
        chunks.append(cur)
    return chunks


for ten, nguon in [('t1', 'w1_tu_l4.md'), ('t2', 'w2_tu_ngu_phap.md'), ('t3', 'w3_tu_tu_vung.md')]:
    text = chuyen(BN / nguon)
    (OUT / f'{ten}_full.md').write_text(text, encoding='utf-8')
    ds = chia(text)
    for k, c in enumerate(ds, 1):
        (OUT / f'{ten}_{k:02d}.md').write_text(c.strip('\n') + '\n', encoding='utf-8')
    print(ten, len(text.encode('utf-8')), 'bytes,', len(ds), 'khuc:',
          [len(c.encode('utf-8')) for c in ds])
