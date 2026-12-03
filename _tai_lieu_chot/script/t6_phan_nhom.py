import json,re,collections
R=json.load(open(r'd:\N2\_tai_lieu_chot\ban_nhap\t6_cap_raw.json',encoding='utf-8'))
NH=[
('kuru_iku', r'て(き|く|こ)|てい[っくか]|ていき|でき[たて]'),
('bi_sai', r'(さ|ら|か|ま|わ|た|が|ば|な)(れ|せ|させ)|させ|られ|される|された'),
('cho_nhan', r'(くれ|もら|あげ|いただ|くださ|やっ|やら)'),
('kinh_ngu', r'(お.+(に|す|し)|ご.+|いたし|申し|伺|参り|おり|なさ|いらっしゃ|拝|存じ|召し)'),
('koto_you', r'(ことに|ようにな|ようにし|ことがある|ことにな|ことにす)'),
('suy_doan', r'(みたい|はず|らしい|そう|ようだ|に違いない|かもしれ)'),
('thoi_the', r'(ばかり|ところ|つもり|うちに|たまま|ているうち)'),
('tro_tu', r'^(に|で|を|と|へ|が|は|も|の|から|まで|より|として|にとって|によって|について|ほど|など|しか|こそ|さえ|でも|なら)'),
]
groups=collections.defaultdict(list)
for r in R:
    if r['do_giong']<0.5: continue
    a=r['o'][r['a']-1]; b=r['o'][r['gan']-1]; pair=a+'|'+b
    for name,pat in NH:
        if re.search(pat,a) or re.search(pat,b):
            groups[name].append(r); break
    else:
        groups['khac'].append(r)
for k,v in groups.items():
    print('==',k,len(v))
    for r in v[:60]:
        print('  ',r['ky'],r['do_giong'],r['o'][r['a']-1],'|',r['o'][r['gan']-1])
