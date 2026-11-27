import json, re, os, sys

_VI = re.compile(r'[ăâđêôơưàáạảãằắặẳẵầấậẩẫèéẹẻẽềếệểễìíịỉĩòóọỏõồốộổỗờớợởỡùúụủũừứựửữỳýỵỷỹ]', re.I)


def extract_json(text):
    t = text.strip()
    t = re.sub(r'```(?:json)?', '', t)
    i, j = t.find('{'), t.rfind('}')
    if i < 0 or j <= i:
        raise ValueError('không tìm thấy JSON ({...}) trong đầu ra')
    return json.loads(t[i:j + 1])


def validate(chunk, text):
    """chunk: dict từ build/chunks/<name>.json. Trả về (data|None, errors, warnings)."""
    errs, warns = [], []
    try:
        data = extract_json(text)
    except Exception as e:
        return None, [f'JSON lỗi: {e}'], warns
    qs = data.get('q') if isinstance(data, dict) else None
    if not isinstance(qs, list):
        return None, ['thiếu mảng "q"'], warns
    want = {q['no']: q for q in chunk['qs']}
    got = {}
    for it in qs:
        no = it.get('no') if isinstance(it, dict) else None
        if no in got:
            errs.append(f'câu {no} xuất hiện nhiều hơn 1 lần')
        got[no] = it
    for no in want:
        if no not in got: errs.append(f'thiếu câu {no}')
    for no in got:
        if no not in want: errs.append(f'câu {no} không thuộc chunk')
    for no, w in want.items():
        it = got.get(no)
        if not it: continue
        pa = it.get('pa')
        if not isinstance(pa, list) or len(pa) != 4:
            errs.append(f'câu {no}: "pa" phải có đúng 4 phần tử'); continue
        if sorted(p.get('so') for p in pa if isinstance(p, dict)) != [1, 2, 3, 4]:
            errs.append(f'câu {no}: "so" phải là 1..4 mỗi số một lần'); continue
        ds = [p['so'] for p in pa if p.get('dung') is True]
        if len(ds) != 1:
            errs.append(f'câu {no}: phải có đúng một dung:true (hiện {len(ds)})')
        elif ds[0] != w['a']:
            errs.append(f'câu {no}: dung:true ở {ds[0]} nhưng đáp án chính thức là {w["a"]}')
        for p in pa:
            ld = p.get('ly_do')
            if not isinstance(ld, str) or not ld.strip():
                errs.append(f'câu {no} pa {p["so"]}: ly_do rỗng')
            elif not _VI.search(ld):
                errs.append(f'câu {no} pa {p["so"]}: ly_do không có dấu tiếng Việt')
            if not isinstance(p.get('nghia'), str) or not p['nghia'].strip():
                warns.append(f'câu {no} pa {p["so"]}: nghia rỗng')
        if w.get('star'):
            tt = it.get('thu_tu')
            if not (isinstance(tt, list) and sorted(tt) == [1, 2, 3, 4]):
                errs.append(f'câu {no}: thu_tu phải là hoán vị của 1..4')
            elif w['a'] not in tt:
                errs.append(f'câu {no}: thu_tu không chứa đáp án {w["a"]}')
            elif w.get('star_pos') is None:
                warns.append(f'câu {no}: không xác định được vị trí ★ trong đề, bỏ qua so sánh thu_tu với vị trí in')
            elif tt[w['star_pos']] != w['a']:
                warns.append(f'câu {no}: ★ in ở ô {w["star_pos"] + 1}, theo thu_tu ở ô {tt.index(w["a"]) + 1} (chỉ cảnh báo)')
            if not (isinstance(it.get('cau_dung'), str) and it['cau_dung'].strip()):
                errs.append(f'câu {no}: thiếu cau_dung')
        if w.get('need_dich') and not (isinstance(it.get('dich'), str) and it['dich'].strip()):
            errs.append(f'câu {no}: thiếu trường dich (web chưa có bản dịch)')
        if it.get('nghi_van'):
            warns.append(f'câu {no}: nghi_van: {it["nghi_van"]}')
    return (data if not errs else None), errs, warns


def star_mismatches(chunk, data):
    """[(no, ô ★ in, ô ★ theo thu_tu)] cho các câu ★ lệch."""
    out = []
    got = {it['no']: it for it in data.get('q', [])}
    for w in chunk['qs']:
        it = got.get(w['no'])
        if w.get('star') and it and w.get('star_pos') is not None and it.get('thu_tu') and w['a'] in it['thu_tu']:
            y = it['thu_tu'].index(w['a'])
            if y != w['star_pos']:
                out.append((w['no'], w['star_pos'] + 1, y + 1))
    return out


if __name__ == '__main__':
    chunk = json.load(open(sys.argv[1], encoding='utf-8'))
    d, e, w = validate(chunk, open(sys.argv[2], encoding='utf-8').read())
    print('OK' if d else 'FAIL', e, w)
