import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *


def rebuild_from_s(pv):
    """Dựng tiếng Nhật từ vi.p[pid].s[].ja (xuống dòng theo cờ p)."""
    out = ''
    for x in pv.get('s', []) if pv else []:
        ja = x.get('ja', '')
        if not ja: continue
        out += ('\n' if x.get('p') and out else '') + ja
    return out


_END = '選びなさい。'


def cut_instr(i):
    k = i.find(_END)
    return (i[:k + len(_END)], True) if k >= 0 and len(i) > k + len(_END) else (i, False)


def norm_blanks(t, nums):
    """Chuẩn hoá chỗ trống đánh số (48 / 49. / .50 / 51.。) thành （48）; nums = các số câu của chỗ trống."""
    for n in sorted(nums, reverse=True):
        t = re.sub(r'[ \.]*(?<![\d])' + str(n) + r'(?![\d年月日時分円人%個歳回])[ \.]*', f'（{n}）', t)
    return t


_RE_TAIL = re.compile(r'\n[぀-鿿・]{1,8}\.[ \n]*$')


def strip_junk(t):
    return _RE_TAIL.sub('\n', t)


_RE_NL = re.compile(r'(?<=[ぁ-ヿ一-鿿、])[ ]*\n[ ]*(?=[ぁ-ヿ一-鿿])')


def join_lines(t, tbl=False):
    """Bỏ xuống dòng thừa giữa chữ Nhật trong câu đề (không đụng 」\\n兄「 của hội thoại; với bảng chỉ xử lý phần trước dòng ____)."""
    if tbl:
        k = t.find('\n______')
        return _RE_NL.sub('', t[:k]) + t[k:] if k >= 0 else t
    return _RE_NL.sub('', t)


def merge_one(eid):
    ex = load(os.path.join(RAW, 'exam', eid + '.json'))
    vp = os.path.join(RAW, 'vi', eid + '.json')
    vi = load(vp) if os.path.exists(vp) else {'q': {}, 'p': {}}
    vq, vpp = vi.get('q', {}), vi.get('p', {})
    out = {'id': eid, 'y': ex.get('y'), 'm': ex.get('m'), 'title': ex.get('title'), 'sections': [], 'passages': {}}
    issues = []
    # pid dùng cho dạng 情報検索 (bảng): giữ khoảng trắng ô bảng
    table_pids = set()
    for s in ex['sections']:
        for m in s['mondai']:
            if '情報検索' in m['ja']:
                table_pids |= {str(q['p']) for q in m['qs'] if q.get('p') is not None}

    # chỗ trống đánh số của 文章の文法: pid -> các số câu
    blank_nums = {}
    for s in ex['sections']:
        for m in s['mondai']:
            if '文章の文法' in m['ja']:
                for q in m['qs']:
                    if q.get('p') is not None:
                        blank_nums.setdefault(str(q['p']), set()).add(q['no'])

    def fix(t, pid):
        t = strip_junk(t.rstrip('\n') + '\n') if t else t
        return norm_blanks(t, blank_nums[pid]) if pid in blank_nums else t

    def ja_of(pid):
        raw = clean(ex['passages'].get(pid, ''), table=pid in table_pids)
        if len(raw.strip()) >= 30:
            return fix(raw, pid), 'raw'
        rb = clean(rebuild_from_s(vpp.get(pid)))
        if len(rb.strip()) >= 30:
            return fix(rb, pid), 'vi.s'
        return '', None

    used, need = set(), set()
    nq = 0
    for s in ex['sections']:
        sec = {'key': s['key'], 'label': s['label'], 'mondai': []}
        for m in s['mondai']:
            tbl = '情報検索' in m['ja']
            instr, was_cut = cut_instr(clean(m['instr']))
            if was_cut:
                issues.append(f'mondai {m["n"]}: instr bị cắt sau "選びなさい。" (dính rác {len(clean(m["instr"])) - len(instr)} ký tự)')
            if '文章の文法' in m['ja']:
                instr = norm_blanks(instr, {q['no'] for q in m['qs']})
            mm = {'n': m['n'], 'kind': m['kind'], 'ja': m['ja'], 'instr': instr, 'qs': []}
            last_good = None
            for q in m['qs']:
                nq += 1
                v = vq.get(str(q['no']), {})
                nq_ = {'no': q['no'], 's': join_lines(clean(q['s'], table=tbl), tbl), 'c': [clean(x) for x in q['c']], 'a': q['a']}
                pid = q.get('p')
                if pid is not None:
                    pid = str(pid)
                    if not ja_of(pid)[1] and last_good and last_good != pid:
                        issues.append(f'câu {q["no"]}: passage {pid} hỏng, tự khắc phục: dùng passage {last_good} (cùng mondai {m["n"]})')
                        pid = last_good
                    elif ja_of(pid)[1]:
                        last_good = pid
                    nq_['p'] = int(pid)
                    used.add(pid)
                    if s['key'] == 'dokkai' or m['n'] == 9 or '文章の文法' in m['ja']:
                        need.add(pid)
                if v.get('vi'): nq_['vi'] = v['vi']
                if v.get('exp'): nq_['exp'] = v['exp']
                if v.get('cv'): nq_['cv'] = v['cv']
                if not v.get('vi'): issues.append(f'câu {q["no"]}: thiếu vi (Gemini sẽ trả "dich")')
                if not v.get('exp'): issues.append(f'câu {q["no"]}: thiếu exp (để trống)')
                if len(q['c']) != 4: issues.append(f'câu {q["no"]}: c có {len(q["c"])} phương án')
                if not isinstance(q['a'], int) or not 1 <= q['a'] <= len(q['c']):
                    issues.append(f'câu {q["no"]}: đáp án a={q["a"]} ngoài phạm vi')
                if 'cv' in v and len(v['cv']) != len(q['c']):
                    issues.append(f'câu {q["no"]}: cv có {len(v["cv"])} mục ≠ {len(q["c"])} (bỏ cv)')
                    nq_.pop('cv', None)
                mm['qs'].append(nq_)
            sec['mondai'].append(mm)
        out['sections'].append(sec)
    for pid in sorted(used, key=int):
        txt, src = ja_of(pid)
        if not src:
            sev = '**NGHIÊM TRỌNG** (đọc hiểu/文章の文法 cần)' if pid in need else 'vô hại (chỉ câu ngữ pháp/từ vựng tham chiếu rác)'
            issues.append(f'passage {pid}: thiếu/rác trong cả raw lẫn vi.p - {sev}')
            continue
        pv = vpp.get(pid)
        if not pv:
            issues.append(f'passage {pid}: thiếu bản dịch trong vi.p')
        p = {'ja': txt, 'ja_nguon': src}
        if pv:
            p['full'] = pv.get('full', [])
            p['s'] = [{**x, 'ja': (norm_blanks(clean(x.get('ja', '')), blank_nums[pid]) if pid in blank_nums
                                   else clean(x.get('ja', '')))} for x in pv.get('s', [])]
            if pv.get('key'): p['key'] = pv['key']
            if pv.get('v'): p['v'] = pv['v']
        out['passages'][pid] = p
    # bỏ tham chiếu passage đã bị loại (rác)
    for sec in out['sections']:
        for m in sec['mondai']:
            for q in m['qs']:
                if 'p' in q and str(q['p']) not in out['passages']:
                    del q['p']
    return out, nq, issues


def main():
    ids = n2_ids()
    lines = ['# Audit merge', '', f'Số đề N2: {len(ids)}', '']
    for eid, n in ids:
        if not os.path.exists(os.path.join(RAW, 'exam', eid + '.json')):
            lines.append(f'- {eid}: THIẾU file exam'); continue
        out, nq, issues = merge_one(eid)
        save(os.path.join(BUILD, 'merged', eid + '.json'), out)
        flag = '' if nq == n else f'  **LỆCH: index n={n}, thực tế {nq}**'
        lines.append(f'## {eid}: {nq} câu (index n={n}){flag}')
        lines += [f'- {i}' for i in issues] or ['- (không có vấn đề)']
    os.makedirs(BUILD, exist_ok=True)
    with open(os.path.join(BUILD, 'audit.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('done', len(ids))


if __name__ == '__main__':
    main()
