"""Kiểm phụ lục: py -I -X utf8 kiem_phu_luc.py [pl1 ...]  (không đối số = mọi phu_luc\\*.json)"""
import json, re, sys
from pathlib import Path

GOC = Path(__file__).resolve().parent
HAN = re.compile(r"[㐀-䶿一-鿿豈-﫿々〆]")
NHAT = re.compile(r"[぀-ヿ一-鿿]")


def kiem(pid):
    f = GOC / "phu_luc" / f"{pid}.json"
    if not f.exists():
        return [f"{pid}: chưa có file"]
    raw = f.read_bytes()
    loi = ["có BOM"] if raw.startswith(b"\xef\xbb\xbf") else []
    try:
        d = json.loads(raw.decode("utf-8-sig"))
    except Exception as e:
        return [f"{pid}: JSON hỏng: {e}"]
    if d.get("id") != pid:
        loi.append("id không khớp tên file")
    for k in ("tieu_de", "gioi_thieu"):
        if not isinstance(d.get(k), str) or not d[k].strip():
            loi.append(f"thiếu {k}")
    nhom = d.get("nhom")
    tong = 0
    if not isinstance(nhom, list) or not 3 <= len(nhom) <= 12:
        loi.append("nhom cần 3–12 nhóm")
        nhom = nhom if isinstance(nhom, list) else []
    for i, n in enumerate(nhom, 1):
        if not isinstance(n.get("ten"), str) or not n["ten"].strip():
            loi.append(f"nhom[{i}].ten rỗng")
        muc = n.get("muc")
        if not isinstance(muc, list) or not 3 <= len(muc) <= 25:
            loi.append(f"nhom[{i}].muc cần 3–25 mục")
            continue
        for j, m in enumerate(muc, 1):
            t = f"nhom[{i}].muc[{j}]"
            tong += 1
            for k in ("ja", "kana", "vi", "dung_khi"):
                if not isinstance(m.get(k), str) or not m[k].strip():
                    loi.append(f"{t}.{k} rỗng/thiếu")
            if isinstance(m.get("ja"), str) and not NHAT.search(m["ja"]):
                loi.append(f"{t}.ja không có chữ Nhật")
            if isinstance(m.get("kana"), str) and HAN.search(m["kana"]):
                loi.append(f"{t}.kana còn chữ Hán: {''.join(HAN.findall(m['kana']))}")
    if not 40 <= tong <= 150:
        loi.append(f"tổng {tong} mục (cần 40–150)")
    return [f"{pid}: {e}" for e in loi]


def main():
    ids = sys.argv[1:] or sorted(p.stem for p in (GOC / "phu_luc").glob("*.json"))
    tong = 0
    for i in ids:
        ds = kiem(i)
        tong += len(ds)
        print("\n".join(ds) if ds else f"{i}: ĐẠT")
    print(f"--- {len(ids)} phụ lục, {tong} lỗi")
    sys.exit(1 if tong else 0)


if __name__ == "__main__":
    main()
