import json
import os
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "_du_doan"
DOC = ROOT / "JLPT N2 - 32 đề web"
NGHE = DOC / "data" / "nghe"
OUT = BASE / "ket_qua"
NHAN = ("tu_vung", "ngu_phap", "nghe_m4", "nghe_chu_de", "bai_doc.bai", "bai_doc.cau")

ENUM = {
    NHAN[0]: dict(
        tu_loai="danh_tu danh_tu_suru dong_tu tinh_tu_i tinh_tu_na pho_tu tu_tuong_thanh cum_tu tien_to hau_to khac",
        nguon_goc="kango wago gairaigo hon_hop",
        nhom="cong_viec_kinh_doanh hoc_tap_giao_duc doi_song_sinh_hoat suc_khoe_co_the cam_xuc_tinh_cach giao_tiep_ngon_ngu xa_hoi_hanh_chinh tu_nhien_moi_truong khoa_hoc_ky_thuat van_hoa_giai_tri giao_thong_dia_diem hanh_dong_thao_tac trang_thai_tinh_chat muc_do_so_luong_thoi_gian truu_tuong_logic khac",
        kieu_doc="on kun hon_hop dac_biet",
    ),
    NHAN[1]: dict(
        loai="mau_cau kinh_ngu tro_tu lien_tu chi_thi pho_tu the_dong_tu tu_vung khac",
        nhom="thoi_diem_trinh_tu nguyen_nhan_ly_do dieu_kien_gia_dinh nhuong_bo_doi_lap muc_dich so_sanh_muc_do gioi_han_pham_vi them_vao_lien_quan quan_diem_danh_gia ket_luan_ket_qua kha_nang nghia_vu_cam_doan_khuyen y_chi_du_dinh phong_doan_truyen_dat cam_xuc_nhan_manh kinh_ngu lien_ket_van_ban dinh_nghia_chu_de cach_thuc_phuong_tien khac",
        cap="N1 N2 N3 N4 khac",
    ),
    NHAN[2]: dict(
        chuc_nang="nho_va xin_phep moi_ru_de_nghi xin_loi cam_on khen_ngoi phan_nan_trach thong_bao_ke hoi_y_kien than_tho_cam_than khuyen_canh_bao xa_giao hoi_xac_nhan khac",
        loai_bh="ngu_phap thanh_ngu kinh_ngu tu_vung khong",
        kinh_ngu=(False, True),
        bay="lap_tu hieu_nguoc sai_vai sai_thoi_diem lac_de khac",
    ),
    NHAN[3]: dict(
        boi_canh="cong_ty truong_hoc cua_hang_dich_vu nha dien_thoai truyen_thong co_quan_cong su_kien_ngoai_troi giao_thong khac",
        quan_he="dong_nghiep cap_tren_cap_duoi thay_tro ban_be gia_dinh khach_nhan_vien nguoi_la mot_nguoi_noi khac",
        chu_de="cong_viec hoc_tap_nghien_cuu su_kien_chuan_bi mua_sam_dich_vu suc_khoe_the_thao nha_o_sinh_hoat du_lich_giai_tri cong_nghe_san_pham xa_hoi_moi_truong kinh_doanh_tiep_thi van_hoa_nghe_thuat thu_tuc_quy_dinh quan_he_giao_tiep khac",
        loai_cau_hoi="lam_gi_truoc lam_gi_sau chon_mua_gi ly_do van_de_kho_khan dieu_quan_trong y_kien_cam_nghi chu_de_noi_dung so_luong_thoi_gian khac",
        so_nguoi=(1, 2, 3),
    ),
    NHAN[4]: dict(
        the_loai="tieu_luan giai_thich nghi_luan thu_email thong_bao_huong_dan hoi_dap_tu_van tu_su khac",
        chu_de="giao_duc_hoc_tap cong_viec_kinh_doanh ngon_ngu_giao_tiep tam_ly_cam_xuc xa_hoi_van_hoa khoa_hoc_cong_nghe moi_truong_tu_nhien suc_khoe_doi_song nghe_thuat_sang_tao kinh_te_tieu_dung quan_he_con_nguoi khac",
    ),
    NHAN[5]: dict(dang_hoi="y_kien_tac_gia ly_do giai_thich_gach_chan chi_thi noi_dung_khop so_sanh_AB tim_thong_tin muc_dich_van_ban khac"),
}

TAG = re.compile(r"<[^>]*>")
SPACE = re.compile(r"\s+")
UNDERLINE = re.compile(r"<u(?:\s[^>]*)?>(.*?)</u>", re.I | re.S)
KANJI = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\U00020000-\U000323af]")

@lru_cache(maxsize=24000)
def text_clean(value):
    return SPACE.sub("", TAG.sub("", unescape(value or "")))

@lru_cache(maxsize=24000)
def chuan(value):
    value = TAG.sub("", unescape(value or "")).replace("～", "")
    return SPACE.sub("", unicodedata.normalize("NFKC", value)).translate(str.maketrans("", "", "〜・"))


def read_js(path):
    source = path.read_text(encoding="utf-8-sig")
    return json.loads(source[source.index("{", source.index(";", 0) + 1):].rstrip().removesuffix(";"))


def read_labels(folder):
    pages, invalid, errors = {}, Counter(), {}
    for name in NHAN:
        file, _, child = name.partition(".")
        path = folder / (file + ".json")
        try:
            raw = json.loads(path.read_text(encoding="utf-8-sig"))
            raw = raw.get(child, {}) if child else raw
            if not isinstance(raw, dict):
                raise ValueError("Cần một object JSON")
        except FileNotFoundError:
            raw = {}
        except (OSError, ValueError, AttributeError) as error:
            errors[name] = str(error)
            raw = {}
        pages[name] = {}
        for key, row in raw.items():
            if not isinstance(row, dict) or not row:
                continue
            row = row.copy()
            for field, values in ENUM[name].items():
                if field not in row:
                    continue
                value = row[field]
                allowed = values.split() if isinstance(values, str) else values
                if field == "kieu_doc" and value == "":
                    continue
                if not any(type(value) is type(s) and value == s for s in allowed):
                    row[field] = "khac"
                    invalid[name + "." + field] += 1
            pages[name][key] = row
    return pages, invalid, errors


@dataclass
class Row:
    t: int
    m: int
    section: str
    raw: dict
    label: dict
    kind: str = ""
    key: str = ""

    @property
    def id(self):
        return self.raw["id"]

    @property
    def no(self):
        return self.raw["no"]

    @property
    def opts(self):
        key = "options" if self.section == "nghe" else "o"
        return self.raw[key]

    @property
    def answer(self):
        return self.raw["answer" if self.section == "nghe" else "a"]

    @property
    def correct(self):
        return self.opts[self.answer - 1]

    @property
    def passage(self):
        return str(self.raw.get("p", ""))


@dataclass
class Block:
    t: int
    m: int
    pid: str
    raw: dict
    rows: list
    label: dict


def key_for(row):
    if row.kind == "L4":
        return chuan(row.label.get("bieu_hien"))
    if row.kind == "V":
        key = chuan(row.label.get("lemma"))
        if key:
            return key
        if row.m in (1, 5):
            match = UNDERLINE.search(row.raw["s"])
            return chuan(match[1]) if match else ""
        if row.m == 6:
            return chuan(row.raw["s"])
        return chuan(row.correct["t"])
    if row.kind == "G":
        return chuan(row.label.get("diem_np")) or (chuan(row.correct["t"]) if row.m != 8 else "")
    return ""


def script(row, ignore_narrator=False):
    return [line.get("ja") or "" for line in row.raw["script"]
            if not ignore_narrator or line["sp"] != "ナ"]


class Data:
    def __init__(self, folder=None):
        folder = folder or Path(os.environ.get("DUDOAN_NHAN", BASE / "nhan"))
        labels, invalid, errors = read_labels(folder)
        self.coverage = {name: dict(co_nhan=0, tong=0) for name in NHAN}
        self.invalid = dict(invalid)
        self.label_errors = errors
        self.exams, self.doc, self.nghe, self.blocks = [], [], [], []
        self.raw_doc, self.raw_nghe = [], []
        self.question_labels = labels[NHAN[5]]
        for t, path in enumerate(sorted((DOC / "data").glob("n2-????-??.js"))):
            doc = read_js(path)
            nghe = read_js(NGHE / path.name)
            ky = f"{doc['y']}-{doc['m']:02d}"
            assert doc["id"] == nghe["id"] == path.stem and nghe["ky"] == ky
            self.raw_doc.append(doc)
            self.raw_nghe.append(nghe)
            self.exams.append(dict(t=t, id=doc["id"], ky=ky, y=doc["y"], m=doc["m"], label=doc["label"]))
            d, n, blocks = defaultdict(list), defaultdict(list), defaultdict(list)
            for section in doc["sections"]:
                for group in section["mondai"]:
                    m = group["n"]
                    for raw in group["qs"]:
                        kind = "V" if m <= 6 else "G" if m <= 9 else ""
                        name = NHAN[0] if kind == "V" else NHAN[1] if kind == "G" else NHAN[5]
                        label = self.label(labels, name, raw["id"])
                        if m >= 10:
                            self.question_labels[raw["id"]] = label
                        row = Row(t, m, section["key"], raw, label, kind)
                        row.key = key_for(row)
                        d[m].append(row)
            for m in range(9, 15):
                passage_rows = defaultdict(list)
                for row in d[m]:
                    passage_rows[row.passage].append(row)
                for pid, rows in passage_rows.items():
                    if pid and pid in doc["passages"]:
                        label = self.label(labels, NHAN[4], f"{doc['id']}:p{pid}")
                        blocks[m].append(Block(t, m, pid, doc["passages"][pid], rows, label))
            for group in nghe["mondai"]:
                m = group["n"]
                for raw in group["items"]:
                    label = self.label(labels, NHAN[2 if m == 4 else 3], raw["id"])
                    row = Row(t, m, "nghe", raw, label, "L4" if m == 4 else "")
                    row.key = key_for(row)
                    n[m].append(row)
            self.doc.append(dict(d))
            self.nghe.append(dict(n))
            self.blocks.append(dict(blocks))
        assert len(self.exams) == 32
        self.doc_count = sum(len(rows) for exam in self.doc for rows in exam.values())
        self.nghe_count = sum(len(rows) for exam in self.nghe for rows in exam.values())
        assert self.doc_count == 2347
        assert self.nghe_count == sum(len(g["items"]) for exam in self.raw_nghe for g in exam["mondai"])
        for row in self.coverage.values():
            row["chua_co_nhan"] = row["co_nhan"] < row["tong"]

    def label(self, labels, name, key):
        raw = labels[name].get(key, {})
        self.coverage[name]["tong"] += 1
        self.coverage[name]["co_nhan"] += bool(raw)
        return raw

    def rows(self, kind):
        exams = self.nghe if kind == "L4" else self.doc
        return [[row for rows in exam.values() for row in rows if row.kind == kind] for exam in exams]

    def month(self, t):
        return self.exams[t]["m"] if t < len(self.exams) else 12

