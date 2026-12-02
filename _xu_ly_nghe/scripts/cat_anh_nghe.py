"""Cắt ảnh câu nghe có hình (02/12/2026): bỏ nhãn "N番" đầu ảnh, mẩu nhãn câu sau ở đáy, lề trắng.
Ghi ra audio/<kỳ>/img/c-<tên>.png, giữ nguyên ảnh gốc. Danh sách câu cần hình: PICTURE trong build_web.py."""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
SITE = r"d:\N2\JLPT N2 - 32 đề web"

def runs(flags):
    out, s = [], None
    for i, f in enumerate(flags + [False]):
        if f and s is None: s = i
        if not f and s is not None: out.append([s, i]); s = None
    return out

def crop(src, dst):
    im = Image.open(src).convert("RGB")
    g = im.convert("L"); W, H = g.size; px = g.load()
    rows = [sum(1 for x in range(0, W, 2) if px[x, y] < 170) > 1 for y in range(H)]
    rr = runs(rows)
    # gộp các dải cách nhau < 25px
    m = []
    for r in rr:
        if m and r[0] - m[-1][1] < 25: m[-1][1] = r[1]
        else: m.append(r)
    if len(m) > 1 and m[0][1] - m[0][0] < 45 and m[0][0] < 60: m = m[1:]          # nhãn "N番"
    if len(m) > 1 and m[-1][1] >= H - 3 and m[-1][1] - m[-1][0] < 40: m = m[:-1]   # mẩu nhãn câu sau
    top, bot = max(0, m[0][0] - 8), min(H, m[-1][1] + 8)
    cols = [any(px[x, y] < 170 for y in range(top, bot, 2)) for x in range(W)]
    xs = [i for i, c in enumerate(cols) if c]
    left, right = max(0, xs[0] - 8), min(W, xs[-1] + 9)
    im.crop((left, top, right, bot)).save(dst, optimize=True)
    return (left, top, right, bot)

if __name__ == "__main__":
    from build_web import PICTURE
    for (did, n, no) in sorted(PICTURE):
        ky = did[3:]
        name = "m%d-%s.png" % (n, no)
        src = os.path.join(SITE, "audio", ky, "img", name)
        dst = os.path.join(SITE, "audio", ky, "img", "c-" + name)
        print(did, name, crop(src, dst))
