# Đồng bộ file nguồn Tủ 3 với 4 chỗ đã sửa khi gửi phần đuôi.
import pathlib

BN = pathlib.Path(r'd:\N2\_tai_lieu_chot\ban_nhap')
SUA = [('**さかさしている**', '**かさかさしている**'), ('**うつむい** →', '**うつむいて** →'),
       ('目を閉て,', '目を閉じて,'), ('**ことなり** →', '**ことなります** →')]
for p in [BN / 'w3_tu_tu_vung.md'] + sorted((BN / 'tab').glob('t3*.md')):
    t = p.read_text(encoding='utf-8')
    t2 = t
    for a, b in SUA:
        t2 = t2.replace(a, b)
    if t2 != t:
        p.write_text(t2, encoding='utf-8')
        print('da sua', p.name)
