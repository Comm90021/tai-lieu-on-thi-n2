# Chia lại phần Tủ 3 chưa gửi (t3_03..t3_07) thành khúc <= 6 KB: tab\t3b_01.md, t3b_02.md, ...
# Đồng thời in số mục ("- **") theo từng tiêu đề "## " của t1_full, t2_full, t3_full để đối chiếu.
import re
import pathlib

TAB = pathlib.Path(r'd:\N2\_tai_lieu_chot\ban_nhap\tab')
for cu in TAB.glob('t3b_*.md'):
    cu.unlink()
con = '\n\n'.join(TAB.joinpath(f't3_{k:02d}.md').read_text(encoding='utf-8').strip('\n') for k in range(3, 8))
khoi = re.split(r'\n\n(?=## |- \*\*)', con)
chunks, cur = [], ''
for b in khoi:
    cand = (cur + '\n\n' + b) if cur else b
    if cur and len(cand.encode('utf-8')) > 6000:
        chunks.append(cur)
        cur = b
    else:
        cur = cand
if cur:
    chunks.append(cur)
for k, c in enumerate(chunks, 1):
    TAB.joinpath(f't3b_{k:02d}.md').write_text(c + '\n', encoding='utf-8')
print('t3b:', len(chunks), 'khuc', [len(c.encode('utf-8')) for c in chunks])
print('dau t3b_01:', chunks[0].splitlines()[0][:60])

for ten in ['t1_full.md', 't2_full.md', 't3_full.md']:
    dem, h = {}, '(dau)'
    for ln in TAB.joinpath(ten).read_text(encoding='utf-8').splitlines():
        if ln.startswith('## '):
            h = ln[3:40]
            dem[h] = 0
        elif ln.startswith('- **'):
            dem[h] = dem.get(h, 0) + 1
    print(ten, dem)
