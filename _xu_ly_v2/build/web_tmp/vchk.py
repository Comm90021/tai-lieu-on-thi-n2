import json,re,glob,collections
c=collections.Counter()
for f in glob.glob(r"d:\N2\_xu_ly_v2\build\final\*.json"):
    t=open(f,encoding="utf-8-sig").read()
    for m in re.finditer(r"[\u02b0-\u02ff\u0300-\u036f]",t): c[(f[-15:-5],hex(ord(m.group())))]+=1
print(sum(c.values())); print(c.most_common(12))
t=open(r"d:\N2\_xu_ly_v2\build\final\n2-2011-07.json",encoding="utf-8-sig").read()
i=t.find("điều chỉnh nhiệt"); print(i)
m=re.search(r"đi.{1,3}u chỉnh nhiệt",t); print(repr(m.group()) if m else None)
