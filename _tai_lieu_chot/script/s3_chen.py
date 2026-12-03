import re
base=r'd:\N2\_tai_lieu_chot\ban_nhap'
kn=open(base+r'\w4_khau_ngu.md',encoding='utf-8').read().split('\n')
# bỏ dòng ### đầu
kn=[l for l in kn if not l.startswith('### ')]
t='\n'.join(kn).strip()
def rep(a,b):
    global t
    assert a in t,a
    t=t.replace(a,b)
rep('Mỗi dạng dưới đây có 2 câu thật trong đề nghe 32 kỳ.','Mỗi dạng dưới đây có 1–3 câu thật trong đề nghe 32 kỳ.')
# 1. とく
rep('''    - 「山田さんへの連絡が済んだら、受講生の名簿の修正もしといてもらえると助かるんだけし」 (12/2021 · 問題1 câu 1) — Sau khi liên lạc cho Yamada xong thì nếu em sửa luôn cả danh sách học viên giúp chị thì tốt quá.''',
'''    - 「袋の数を数えたらメモを私の机の上に置いといて。」 (7/2024 · 問題1 câu 2) — Đếm xong số túi thì cứ để giấy ghi chú lên bàn tôi nhé.''')
# 2. っけ
rep('''    - 「えつ、使用願い?なんだっけ?」 (12/2013 · 問題1 câu 1) — Ủa, đơn xin sử dụng phòng học á? Là cái gì thế nhỉ?''',
'''    - 「木村さん、君本社に行くの、明日だっけ?」 (12/2013 · 問題4 câu 1) — Kimura này, việc cậu đến trụ sở chính là ngày mai đúng không nhỉ?''')
# 3. っていうか
i=t.index('**〜っていうか**')
t=t[:i]+'''**なんていうか / どっちかっていうと** ← 何というか / どちらかというと — nói sao nhỉ; nói đúng hơn thì
    - 「何ていうか、例えば、嫌なことがあっても落ち込みにくくなったり。」 (7/2010 · 問題2 câu 6) — Kiểu như là, chẳng hạn có chuyện bực mình thì cũng khó bị suy sụp hơn ấy.
    - 「僕はどっちかっていうと、ドラマに出てくる町にひかれてる。」 (7/2017 · 問題2 câu 2) — Tớ thì nói đúng hơn là bị cuốn hút bởi thị trấn xuất hiện trong phim.'''
# もんだ thêm
rep('''    - 「ええ~そういうもんか」 (12/2012 · 問題5 câu 2) — Hả, thế cơ ạ?''',
'''    - 「ええ~そういうもんか」 (12/2012 · 問題5 câu 2) — Hả, thế cơ ạ?
    - 「村田さん、部長が、この前の村田さんのプレゼン見て、大したもんだって言ってたよ。」 (12/2021 · 問題4 câu 7) — Murata này, giám đốc bộ phận xem bài thuyết trình hôm nọ của cậu xong bảo là cậu cừ lắm đấy.''')
# とこ
rep('**〜とこ** ← 〜ところ — đang làm, sắp làm','**〜とこ** ← 〜ところ — chỗ, nơi; đang làm; suýt làm')
rep('''Á, chỗ ở có ổn không?''','''Á, chỗ ở có ổn không?
    - 「今加藤さんが確認してるとこで、それが終わったらパソコンに本のデータを登録してくれる?」 (7/2025 · 問題1 câu 1) — Kato đang kiểm tra rồi, xong việc đó thì em nhập dữ liệu sách vào máy tính giúp anh nhé?
    - 「遅いよ、もう少しでバス乗り遅れるとこだったよ。」 (12/2014 · 問題4 câu 8) — Lâu quá đấy, suýt chút nữa là tớ bị lỡ xe buýt rồi.''')
# đổi định dạng dòng chính
out=[]
for l in t.split('\n'):
    if l.startswith('**'): l='- '+l
    out.append(l)
t='\n'.join(out)
open(r'd:\N2\_tai_lieu_chot\script\s3_khau_ngu_da_soat.txt','w',encoding='utf-8').write(t)
print(t)
