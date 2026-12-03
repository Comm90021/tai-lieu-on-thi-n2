import json
for k,key in [('2026-07','のりが入って'),('2025-12','ちょっと遠いんじゃない'),('2024-07','好きでしょ')]:
    s=open(r'd:\N2\JLPT N2 - 32 đề web\data\nghe\n2-%s.js'%k,encoding='utf-8').read(); i=s.index('= {'); o=json.loads(s.rstrip().rstrip(';')[i+2:])
    for m in o['mondai']:
        for it in m['items']:
            for l in it.get('script',[]):
                if key in l['ja']: print(k,m['n'],it['id'],l['ja'])
