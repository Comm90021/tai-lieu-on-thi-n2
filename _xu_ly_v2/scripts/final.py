import argparse, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from common import _BLANK


def final_one(eid):
    merged = load(os.path.join(BUILD, 'merged', eid + '.json'))
    gem = {}
    for p in glob.glob(os.path.join(BUILD, 'gemini', eid + '__*.json')):
        for it in load(p).get('q', []):
            gem[it['no']] = it
    # nguồn bổ sung khác (ví dụ raw\dokkai) có thể cắm thêm tại đây: extra[no] -> dict các trường
    out = {k: merged[k] for k in ('id', 'y', 'm', 'title')}
    out['sections'] = []
    missing = []
    for sec in merged['sections']:
        ns = {'key': sec['key'], 'label': sec['label'], 'mondai': []}
        for m in sec['mondai']:
            nm = {k: m[k] for k in ('n', 'kind', 'ja', 'instr')}
            nm['qs'] = []
            for q in m['qs']:
                g = gem.get(q['no'])
                if not g:
                    missing.append(q['no'])
                nq = {'no': q['no'], 'cau_hoi': q['s'], 'phuong_an': [], 'dap_an': q['a']}
                if 'p' in q: nq['passage'] = q['p']
                for k in ('vi', 'exp'):
                    if k in q: nq[k + '_web' if k == 'exp' else k] = q[k]
                cv = q.get('cv') if q.get('cv') and len(q['cv']) == len(q['c']) else None
                byso = {p['so']: p for p in g['pa']} if g else {}
                for i, text in enumerate(q['c'], 1):
                    gp = byso.get(i, {})
                    nghia = cv[i - 1] if cv else gp.get('nghia')
                    nq['phuong_an'].append({'so': i, 'text': text, 'nghia': nghia,
                                            'nghia_nguon': 'web' if cv else ('gemini' if gp.get('nghia') else None),
                                            'dung': i == q['a'], 'ly_do': gp.get('ly_do') or ''})
                if not g:
                    nq['chua_phan_tich'] = True
                if g and not nq.get('vi') and g.get('dich'):
                    nq['vi'] = g['dich']; nq['vi_nguon'] = 'gemini'
                if g:
                    for k in ('thu_tu', 'cau_dung', 'can_cu', 'ghi_nho', 'nghi_van'):
                        if g.get(k): nq[k] = g[k]
                if is_star(m):
                    # (đã bỏ dựng lại câu ★ và ghi_chu theo yêu cầu) chỉ xoá nghi_van nói về vị trí ★
                    nv = nq.get('nghi_van', '')
                    if nv and re.search(r'★|ngôi sao|vị trí', nv):
                        del nq['nghi_van']
                nm['qs'].append(nq)
            ns['mondai'].append(nm)
        out['sections'].append(ns)
    out['passages'] = merged['passages']  # ja (đã làm sạch), full, s, key, v
    return out, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', nargs='*')
    ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    ids = [i for i, _ in n2_ids()] if a.all else a.ids
    for eid in ids:
        try:
            out, missing = final_one(eid)
        except Exception as e:
            print(eid, 'LỖI', type(e).__name__, e); continue
        save(os.path.join(BUILD, 'final', eid + '.json'), out)
        print(eid, 'ghi xong;', f'{len(missing)} câu chưa phân tích' if missing else 'đủ phân tích')


if __name__ == '__main__':
    main()
