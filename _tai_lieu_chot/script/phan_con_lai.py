# Tìm phần Tủ 3 chưa vào tài liệu: so bản export (base64) với t3_full.md, in đuôi bản export
# và ghi phần còn thiếu (từ mục đầu tiên bị thiếu đến hết) ra tab\t3_con_lai.md.
# Dùng: py -I -X utf8 phan_con_lai.py <file_export>
import sys
import re
import base64
import unicodedata
import pathlib


def lam_sach(line):
    s = unicodedata.normalize('NFC', line)
    s = re.sub(r'^\s*(?:[-*+]|\d+[.)])\s+', '', s)
    s = re.sub(r'^\s*\[[ xX]\]\s*', '', s)
    s = re.sub(r'^\s*#+\s*', '', s)
    s = s.replace('\\', '')
    s = re.sub(r'[\s*_`|"“”‘’\'#>\-]+', '', s)
    return s


raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
b = max(re.findall(r'[A-Za-z0-9+/]{400,}={0,2}', raw), key=len)
xuat = base64.b64decode(b + '=' * (-len(b) % 4)).decode('utf-8', 'replace')
dong_x = [x for x in xuat.splitlines() if x.strip()]
print('--- 8 dong cuoi ban export ---')
for x in dong_x[-8:]:
    print(x[:150])
toan = ''.join(lam_sach(x) for x in xuat.splitlines())

TAB = pathlib.Path(r'd:\N2\_tai_lieu_chot\ban_nhap\tab')
nguon = TAB.joinpath('t3_full.md').read_text(encoding='utf-8').splitlines()
dau_thieu = None
for i, ln in enumerate(nguon):
    k = lam_sach(ln)
    if len(k) >= 6 and k not in toan:
        dau_thieu = i
        break
print('--- dong nguon dau tien bi thieu:', dau_thieu + 1, nguon[dau_thieu][:120])
# lùi về đầu mục chứa dòng đó
j = dau_thieu
while j > 0 and not nguon[j].startswith('- **') and not nguon[j].startswith('## '):
    j -= 1
print('--- dau muc chua dong do:', j + 1, nguon[j][:120])
print('    dong chinh cua muc nay co trong ban export?', lam_sach(nguon[j]) in toan)
# kiểm mọi dòng sau đó đều thiếu (không có mục nào phía sau đã vào)
sau_co = [i + 1 for i in range(dau_thieu, len(nguon)) if len(lam_sach(nguon[i])) >= 6 and lam_sach(nguon[i]) in toan]
print('--- so dong phia sau ma DA co trong ban export:', len(sau_co), sau_co[:10])
con = '\n'.join(nguon[j:]).strip('\n') + '\n'
TAB.joinpath('t3_con_lai.md').write_text(con, encoding='utf-8')
print('--- t3_con_lai.md:', len(con.encode('utf-8')), 'bytes,', sum(1 for x in nguon[j:] if x.startswith('- **')), 'muc')
