import argparse
import json
import random
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from time import perf_counter

# Python -I bỏ thư mục script khỏi sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

import dap_an
import ghep_de
import kiem_chung
import mo_ta
import phan_bo
import quy_tich
from nap import BASE, DOC, NHAN, OUT, Data, read_js, read_labels
from thong_ke_mau import SEED, Tests, bh


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)


def save(path, value):
    path.write_text(json_text(value) + "\n", encoding="utf-8")
    assert json.loads(path.read_text(encoding="utf-8")) == json.loads(json_text(value)), path


def write_exams(docs, audios, index):
    docdir, nghedir = OUT / "de_doc", OUT / "de_nghe"
    docdir.mkdir(exist_ok=True)
    nghedir.mkdir(exist_ok=True)
    def write_js(name, lhs, data):
        path = docdir / (name + ".js")
        path.write_text(f"window.N2DATA = window.N2DATA || {{}};\n{lhs} = {json_text(data)};\n", encoding="utf-8")
        assert read_js(path) == json.loads(json_text(data)), path
    for doc, audio in zip(docs, audios):
        write_js(doc["id"], f'window.N2DATA["{doc["id"]}"]', doc)
        save(nghedir / (audio["id"] + ".json"), audio)
    write_js("du_doan", "window.N2DATA.__dudoan", index)


def fixture_test():
    folder = BASE / "tmp" / "codex" / "fixture_nhan"
    folder.mkdir(exist_ok=True, parents=True)
    save(folder / "tu_vung.json", {"n2-2026-07-1": {"m": 1, "lemma": "濃 い", "tu_loai": "sai_enum"}})
    save(folder / "ngu_phap.json", {"n2-2026-07-31": {"m": 7, "diem_np": "～とは", "cap": "N2"}})
    save(folder / "nghe_m4.json", {"n2-2026-07-m4-1": {"bieu_hien": "～なしには～ない", "kinh_ngu": 1}})
    save(folder / "bai_doc.json", {"bai": {"n2-2026-07:p4": {"m": 10, "the_loai": "tieu_luan"}},
                                  "cau": {"n2-2026-07-52": {"dang_hoi": "y_kien_tac_gia"}}})
    pages, invalid, errors = read_labels(folder)
    assert not errors and pages[NHAN[0]]["n2-2026-07-1"]["tu_loai"] == "khac"
    assert not pages[NHAN[3]] and sum(invalid.values()) == 2
    data = Data(folder)
    expected = {name: 1 if name != NHAN[3] else 0 for name in NHAN[:4]}
    assert all(data.coverage[k]["co_nhan"] == v for k, v in expected.items())
    assert data.doc[-1][1][0].key == "濃い" and data.doc[-1][7][0].key == "とは"
    assert data.nghe[-1][4][0].key == "なしにはない" and data.doc[-1][7][1].key
    return dict(dat=True, so_loi_enum=sum(invalid.values()), nhan_thieu=NHAN[3])


def study(data, hist, ranker, chosen):
    result, tops = {}, {}
    for kind, limit in zip(quy_tich.KINDS, (150, 100, 50)):
        by_key = defaultdict(list)
        for rows in hist.rows[kind]:
            for row in rows:
                if row.key:
                    by_key[row.key].append(row)
        seen = ranker.context(kind, 32)[0]
        strat = chosen[kind]
        scores = ranker.scores(kind, 32, strat)
        result[kind] = []
        for key in ranker.ranked(kind, 32, strat)[:limit]:
            rows = by_key[key]
            label_rows = sorted(rows, key=lambda r: (bool(r.label), r.t), reverse=True)
            label = label_rows[0].label if label_rows else {}
            right = rows[-1].correct if rows else {}
            doc = label.get("doc") or right.get("r") or (right.get("t") if rows and rows[-1].m == 1 and kind == "V" else "")
            meaning = label.get("nghia")
            if not meaning and rows:
                # m5 hỏi từ gạch chân, phương án đúng là từ đồng nghĩa.
                meaning = right.get("m") or rows[-1].raw.get("gn")
            if not meaning:
                meaning = hist.wrong_meaning.get((kind, key))
            ts = seen.get(key, ())
            result[kind].append(dict(khoa=key, cach_doc=doc or "", nghia=meaning or "",
                                     loai=label.get({"V": "tu_loai", "G": "loai", "L4": "loai_bh"}[kind], "khac"),
                                     so_lan=len(ts),
                                     cac_ky=[dict(t=t, ky=data.exams[t]["ky"], mondai=sorted({r.m for r in rows if r.t == t}))
                                             for t in ts],
                                     gan_nhat=data.exams[ts[-1]]["ky"] if ts else None,
                                     diem=scores[key], co_cau_goc=bool(rows)))
        by_freq = sorted(by_key, key=lambda k: (-len(seen[k]), -seen[k][-1], k))
        tops[kind] = [dict(khoa=k, so_lan=len(seen[k]), cac_ky=[data.exams[t]["ky"] for t in seen[k]],
                           gan_nhat=data.exams[seen[k][-1]]["ky"]) for k in by_freq[:limit]]
    wrong = []
    for kind in ("V", "G"):
        all_keys = set().union(*hist.keys[kind])
        wrong.extend((count, kind, key) for key, count in sum(hist.wrong[kind], Counter()).items()
                     if key not in all_keys)
    result["nhieu_chua_ra"] = [dict(khoa=k, loai=kind, so_lan=n, nghia=hist.wrong_meaning.get((kind, k), ""))
                              for n, kind, k in sorted(wrong, key=lambda x: (-x[0], x[1], x[2]))[:50]]
    result["chua_co_nhan"] = {"V": data.coverage["tu_vung"]["chua_co_nhan"],
                             "G": data.coverage["ngu_phap"]["chua_co_nhan"],
                             "L4": data.coverage["nghe_m4"]["chua_co_nhan"]}
    return result, tops


def pct(x):
    return f"{x:.1%}" if x is not None else "chưa đo"


def concise(analysis):
    meta = analysis["meta"]
    text = [f"JLPT N2 · {meta['so_de']} kỳ · {meta['so_cau_doc']} câu đọc · {meta['so_item_nghe']} item nghe",
            f"{meta['so_hoan_vi']} lượt null mỗi phép thử · {meta['giay']:.1f} giây",
            "", "Độ phủ nhãn"]
    for key, row in meta["do_phu_nhan"].items():
        text.append(f"{key:<18} {row['co_nhan']:>5}/{row['tong']}")
    text.extend(["", "Cấu trúc và câu lặp"])
    for part in ("doc", "nghe"):
        row = analysis["format"][part]
        suspects = [f"{r['ky']}/m{r['mondai']}" for r in row["diem_doi"]
                    if r["nghi_ban_phuc_dung_thieu_cau"]]
        text.append(f"{part} · {len(row['thoi_ky'])} thời kỳ format · 2026-07 {row['so_cau'][-1]}")
        if suspects:
            text.append("  Nghi nguồn thiếu câu " + ", ".join(suspects))
    for name, row in analysis["lap_nguyen_van"]["dem"].items():
        text.append(f"{name:<18} {row['so_nhom']:>5} nhóm/cặp")
    text.extend(["", "Quỹ tích lặp và kiểm tra hoán vị"])
    for k, section in analysis["quy_tich"].items():
        q1 = section["Q1"]
        text.append(f"{k:<3} S_obs={q1['S_obs']:<5} Chao1={q1['Chao1']} · Good–Turing {pct(q1['C'])}")
    calibration = analysis["kiem_chung"]["kiem_tra_ngau_nhien"]
    text.append(f"Xáo 20 bộ · {calibration['so_co_quy_luat']}/{calibration['so_p']} được công nhận "
                f"({pct(calibration['ti_le'])})")
    text.extend(["", "Kiểm chứng ngược Hit@4n", "Khóa  Chiến lược        Thẩm định  Giữ lại (Wilson 95%)"])
    for k in quy_tich.KINDS:
        row = analysis["kiem_chung"][k]
        s = row["chien_luoc"]
        values = row["chien_luoc_chi_tiet"][s]
        vd, ho = [values[name]["hit_at"]["4"] for name in ("tham_dinh", "giu_lai")]
        ci = " – ".join(map(pct, ho["ci95"])) if ho["ci95"] else "chưa đo"
        text.append(f"{k:<5} {s:<16} {pct(vd['hit']):>9}  {pct(ho['hit']):>9} ({ci})")
    text.extend(["", "Mô phỏng ghép đề · kỳ giữ lại"])
    for mode, scopes in analysis["kiem_chung"]["mo_phong_de"]["tong_hop"].items():
        for scope, kinds in scopes.items():
            cells = []
            for k, result in kinds.items():
                ci = "–".join(map(pct, result["ci95"])) if result["ci95"] else "chưa đo"
                cells.append(f"{k} {pct(result['ti_le'])} ({ci})")
            text.append(f"{mode:<12} {scope:<5} " + "  ".join(cells))
    for row in analysis["kiem_chung"]["mo_phong_de"]["theo_ky"]:
        for m, description in row["ngoai_le_ghep"].items():
            text.append(f"{row['ky']} m{m} · {description}")
    text.extend(["", "Mã giả thuyết                       Kết luận                 q        Hiệu ứng"])
    def num(v):
        return f"{v:.4g}" if v is not None else "—"
    for r in analysis["gia_thuyet"]:
        text.append(f"{r['ma']:<35} {r['ket_luan']:<24} {num(r['q']):>7}  {num(r['co_hieu_ung']):>10}")
    return "\n".join(text) + "\n"


def export():
    for sub, target, glob in (("de_doc", DOC / "data", "*.js"),
                              ("de_nghe", BASE.parent / "_xu_ly_nghe" / "build" / "items", "*.json")):
        for file in sorted((OUT / sub).glob(glob)):
            shutil.copyfile(file, target / file.name)


def main():
    parser = argparse.ArgumentParser(description="Kiểm định và ghép đề dự đoán JLPT N2")
    parser.add_argument("--nhanh", action="store_true", help="200 lượt null mỗi phép thử")
    parser.add_argument("--xuat", action="store_true", help="Chép đề vào các thư mục xuất theo hợp đồng")
    args = parser.parse_args()
    started = perf_counter()
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    n = 200 if args.nhanh else 2000
    random.seed(SEED)
    OUT.mkdir(exist_ok=True)
    fixture = fixture_test()
    data = Data()
    print(f"Đọc {data.doc_count:,} câu | Nghe {data.nghe_count:,} item | {len(data.exams)} kỳ", flush=True)
    print("Độ phủ nhãn " + ", ".join(f"{k} {v['co_nhan']}/{v['tong']}" for k, v in data.coverage.items()), flush=True)
    hist = quy_tich.History(data)
    tests = Tests(n)
    fmt = mo_ta.format_report(data)
    assert tuple(fmt["doc"]["so_cau"][-1]) == ghep_de.READ
    assert tuple(fmt["nghe"]["so_cau"][-1]) == ghep_de.LISTEN
    trends = mo_ta.trends(data, tests)
    repetitions = mo_ta.duplicates(data)
    patterns = quy_tich.analyze(data, hist, tests)
    distributions = phan_bo.analyze(data, tests)
    answers = dap_an.analyze(data, tests)
    bh(tests.rows)
    print(f"Xong {len(tests.rows)} giả thuyết ({perf_counter()-started:.1f} giây)", flush=True)
    sparse = [k for k, v in data.coverage.items() if v["chua_co_nhan"]]
    calibration = quy_tich.calibration(hist, tests)
    print(f"Xáo 20 bộ · {calibration['so_co_quy_luat']}/{calibration['so_p']} được công nhận "
          f"({perf_counter()-started:.1f} giây)", flush=True)
    ranker = kiem_chung.Ranker(hist)
    backtest, chosen = kiem_chung.analyze(ranker)
    for kind in quy_tich.KINDS:
        name = {"V": "tu_vung", "G": "ngu_phap", "L4": "nghe_m4"}[kind]
        backtest[kind]["chua_co_nhan"] = name in sparse
    print(f"Xong xếp hạng và backtest ({perf_counter()-started:.1f} giây)", flush=True)
    leakage = kiem_chung.leakage_test(ranker)
    simulation = ghep_de.simulate(data, hist, ranker, chosen, random.Random(SEED))
    print(f"Xong mô phỏng ghép đề ({perf_counter()-started:.1f} giây)", flush=True)
    plan = ghep_de.Plan(data, ranker, 32, chosen)
    reading, listening = ghep_de.ghep_de(plan)
    docs, audios, index, summaries = ghep_de.make_outputs(data, reading, listening, chosen, simulation, backtest)
    assembly = ghep_de.validate(docs, audios, summaries)
    write_exams(docs, audios, index)
    study_list, tops = study(data, hist, ranker, chosen)
    distributions["top_khoa"] = tops
    save(OUT / "de_tom_tat.json", summaries)
    save(OUT / "danh_sach_on.json", study_list)
    meta = dict(thoi_gian=timestamp, giay=round(perf_counter()-started, 3), seed=SEED,
                so_de=len(data.exams), so_cau_doc=data.doc_count, so_item_nghe=data.nghe_count,
                so_hoan_vi=n, chua_co_nhan=bool(sparse), do_phu_nhan=data.coverage,
                loi_enum=data.invalid, so_loi_enum=sum(data.invalid.values()), loi_doc_nhan=data.label_errors,
                so_gia_thuyet_co_p=sum(r["p"] is not None for r in tests.rows),
                so_gia_thuyet_co_quy_luat=sum(r["ket_luan"] == "co_quy_luat" for r in tests.rows),
                tu_kiem=dict(fixture_nhan=fixture, khong_ro_ri=leakage, de_ghep=assembly))
    notes = [dict(trang_thai="chưa kiểm chứng", muc="Chưa thu thập thêm giả thuyết ngoài danh sách đăng ký.")]
    analysis = dict(meta=meta, de=data.exams, format=fmt, xu_huong=trends, lap_nguyen_van=repetitions,
                    quy_tich=patterns, phan_bo=distributions, dap_an=answers, gia_thuyet=tests.rows,
                    kiem_chung=dict(**backtest, mo_phong_de=simulation, kiem_tra_ngau_nhien=calibration),
                    du_doan=dict(doc=index["exams"], nghe=[
                        dict(id=x["id"], label=x["label"], ky=x["ky"], ghi_chu=x["ghi_chu"],
                             counts={g["n"]: len(g["items"]) for g in x["mondai"]}) for x in audios],
                        han_ngach={f"{s}.{m}": q for (s, m), q in plan.quotas.items()},
                        chua_co_nhan=bool(sparse), so_cau_khong_khoa=assembly["khong_co_khoa"]),
                    kham_pha=notes)
    save(OUT / "phan_tich.json", analysis)
    (OUT / "tom_tat.txt").write_text(concise(analysis), encoding="utf-8")
    if args.xuat:
        export()
    print(f"Tự kiểm fixture, không rò rỉ {leakage['so_luot']} chiến lược, "
          f"4 đề đọc và 4 đề nghe, parse lại đạt. {perf_counter()-started:.1f} giây.", flush=True)


if __name__ == "__main__":
    main()

