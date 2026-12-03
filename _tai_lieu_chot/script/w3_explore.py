import json, re
p = r'd:\N2\JLPT N2 - 32 đề web\data\n2-2026-07.js'
s = open(p, encoding='utf-8').read()
i = s.index('= {')
obj = json.loads(s.rstrip().rstrip(';')[i + 2:])
print(list(obj.keys()))
d = obj
print(list(d.keys()))
for sec in d['sections']:
    print(sec['key'], [m['n'] for m in sec['mondai']])
mo = [x for x in d['sections'] if x['key']=='moji'][0]
for m in mo['mondai'][:6]:
    q = m['qs'][0]
    print(m['n'], len(m['qs']), json.dumps(q, ensure_ascii=False)[:500])
