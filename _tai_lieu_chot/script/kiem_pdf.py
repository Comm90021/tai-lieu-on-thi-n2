# Kiểm tab xuất PDF (base64 trong file kết quả export) có đủ mọi dòng nguồn.
# Dùng: py -X utf8 kiem_pdf.py <file_ket_qua_export_pdf> <nguon.md> [...]
import sys
import re
import base64
import unicodedata
import fitz


def lam_sach(line):
    s = unicodedata.normalize('NFC', line)
    s = re.sub(r'^\s*(?:[-*+•]|\d+[.)])\s+', '', s)
    s = re.sub(r'^\s*\[[ xX]\]\s*', '', s)
    s = re.sub(r'^\s*#+\s*', '', s)
    s = s.replace('\\', '')
    s = re.sub(r'[\s*_`|"“”‘’\'#>\-•]+', '', s)
    return s


raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
b = max(re.findall(r'[A-Za-z0-9+/]{400,}={0,2}', raw), key=len)
pdf = base64.b64decode(b + '=' * (-len(b) % 4))
doc = fitz.open(stream=pdf, filetype='pdf')
text = '\n'.join(page.get_text() for page in doc)
toan = ''.join(lam_sach(x) for x in text.splitlines())
print('So trang PDF:', len(doc), '- so ky tu chu:', len(toan))
tong = thieu = 0
for p in sys.argv[2:]:
    for i, ln in enumerate(open(p, encoding='utf-8').read().splitlines(), 1):
        k = lam_sach(ln)
        if len(k) < 6:
            continue
        tong += 1
        if k not in toan:
            thieu += 1
            vt = toan.find(k[:6])
            print(f'THIEU {p.split(chr(92))[-1]}:{i}')
            print('   NGUON:', k[:90])
            print('   PDF  :', toan[vt:vt + 90] if vt >= 0 else '(khong thay 6 ky tu dau)')
print(f'Tong {tong} dong nguon, thieu {thieu}')
