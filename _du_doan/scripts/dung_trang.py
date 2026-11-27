# -*- coding: utf-8 -*-
"""Dựng trang báo cáo dự đoán N2: sinh data.js từ các file kết quả, chép base.css.
Chạy: py -I -X utf8 d:\\N2\\_du_doan\\scripts\\dung_trang.py
"""
import json, os, re, glob, shutil, unicodedata

ROOT = r'd:\N2'
KQ = os.path.join(ROOT, '_du_doan', 'ket_qua')
NHAN = os.path.join(ROOT, '_du_doan', 'nhan')
OUT = os.path.join(ROOT, 'Du doan N2')
WEB_DATA = os.path.join(ROOT, 'JLPT N2 - 32 đề web', 'data')


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def parse_maybe(v):
    """Một số trường trong phan_tich.json là chuỗi JSON lồng nhau."""
    if isinstance(v, str):
        try:
            return json.loads(v)
        except ValueError:
            return v
    return v


def pick(d, keys):
    return {k: d.get(k) for k in keys if k in d}


def nkey(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[\s〜～・]', '', s)
    return s


def build():
    P = load(os.path.join(KQ, 'phan_tich.json'))
    NX = load(os.path.join(ROOT, '_du_doan', 'nhan_xet.json'))
    DSO = load(os.path.join(KQ, 'danh_sach_on.json'))
    DTT = load(os.path.join(KQ, 'de_tom_tat.json'))
    NP = load(os.path.join(NHAN, 'ngu_phap.json'))

    D = {}
    de = P['de']
    D['de'] = [{'t': d['t'], 'ky': d['ky'], 'label': d['label'], 'id': d['id']} for d in de]
    labels = [d['label'] for d in de]
    D['nx'] = {k: NX.get(k) for k in ['cap_nhat', 'tieu_de', 'phu_de', 'tom_tat', 'muc', 'theo_doi_l4_2025_07', 'nghien_cuu']}

    # Định dạng đề
    D['format'] = {
        'doc_so_cau': P['format']['doc']['so_cau'],
        'nghe_so_cau': P['format']['nghe']['so_cau'],
        'diem_doi': [dict(x, nguon='doc') for x in P['format']['doc'].get('diem_doi', [])]
                    + [dict(x, nguon='nghe') for x in P['format']['nghe'].get('diem_doi', [])],
    }

    # Lặp nguyên văn
    lap = {}
    for k, v in P['lap_nguyen_van'].items():
        if k == 'dem':
            lap['dem'] = parse_maybe(v)
            continue
        groups = parse_maybe(v)
        out = []
        for g in groups or []:
            if not isinstance(g, dict):
                continue
            g2 = {kk: vv for kk, vv in g.items() if kk != 'muc'}
            g2['muc'] = [pick(m, ['t', 'ky', 'mondai', 'no', 'id', 'text']) for m in g.get('muc', [])]
            out.append(g2)
        lap[k] = out
    D['lap'] = lap

    # Quỹ tích V/G/L4
    gt_map = {g['ma']: g for g in P['gia_thuyet']}
    qt = {}
    for K in ['V', 'G', 'L4']:
        q = P['quy_tich'][K]
        q1 = q['Q1']
        q3 = q['Q3']
        tre = []
        for L in range(1, 21):
            g = gt_map.get('Q3.L%02d.%s' % (L, K), {})
            tre.append({
                'L': L,
                'tb': q3['theo_do_tre'][L - 1],
                'tb_null': g.get('tb_null'),
                'q': g.get('q'),
                'ket_luan': g.get('ket_luan', ''),
            })
        qt[K] = {
            'S': q['S'],
            'Q1': {'f_j': q1['f_j'], 'S_obs': q1['S_obs'], 'N': q1['N'], 'Chao1': q1.get('Chao1'),
                   'C': q1.get('C'), 'theo_ky': q1.get('theo_ky', [])},
            'tre': tre,
            'cap_giong_nhat': q3.get('cap_giong_nhat', [])[:10],
        }
    D['qt'] = qt

    # Bảng vị trí 問題7 × loại (từ web data)
    loai_count = {}
    cells = {}
    for fp in glob.glob(os.path.join(WEB_DATA, 'n2-*.js')):
        if not re.search(r'n2-\d{4}-\d{2}\.js$', fp):
            continue
        txt = open(fp, encoding='utf-8').read()
        m = re.search(r'window\.N2DATA\["[^"]+"\]\s*=\s*', txt)
        if not m:
            continue
        exam = json.loads(txt[m.end():].strip().rstrip(';'))
        for sec in exam['sections']:
            for md in sec['mondai']:
                if md['n'] != 7:
                    continue
                for pos, qq in enumerate(md['qs'], start=1):
                    info = NP.get(qq['id'])
                    loai = info['loai'] if info else 'khac'
                    cells[(pos, loai)] = cells.get((pos, loai), 0) + 1
                    loai_count[loai] = loai_count.get(loai, 0) + 1
    loai_list = [l for l, _ in sorted(loai_count.items(), key=lambda x: -x[1])]
    D['vitri7'] = {'loai': loai_list,
                   'bang': [[cells.get((p, l), 0) for l in loai_list] for p in range(1, 13)]}

    # Phân bố nhóm từ / ngữ
    pb = {}
    for key, v in P['phan_bo']['bang'].items():
        pb[key] = {'dem': v.get('dem', {}), 'co_nhan': v.get('co_nhan'), 'tong': v.get('tong'),
                   'chua_co_nhan': v.get('chua_co_nhan')}
    D['phan_bo'] = {'bang': pb, 'mo_ta_tu_vung': P['phan_bo'].get('mo_ta_tu_vung', {})}

    # Đáp án (A1–A4)
    D['dap_an'] = [{'ma': g['ma'], 'mo_ta': g.get('mo_ta'), 'quan_sat': g.get('quan_sat'),
                    'tb_null': g.get('tb_null'), 'q': g.get('q'), 'ket_luan': g.get('ket_luan', '')}
                   for g in P['gia_thuyet'] if g['ma'].startswith('A')]

    # Kiểm chứng dự đoán
    kc = {}
    for K in ['V', 'G', 'L4']:
        k = P['kiem_chung'][K]
        rows = []
        for ma, s in k.get('chien_luoc_chi_tiet', {}).items():
            th = s.get('tham_dinh', {}).get('hit_at', {}).get('4', {})
            gl = s.get('giu_lai', {}).get('hit_at', {}).get('4', {})
            rows.append({'ma': ma, 'ten': s.get('ten'),
                         'th_hit': th.get('hit'), 'th_ci': th.get('ci95'),
                         'gl_hit': gl.get('hit'), 'gl_ci': gl.get('ci95'),
                         'gl_ngau_nhien': gl.get('ngau_nhien')})
        kc[K] = {'chien_luoc': k.get('chien_luoc'), 'ten': k.get('ten'),
                 'thang_tham_dinh': k.get('thang_tham_dinh'), 'hon_S1': k.get('hon_S1'), 'rows': rows}
    mp = P['kiem_chung'].get('mo_phong_de', {})
    kc['mo_phong'] = mp.get('tong_hop', {})
    kc['kiem_tra_ngau_nhien'] = {k2: P['kiem_chung'].get('kiem_tra_ngau_nhien', {}).get(k2)
                                 for k2 in ['so_bo', 'so_hoan_vi_moi_bo', 'so_p', 'so_co_quy_luat', 'ti_le']}
    D['kiem_chung'] = kc

    # Giả thuyết đầy đủ
    D['gia_thuyet'] = [{'ma': g['ma'], 'mo_ta': g.get('mo_ta'), 'quan_sat': g.get('quan_sat'),
                        'tb_null': g.get('tb_null'), 'q': g.get('q'), 'p': g.get('p'),
                        'ket_luan': g.get('ket_luan', ''), 'co_hieu_ung': g.get('co_hieu_ung')}
                       for g in P['gia_thuyet']]

    # Các giả thuyết quỹ tích chính (Q2, Q4, Q5, Q8, Q9)
    D['qgt'] = [{'ma': g['ma'], 'mo_ta': g.get('mo_ta'), 'quan_sat': g.get('quan_sat'),
                 'tb_null': g.get('tb_null'), 'q': g.get('q'), 'ket_luan': g.get('ket_luan', '')}
                for g in P['gia_thuyet'] if re.match(r'^Q(2|4|5|8|9)\.', g['ma'])]

    # Dự đoán
    D['du_doan'] = [{'id': d['id'], 'label': d['label'], 'ghi_chu': d.get('ghi_chu', ''),
                     'total': d.get('total'), 'mondai': d.get('mondai', {}), 'counts': d.get('counts', {})}
                    for d in P['du_doan']['doc']]
    D['du_doan_nghe'] = [{'id': d['id'], 'label': d['label'], 'ghi_chu': d.get('ghi_chu', ''),
                          'total': d.get('total'), 'counts': d.get('counts', {}), 'mondai': d.get('mondai', {})}
                         for d in P['du_doan']['nghe']]

    # Từng câu của 4 đề
    D['de_tom_tat'] = [{'id': d['id'], 'label': d['label'], 'du_doan': d.get('du_doan'),
                        'doc': [{'no': r['no'], 'mondai': r['mondai'], 'khoa': r['khoa'], 'loai': r['loai'],
                                 'nguon': '%s câu %s' % (r['src']['label'], r['src']['no']), 'ly_do': r['ly_do']}
                                for r in d['doc']],
                        'nghe': [{'no': r['no'], 'mondai': r['mondai'], 'khoa': r['khoa'], 'loai': r['loai'],
                                  'nguon': '%s câu %s' % (r['src']['label'], r['src']['no']), 'ly_do': r['ly_do']}
                                 for r in d['nghe']]}
                       for d in DTT]

    # Opus 25/11: chỉ còn 1 đề dự đoán do Opus tự chọn (opus\de_opus.json) — thay 4 đề máy ghép
    OP = os.path.join(ROOT, '_du_doan', 'opus', 'de_opus.json')
    if os.path.exists(OP):
        op = load(OP)
        D['du_doan'] = [dict(op['doc_index'])]
        D['du_doan_nghe'] = [dict(op['nghe_index'])]
        tt = op['tom_tat']
        D['de_tom_tat'] = [{'id': tt['id'], 'label': tt['label'], 'du_doan': True,
                            'doc': [{'no': r['no'], 'mondai': r['mondai'], 'khoa': r['khoa'], 'loai': r['loai'],
                                     'nguon': '%s câu %s' % (r['src']['label'], r['src']['no']), 'ly_do': r['ly_do']} for r in tt['doc']],
                            'nghe': [{'no': r['no'], 'mondai': r['mondai'], 'khoa': r['khoa'], 'loai': r['loai'],
                                      'nguon': '%s %s' % (r['src']['label'], r['src']['no']), 'ly_do': r['ly_do']} for r in tt['nghe']]}]

    # Danh sách nên ôn
    np_map = {}
    for _, info in NP.items():
        np_map.setdefault(nkey(info.get('diem_np', '')), info.get('diem_np', ''))
    lim = {'V': 150, 'G': 100, 'L4': 50}
    ds = {}
    for K in ['V', 'G', 'L4']:
        items = []
        for r in DSO[K][:lim[K]]:
            cac = [{'ky': labels[c['t']] if c.get('t') is not None and c['t'] < len(labels) else c.get('ky'),
                    'mondai': c.get('mondai')} for c in r.get('cac_ky', [])]
            it = {'khoa': r['khoa'], 'loai': r.get('loai'), 'nghia': r.get('nghia'),
                  'so_lan': r.get('so_lan'), 'cac_ky': cac,
                  'gan_nhat': r.get('gan_nhat'), 'diem': r.get('diem')}
            if K != 'G':
                it['cach_doc'] = r.get('cach_doc', '')
            else:
                it['dien_thi'] = np_map.get(nkey(r['khoa']), r['khoa'])
            items.append(it)
        ds[K] = items
    ds['nhieu'] = [pick(r, ['khoa', 'loai', 'so_lan', 'nghia']) for r in DSO.get('nhieu_chua_ra', [])[:50]]
    D['danh_sach'] = ds

    D['listen_href'] = '../JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html#/ky/'

    # Mã loại để hiển thị
    D['ten_nhan'] = {}
    return D


def write_out(D):
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    txt = 'window.DUDOAN = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n'
    with open(os.path.join(OUT, 'data.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(txt)
    shutil.copyfile(os.path.join(ROOT, '_chung', 'base.css'), os.path.join(OUT, 'assets', 'base.css'))
    print('data.js bytes:', len(txt.encode('utf-8')))


if __name__ == '__main__':
    write_out(build())
