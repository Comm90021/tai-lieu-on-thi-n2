# -*- coding: utf-8 -*-
# W4: bang tra khau ngu rut gon, lay cau that tu script nghe 32 ky.
import json, os, re, glob

NGHE_DIR = r"d:\N2\JLPT N2 - 32 đề web\data\nghe"
OUT = r"d:\N2\_tai_lieu_chot\ban_nhap\w4_khau_ngu.md"

def load(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('= {')
    return json.loads(s.rstrip().rstrip(';')[i + 2:])

def clean_ja(t):
    t = re.sub(r'<[^>]+>', '', t or '')
    t = re.sub(r'^[:：]\s*', '', t)
    t = re.sub(r'(?<=[^\x00-\x7F])\s+(?=[^\x00-\x7F])', '', t)
    return t.strip()

def cut_vi(v):
    v = (v or '').strip()
    if not v:
        return None
    if len(v) <= 100:
        return v
    cands = []  # khong cat vi: giu nguyen ban dich day du
    if not cands:
        return None
    return v[:max(cands)].strip()

# Thu thap cau nghe (bo dong sp == ナ)
lines = []   # dict(ky, label, mondai, no, item, ja, vi)
for path in sorted(glob.glob(os.path.join(NGHE_DIR, 'n2-*.js'))):
    base = os.path.basename(path)
    if base in ('index.js', 'du-doan-chot.js'):
        continue
    d = load(path)
    ky = d['ky']                       # vd 2026-07
    y, m = ky.split('-')
    label = f"{int(m)}/{y}"
    for md in d['mondai']:
        for it in md['items']:
            for ln in it.get('script', []):
                if ln.get('sp') == 'ナ':
                    continue
                ja = clean_ja(ln.get('ja', ''))
                if not ja:
                    continue
                lines.append(dict(ky=ky, label=label, mondai=md['n'],
                                  no=it.get('no'), item=it['id'], ja=ja,
                                  vi=ln.get('vi', '')))

# (ten dang, mo ta nghia, regex tren chu Nhat, ham kiem phu)
PATTERNS = [
    ("**〜てる / 〜でる** ← 〜ている", "đang làm",
     r'[てで]る(?=[。？?！!ねよけどからー～、\s]|$)'),
    ("**〜とく / 〜どく / 〜といて** ← 〜ておく / 〜ておいて", "làm sẵn, làm trước",
     r'[ぁ-ん一-龥][とど](く|いて)'),
    ("**〜ちゃう / 〜じゃう / 〜ちゃった / 〜じゃった** ← 〜てしまう / 〜てしまった", "lỡ làm mất rồi",
     r'[ちじ]ゃ(う|った)'),
    ("**〜なきゃ / 〜なくちゃ** ← 〜なければ(ならない) / 〜なくては", "phải làm",
     r'な(きゃ|くちゃ)'),
    ("**〜ちゃ / 〜ちゃいけない / 〜ちゃだめ** ← 〜ては / 〜ではいけない", "không được làm",
     r'(?<!な)(?<!こ)[ぁ-ん一-龥]ちゃ(いけ|だめ|ダメ|(?![いうっんらくあーた]))'),
    ("**〜って** ← 〜と(言う)", "nghe nói là, bảo là",
     r'って(言|いう|いって|聞|思|書)'),
    ("**〜ってこと / 〜ってのは** ← 〜ということ / 〜という(の)は", "nghĩa là, tức là",
     r'ってこと|ってのは|ってのが'),
    ("**〜んだ / 〜んです / 〜んじゃない** ← 〜のだ / 〜のです / 〜のではないか", "là vậy đó; chắc là",
     r'[ぁ-ん一-龥]ん(だ|です|だよ|だね|でしょう|じゃない)'),
    ("**〜じゃない / 〜じゃん** ← 〜ではない", "không phải; đúng không",
     r'じゃない|じゃん'),
    ("**〜っけ** (hỏi lại điều mình quên)", "hồi đó là... nhỉ?",
     r'っけ'),
    ("**〜んで** ← 〜ので", "vì (lý do)",
     r'(る|た|い|だ|う|ない)んで(?!す|しょ|しよ|でしょ)(?=[、。,，?？!！\s]|$|けど|から|ね|よ|の)'),
    ("**〜もんだ / 〜もんか** ← 〜ものだ / 〜ものか", "lẽ thường; tuyệt đối không",
     r'もん(だ|か|です)(?!もしれ)'),
    ("**〜とこ** ← 〜ところ", "đang làm, sắp làm",
     r'[るた]とこ(?=[。、?？!！ねよのでですよ\s]|$)'),
    ("**〜わけじゃない** ← 〜わけではない", "không hẳn là vậy",
     r'わけじゃ'),
    ("**〜でしょ / 〜だろ** ← 〜でしょう / 〜だろう", "phải không?; chắc là",
     r'(でしょ|だろ)(?!う)'),
    ("**なんか / なんで / なんて** ← 何か / 何で / 何て", "cái gì đó; sao lại; như là",
     r'なんか|なんで(?!す|し)|なんて'),
    ("**それじゃ / じゃあ / じゃ** ← それでは", "vậy thì, nếu thế",
     r'それじゃ|じゃあ'),
    ("**〜てもらえる? / 〜てくれない?** ← 〜ていただけますか (nhờ vả)", "nhờ làm giúp (nhẹ nhàng)",
     r'てもらえ(る|ない)[？?]|てくれない[？?]|てもらえ(る|ない)かな'),
    ("**やっぱ / あんまり / すっごく** ← やはり / あまり / すごく", "quả là; không... lắm",
     r'やっぱ|あんまり|すっごく'),
    ("**〜っていうか** ← 〜というか", "nói là... thì đúng hơn",
     r'っていうか'),
]

def ky_key(ky):
    return ky

out = ["### Khẩu ngữ rút gọn trong đề nghe", "",
       "Đọc script thấy dễ nhưng nghe không ra thường vì hội thoại nói dạng rút gọn. Mỗi dạng dưới đây có 2 câu thật trong đề nghe 32 kỳ. Cách luyện: đọc câu, rồi mở đúng câu đó trên trang 32 đề nghe lại 3 lần cho tới khi nghe ra từng âm.", ""]

report = []
GLOBAL_USED = set()
for name, meaning, rx in PATTERNS:
    pat = re.compile(rx)
    cands = []
    for ln in lines:
        if len(ln['ja']) > 80 or not pat.search(ln['ja']):
            continue
        vi = cut_vi(ln['vi'])
        if vi is None:
            continue
        cands.append((len(ln['ja']) > 40, -int(ln['ky'].replace('-', '')), ln['item'], ln, vi))
    cands.sort(key=lambda c: (c[0], c[1], c[2]))
    chosen, used_items, used_ja = [], set(), set()
    for pass_reuse in (False, True):
      if len(chosen) == 2: break
      for c in cands:
        ln, vi = c[3], c[4]
        if len(chosen) == 2: break
        if (not pass_reuse and ln['ja'] in GLOBAL_USED) or ln['item'] in used_items or ln['ja'] in used_ja:
            continue
        chosen.append((ln, vi)); used_items.add(ln['item']); used_ja.add(ln['ja']); GLOBAL_USED.add(ln['ja'])
    out.append(f"{name} — {meaning}")
    if not chosen:
        report.append(f"Không có câu cho: {name}")
    for ln, vi in chosen:
        out.append(f"    - 「{ln['ja']}」 ({ln['label']} · 問題{ln['mondai']} câu {ln['no']}) — {vi}")
    if len(chosen) < 2:
        report.append(f"Chỉ {len(chosen)} câu cho: {name}")
    out.append("")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8', newline='\n').write("\n".join(out).rstrip() + "\n")
print("so dong nghe:", len(lines))
print("\n".join(report) or "du cau")
