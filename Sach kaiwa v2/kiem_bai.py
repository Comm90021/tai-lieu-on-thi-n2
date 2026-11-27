"""Kiểm bài kaiwa v2 theo HOP_DONG.md.
Dùng: py -I -X utf8 kiem_bai.py [id ...]   (không đối số = kiểm mọi bài có trong bai\\)
Thoát mã 1 nếu có lỗi.
"""
import json, re, sys
from pathlib import Path

GOC = Path(__file__).resolve().parent
ML = json.loads((GOC / "muc_luc.json").read_text(encoding="utf-8"))
BAI_ML = {b["id"]: b for b in ML["bai"]}
HAN = re.compile(r"[㐀-䶿一-鿿豈-﫿々〆]")
NHAT = re.compile(r"[぀-ヿ一-鿿]")
LATIN = re.compile(r"[A-Za-z]")


def kiem(id_):
    loi = []
    f = GOC / "bai" / f"{id_}.json"
    if not f.exists():
        return [f"{id_}: chưa có file"]
    raw = f.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        loi.append("có BOM")
    try:
        d = json.loads(raw.decode("utf-8-sig"))
    except Exception as e:
        return [f"{id_}: JSON hỏng: {e}"]

    def can(k, kieu):
        if k not in d:
            loi.append(f"thiếu trường {k}")
            return False
        if not isinstance(d[k], kieu):
            loi.append(f"{k} sai kiểu")
            return False
        return True

    def chuoi(obj, k, ten, nhat=False):
        v = obj.get(k) if isinstance(obj, dict) else None
        if not isinstance(v, str) or not v.strip():
            loi.append(f"{ten}.{k} rỗng/thiếu")
            return ""
        if nhat and not NHAT.search(v):
            loi.append(f"{ten}.{k} không có chữ Nhật: {v[:30]}")
        return v

    if d.get("id") != id_:
        loi.append(f"id={d.get('id')} không khớp tên file")
    ml = BAI_ML.get(id_)
    if not ml:
        loi.append("id không có trong muc_luc.json")
    else:
        if d.get("phan") != ml["phan"]:
            loi.append(f"phan={d.get('phan')} phải là {ml['phan']}")
        if d.get("tieu_de") != ml["tieu_de"]:
            loi.append("tieu_de không trùng muc_luc.json")
    for k in ("tieu_de_ja", "muc_tieu", "canh"):
        if can(k, str) and not d[k].strip():
            loi.append(f"{k} rỗng")

    ten_nv = set()
    if can("nhan_vat", list):
        if not 2 <= len(d["nhan_vat"]) <= 4:
            loi.append(f"nhan_vat có {len(d['nhan_vat'])} người (cần 2–4)")
        for i, nv in enumerate(d["nhan_vat"], 1):
            chuoi(nv, "ten", f"nhan_vat[{i}]")
            chuoi(nv, "ten_vi", f"nhan_vat[{i}]")
            chuoi(nv, "vai", f"nhan_vat[{i}]")
            if nv.get("gioi") not in ("nam", "nu"):
                loi.append(f"nhan_vat[{i}].gioi phải là nam/nu")
            ten_nv.add(nv.get("ten"))

    n_ht = 0
    if can("hoi_thoai", list):
        n_ht = len(d["hoi_thoai"])
        if not 10 <= n_ht <= 18:
            loi.append(f"hoi_thoai có {n_ht} lượt (cần 10–18)")
        for i, l in enumerate(d["hoi_thoai"], 1):
            t = f"hoi_thoai[{i}]"
            if l.get("nguoi") not in ten_nv:
                loi.append(f"{t}.nguoi '{l.get('nguoi')}' không có trong nhan_vat")
            chuoi(l, "ja", t, nhat=True)
            k = chuoi(l, "kana", t, nhat=True)
            if HAN.search(k):
                loi.append(f"{t}.kana còn chữ Hán: {''.join(HAN.findall(k))}")
            chuoi(l, "vi", t)

    if can("ba_tang", list):
        if len(d["ba_tang"]) != 3:
            loi.append(f"ba_tang có {len(d['ba_tang'])} mục (cần 3)")
        for j, b in enumerate(d["ba_tang"], 1):
            t = f"ba_tang[{j}]"
            for k in ("sgk", "tu_nhien", "kheo"):
                chuoi(b, k, t, nhat=True)
            for k in ("y", "vi_sgk", "vi_tu_nhien", "vi_kheo", "giai_thich"):
                chuoi(b, k, t)
            if len({b.get("sgk"), b.get("tu_nhien"), b.get("kheo")}) < 3:
                loi.append(f"{t}: ba tầng trùng nhau")

    if can("mau_cau", list):
        if len(d["mau_cau"]) != 5:
            loi.append(f"mau_cau có {len(d['mau_cau'])} mục (cần 5)")
        for j, m in enumerate(d["mau_cau"], 1):
            t = f"mau_cau[{j}]"
            chuoi(m, "mau", t, nhat=True)
            chuoi(m, "vi_du", t, nhat=True)
            for k in ("nghia", "dung_khi", "vi_du_vi"):
                chuoi(m, k, t)

    if can("tu_vung", list):
        if not 8 <= len(d["tu_vung"]) <= 14:
            loi.append(f"tu_vung có {len(d['tu_vung'])} mục (cần 8–14)")
        for j, w in enumerate(d["tu_vung"], 1):
            t = f"tu_vung[{j}]"
            chuoi(w, "tu", t, nhat=True)
            doc = chuoi(w, "doc", t, nhat=True)
            if HAN.search(doc):
                loi.append(f"{t}.doc còn chữ Hán")
            chuoi(w, "nghia", t)

    if can("chuyen_thu_vi", dict):
        chuoi(d["chuyen_thu_vi"], "tieu_de", "chuyen_thu_vi")
        nd = chuoi(d["chuyen_thu_vi"], "noi_dung", "chuyen_thu_vi")
        if nd and len(nd.split()) < 60:
            loi.append(f"chuyen_thu_vi ngắn ({len(nd.split())} chữ, cần 80–180)")

    if can("shadowing", dict):
        lt = d["shadowing"].get("luot")
        if not isinstance(lt, list) or not 3 <= len(lt) <= 5:
            loi.append("shadowing.luot cần 3–5 số")
        else:
            for x in lt:
                if not isinstance(x, int) or not 1 <= x <= n_ht:
                    loi.append(f"shadowing.luot {x} ngoài khoảng 1..{n_ht}")
        chuoi(d["shadowing"], "meo", "shadowing")

    if can("tu_dap", list):
        if not 3 <= len(d["tu_dap"]) <= 4:
            loi.append(f"tu_dap có {len(d['tu_dap'])} mục (cần 3–4)")
        for j, x in enumerate(d["tu_dap"], 1):
            t = f"tu_dap[{j}]"
            chuoi(x, "tinh_huong", t)
            chuoi(x, "goi_y", t, nhat=True)
            chuoi(x, "goi_y_vi", t)
            if not isinstance(x.get("loi_doi_phuong", ""), str):
                loi.append(f"{t}.loi_doi_phuong phải là chuỗi")

    return [f"{id_}: {e}" for e in loi]


def main():
    ids = sys.argv[1:] or sorted(p.stem for p in (GOC / "bai").glob("*.json"))
    tong = 0
    for i in ids:
        i = i.zfill(2)
        ds = kiem(i)
        if ds:
            tong += len(ds)
            print("\n".join(ds))
        else:
            print(f"{i}: ĐẠT")
    print(f"--- {len(ids)} bài, {tong} lỗi")
    sys.exit(1 if tong else 0)


if __name__ == "__main__":
    main()
