# Kiểm nội dung xuất từ Claude Docs (export markdown/html, base64) có đủ mọi dòng của các file nguồn.
# Dùng: py -I -X utf8 kiem_xuat.py <file_ket_qua_export> <nguon1.md> [<nguon2.md> ...]
# File kết quả export có thể là JSON/text chứa chuỗi base64; script tự tìm chuỗi base64 dài nhất để giải mã.
import sys
import re
import base64
import html
import unicodedata


def lam_sach(line):
    s = unicodedata.normalize('NFC', line)
    s = re.sub(r'^\s*(?:[-*+]|\d+[.)])\s+', '', s)
    s = re.sub(r'^\s*\[[ xX]\]\s*', '', s)
    s = re.sub(r'^\s*#+\s*', '', s)
    s = s.replace('\\', '')
    s = re.sub(r'[\s*_`|"“”‘’\'#>\-]+', '', s)
    return s


def doc_xuat(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    runs = re.findall(r'[A-Za-z0-9+/]{400,}={0,2}', raw)
    if runs:
        b = max(runs, key=len)
        text = base64.b64decode(b + '=' * (-len(b) % 4)).decode('utf-8', 'replace')
    else:
        text = raw
    if re.search(r'<(p|li|h[1-6]|html|body)\b', text):
        text = re.sub(r'(?i)<br\s*/?>|</(p|li|h[1-6]|tr|td|th|div)>', '\n', text)
        text = re.sub(r'<[^>]+>', '', text)
        text = html.unescape(text)
    return text


xuat = doc_xuat(sys.argv[1])
print('Do dai ban xuat (ky tu):', len(xuat))
nghi = [x for x in xuat.splitlines() if re.match(r'^\s*\d{1,4}(\t|→)', x)]
print('Dong nghi dinh so dong cua cong cu Read:', len(nghi))
for x in nghi[:10]:
    print('  NGHI:', x[:100])
toan = ''.join(lam_sach(x) for x in xuat.splitlines())
tong = thieu = 0
for p in sys.argv[2:]:
    for i, ln in enumerate(open(p, encoding='utf-8').read().splitlines(), 1):
        k = lam_sach(ln)
        if len(k) < 6:
            continue
        tong += 1
        if k not in toan:
            thieu += 1
            if thieu <= 40:
                print(f'THIEU {p}:{i}: {ln[:140]}')
print(f'Tong {tong} dong nguon, thieu {thieu}')
