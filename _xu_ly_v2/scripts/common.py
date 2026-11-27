import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'raw')
BUILD = os.path.join(ROOT, 'build')
AGY = r'C:\Users\user\AppData\Local\agy\bin\agy.exe'
MODEL = 'gemini-3.8-flash-high'

# ký tự "Nhật": kana, CJK, dấu câu Nhật, dấu câu full-width (không gồm ＿ ★ và chữ/số full-width)
_J = (r'\u3001-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f'
      r'\uff01-\uff0f\uff1a-\uff20\uff3b-\uff3e\uff40\uff5b-\uff5e')
_TAG = r'(?:</?u>)*'
_GAP = r'[ \t\u00a0\u3000]+'
_RE_GAP = re.compile(r'([' + _J + r']' + _TAG + r')' + _GAP + r'(?=' + _TAG + r'[' + _J + r'])')


def clean(t, table=False):
    """table=True (dạng 情報検索): giữ khoảng trắng phân cách ô bảng, chỉ gộp nhiều khoảng trắng thành một."""
    if not isinstance(t, str):
        return t
    t = t.replace('\r', '')
    if table:
        return re.sub(r'[ \t 　]{2,}', ' ', t)
    prev = None
    while prev != t:  # lặp để xử lý các khoảng trắng liên tiếp giữa nhiều ký tự
        prev = t
        t = _RE_GAP.sub(r'\1', t)
    return t


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def n2_ids():
    idx = load(os.path.join(RAW, 'index.json'))
    return [(i['id'], i['n']) for i in idx if re.fullmatch(r'n2-\d{4}-\d{2}', i['id'])]


_BLANK = re.compile(r'[＿_]*★[＿_]*|[＿_]+')


def star_pos(s):
    """Trả về (chỉ số 0-based của ô ★, tổng số ô) hoặc (None, tổng) nếu không xác định."""
    toks = _BLANK.findall(s or '')
    pos = [i for i, t in enumerate(toks) if '★' in t]
    if len(pos) == 1 and len(toks) == 4:
        return pos[0], len(toks)
    return None, len(toks)


def is_star(m):
    return '★' in m.get('ja', '') or '(★)' in m.get('ja', '') or any('★' in q['s'] for q in m['qs'])
