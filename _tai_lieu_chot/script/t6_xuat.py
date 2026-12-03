# -*- coding: utf-8 -*-
# Opus: chon cap ngu phap de nham (問題7 + 問題9 cua 32 de) va xuat markdown Tu 6
import json, re, glob, os, difflib

DATA = r'd:\N2\JLPT N2 - 32 đề web\data'
OUTDIR = r'd:\N2\_tai_lieu_chot\ban_nhap\tab6'
os.makedirs(OUTDIR, exist_ok=True)
TAG = re.compile(r'<[^>]+>')


def L(p):
    s = open(p, encoding='utf-8').read()
    return json.loads(s[s.index('= {') + 2:].rstrip().rstrip(';'))


def norm(t):
    return re.sub(r'[\s\u3000]+', '', TAG.sub('', t or ''))


Q = {}
for fp in sorted(glob.glob(os.path.join(DATA, 'n2-*.js'))):
    o = L(fp)
    for sec in o['sections']:
        if sec['key'] != 'bunpou':
            continue
        for m in sec['mondai']:
            if m['n'] not in (7, 9):
                continue
            for q in m['qs']:
                ops = [norm(x['t']) for x in q['o']]
                Q[(o['id'][3:], ops[int(q['a']) - 1])] = (o, m['n'], q, ops)

# (nhom, luat 1 dong, [(ky, dap an)])
NHOM = [
    ('1. 〜てくる · 〜ていく · 〜ている · 〜てみる',
     'てくる = thay đổi đã diễn ra từ trước ĐẾN BÂY GIỜ (hoặc lại gần người nói). ていく = thay đổi từ bây giờ TRỞ ĐI (hoặc rời xa). ている = trạng thái đang có. てみる = thử làm.',
     [('2022-12', '増えてきました'), ('2012-07', '登っている'), ('2018-12', 'やらせてもらってきた')]),
    ('2. Bị động · sai khiến · sai khiến bị động',
     'れる/られる = bị (người khác làm với mình). せる/させる = bắt / cho phép người khác làm. させられる = bị bắt làm (mình không muốn). させてもらう/させていただく = xin phép được làm.',
     [('2010-07', '行かされたばかり'), ('2012-12', '繰り返されるようならば'), ('2012-07', '別れさせられそうになる'),
      ('2010-07', 'やらせていただけないでしょうか'), ('2024-07', '参加させてみようか'), ('2014-07', '驚かせてやろう'),
      ('2014-07', '聞かせて'), ('2021-07', 'させてもらうことになった'), ('2023-12', '思わせてくれた'),
      ('2022-12', '飛ばされそうになった'), ('2012-12', '行かせたがっているんです')]),
    ('3. Cho – nhận: くれる · もらう · あげる · くださる · いただく',
     'Ai làm cho ai: AがBに〜てくれる (người khác làm cho TÔI), Bに〜てもらう (TÔI nhờ/được B làm), 〜てあげる (TÔI làm cho người khác). Kính ngữ: くださる = くれる, いただく = もらう.',
     [('2022-12', '言ってくれるたびに'), ('2022-07', '出してもらうことにしている'), ('2026-07', '教えてくれるはずがない'),
      ('2010-12', '楽しませてくれます'), ('2023-07', '応援していただいたおかげです'), ('2017-12', 'してくださいました'),
      ('2015-12', 'きてくれた'), ('2019-12', '言ってもらえてよかった'), ('2019-07', '遊んでもらったそうで'), ('2017-12', 'もらってくれない')]),
    ('4. ことになる / ことにする · ようになる / ようにする · なった / した',
     'になる = do hoàn cảnh/người khác quyết định, tự nhiên thành. にする = chính mình quyết định, cố ý làm. ようになる = (dần) trở nên có thể/có thói quen. ようにする = cố gắng để.',
     [('2024-07', 'ということになる'), ('2023-12', 'になることがある'), ('2024-12', '寝てしまうことがある'),
      ('2022-07', 'ようになったことから'), ('2025-07', 'ことがあるためです'), ('2026-07', 'なっただけでなく'),
      ('2012-07', 'なったおかげで'), ('2019-07', 'なったことがあっただろうか'), ('2021-12', 'するようにしたことで')]),
    ('5. Thời điểm: たばかり / てばかり · つもり · ところ · うちに · きり',
     'たばかり = vừa mới xong. てばかり = toàn làm (lặp lại, chê). 〜るつもりだった = đã định làm (mà không làm). 〜たつもり = cứ tưởng là đã làm. 〜るところだった = suýt nữa thì. 〜たきり = từ khi … rồi không … nữa.',
     [('2017-12', '負けてばかりだった'), ('2020-12', '見に行くつもりだった'), ('2024-12', '洗濯するところだった'),
      ('2024-07', '会ったきり'), ('2012-12', '使わないうちに'), ('2023-07', '起きたばかりらしく')]),
    ('6. Suy đoán và khả năng: みたい · はず · らしい · そう · に違いない · しかない · ようがない · かねない',
     'はず = suy luận chắc từ căn cứ. みたい/らしい = nghe nói, thấy có vẻ. 〜そうになる = suýt nữa. 〜しかない = chỉ còn cách. 〜はずがない = không thể nào. 〜ようがない = không có cách nào để. 〜かねない = có thể xảy ra (xấu).',
     [('2022-07', '予約しないといけないみたい'), ('2014-07', '伝わっていなかったらしい'), ('2015-07', '眠ってしまいそうになった'),
      ('2014-12', 'あきらめるしかない'), ('2025-12', '考えていないに違いない'), ('2021-12', '確かめようがない'),
      ('2010-12', '直しようがない'), ('2017-07', '同じでいいはずがない'), ('2011-12', '延期せざるを得ない'), ('2021-12', '切れそうにない')]),
    ('7. Phủ định và cảm xúc: ことはない / わけではない · わけにはいかない · ずにはいられない · どれだけ〜か · ほうがよかった',
     'ことはない = không cần phải. わけではない = không hẳn là. わけにはいかない = không thể (vì lý lẽ/đạo lý). ずにはいられない = không thể không (tự nhiên muốn). どれだけ〜か = biết bao nhiêu. たがる = người khác muốn (ngôi 3).',
     [('2022-07', '心配することはない'), ('2015-07', '慌てることはありません'), ('2018-07', '進めるわけにはいかない'),
      ('2013-07', '休むわけにはいかない'), ('2026-07', '調べずにはいられない'), ('2012-12', 'どれだけよかったか'),
      ('2017-12', '入れたほうがよかったかな'), ('2018-07', '行きたがらなかった'), ('2024-12', 'やりたがらないのなら'),
      ('2022-12', '期待していたほどではなかった'), ('2011-12', 'しないでもないが')]),
    ('8. Trợ từ ghép hay bị tráo',
     'Mẹo: dịch thử từng phương án vào chỗ trống, đặc biệt các cặp chỉ khác 1–2 chữ: によって (tùy/bởi) ≠ にとって (đối với ai); として (với tư cách) ≠ にとって; に対して (đối với, hướng tới) ≠ に関して (liên quan đến); にかかわらず (bất kể) ≠ に限らず (không chỉ).',
     [('2015-07', 'によって'), ('2025-12', 'としてではなく'), ('2019-07', 'としては'), ('2024-12', 'に対して'),
      ('2026-07', 'に沿って'), ('2019-12', 'に備えて'), ('2023-12', 'にかかわらず'), ('2012-12', 'にもかかわらず'),
      ('2021-07', 'にかぎって'), ('2015-12', 'にかけては'), ('2025-12', 'に限り'), ('2023-12', 'に至っては'),
      ('2025-12', 'からには'), ('2016-07', '話し合った末に'), ('2023-07', 'ほかならない'), ('2026-07', 'でしか')]),
]

miss = []
idx = 0
chunk = ''


def flush():
    global idx, chunk
    if chunk.strip():
        idx += 1
        open(os.path.join(OUTDIR, f'{idx:02d}.md'), 'w', encoding='utf-8').write(chunk)
    chunk = ''


def short(t, n=260):
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'


tong = 0
for ten, luat, ds in NHOM:
    block = f'## {ten}\n\n{luat}\n\n'
    for ky, ans in ds:
        k = (ky, ans)
        if k not in Q:
            miss.append(k)
            continue
        o, mn, q, ops = Q[k]
        a = int(q['a'])
        # phuong an sai gan nhat
        best = max((i for i in range(1, 5) if i != a), key=lambda i: difflib.SequenceMatcher(None, ops[a - 1], ops[i - 1]).ratio())
        y, mth = ky.split('-')
        cau = norm(q['s']).replace('()', '（　）').replace('（）', '（　）')
        if mn == 9:
            cau = '(bài 問題9) ' + (q.get('vi') or '')[:0]
        opts = ' / '.join(('**' + t + '**') if i + 1 == a else t for i, t in enumerate(ops))
        item = f'- **{ops[a-1]}** ≠ {ops[best-1]} · {int(mth)}/{y} 問題{mn}\n'
        if mn == 7:
            item += f'    - Câu: {cau}\n'
        item += f'    - Phương án: {opts}\n'
        item += f'    - Đúng: {short(q["o"][a-1].get("r", ""))}\n'
        item += f'    - Sai ({ops[best-1]}): {short(q["o"][best-1].get("r", ""))}\n'
        if ky == '2012-07' and ans == '登っている' or ky == '2022-12' and ans == '増えてきました':
            for i in range(1, 5):
                if i not in (a, best):
                    item += f'    - Sai ({ops[i-1]}): {short(q["o"][i-1].get("r", ""))}\n'
        tong += 1
        if len((chunk + block + item).encode('utf-8')) > 6000:
            flush()
        chunk += block + item
        block = ''
    chunk += '\n'
flush()
print('muc', tong, 'khuc', idx, 'thieu', miss)
