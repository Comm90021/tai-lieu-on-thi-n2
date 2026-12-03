# Liệt kê mọi dòng nguồn không có trong bản export, và với mỗi dòng lệch tìm dòng export gần giống nhất
# (để thấy lỗi là chữ sai hay thiếu hẳn). Dùng: py -I -X utf8 so_dong_lech.py <file_export> <nguon.md>
import sys
import re
import base64
import difflib
import unicodedata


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
dx = [lam_sach(x) for x in xuat.splitlines()]
dx = [x for x in dx if x]
toan = ''.join(dx)
nguon = open(sys.argv[2], encoding='utf-8').read().splitlines()
lech = [i for i, ln in enumerate(nguon) if len(lam_sach(ln)) >= 6 and lam_sach(ln) not in toan]
print('So dong lech:', len(lech))
# tách đuôi liền mạch
duoi = len(nguon)
for i in reversed(lech):
    if all((j in lech) or len(lam_sach(nguon[j])) < 6 for j in range(i, duoi)):
        duoi = i
    else:
        break
print('Duoi thieu lien mach bat dau tu dong', duoi + 1, ':', nguon[duoi][:80] if duoi < len(nguon) else '-')
print('So dong lech nam ngoai duoi:', sum(1 for i in lech if i < duoi))
for i in lech:
    if i >= duoi:
        continue
    k = lam_sach(nguon[i])
    gan = difflib.get_close_matches(k, dx, n=1, cutoff=0.5)
    print(f'--- dong {i + 1}')
    print('  NGUON :', k[:110])
    print('  XUAT  :', gan[0][:110] if gan else '(khong co dong giong)')
