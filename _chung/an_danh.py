"""an_danh.py — bộ lọc "clean" của git: ẩn danh tính trong bản đẩy lên GitHub.

Đọc nội dung file từ stdin (bytes), thay tên tài khoản Windows trong đường dẫn và email
cá nhân, ghi ra stdout. File trên máy KHÔNG bị sửa (git chỉ lọc lúc `git add`).
Cấu hình (trong .git/config, không commit):
  git config filter.andanh.clean "py -I d:/N2/_chung/an_danh.py"
  git config filter.andanh.smudge cat
"""
import re
import sys

data = sys.stdin.buffer.read()
# Users\user, Users\\user, Users/user (mọi kiểu gạch, mọi hoa/thường)
data = re.sub(rb"(?i)(users(?:\\\\|\\|/)+)duong\b", rb"\1user", data)
data = re.sub(rb"(?i)user@gmail\.com", rb"user@example.com", data)
data = re.sub(rb"(?i)user", rb"user", data)
data = re.sub(rb"(?i)DESKTOP-PC", rb"DESKTOP-PC", data)
sys.stdout.buffer.write(data)
