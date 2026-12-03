# Ghi phần đuôi Tủ 3 còn thiếu (từ dòng 1262 của t3_full.md, mục とりかかります) ra 2 file ~bằng nhau,
# và sửa chữ phồn thể/giản thể lẫn vào nguồn (别 -> 別).
import pathlib

TAB = pathlib.Path(r'd:\N2\_tai_lieu_chot\ban_nhap\tab')
BN = pathlib.Path(r'd:\N2\_tai_lieu_chot\ban_nhap')
for p in [BN / 'w3_tu_tu_vung.md', TAB / 't3_full.md'] + sorted(TAB.glob('t3*_0*.md')):
    t = p.read_text(encoding='utf-8')
    if '别' in t:
        p.write_text(t.replace('别', '別'), encoding='utf-8')
        print('sua 别 ->', p.name)
nguon = TAB.joinpath('t3_full.md').read_text(encoding='utf-8').splitlines()
assert nguon[1261].startswith('- **とりかかります**'), nguon[1261]
duoi = [x for x in nguon[1261:]]
muc = [i for i, x in enumerate(duoi) if x.startswith('- **') or x.startswith('## ')]
tong = len('\n'.join(duoi).encode('utf-8'))
cat = next(i for i in muc if len('\n'.join(duoi[:i]).encode('utf-8')) >= tong / 2)
for k, phan in enumerate([duoi[:cat], duoi[cat:]], 1):
    s = '\n'.join(phan).strip('\n') + '\n'
    TAB.joinpath(f't3_duoi_{k}.md').write_text(s, encoding='utf-8')
    print(f't3_duoi_{k}.md', len(s.encode('utf-8')), 'bytes,', sum(1 for x in phan if x.startswith('- **')), 'muc,',
          sum(1 for x in phan if x.startswith('## ')), 'tieu de')
