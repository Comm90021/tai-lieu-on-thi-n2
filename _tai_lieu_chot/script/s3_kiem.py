import json,re
t=open(r'd:\N2\_tai_lieu_chot\script\s3_khau_ngu_da_soat.txt',encoding='utf-8').read()
def norm(x): return re.sub(r'[\s?？~～!！。、,，「」.…]','',x)
cache={}
def load(k):
    if k in cache: return cache[k]
    f=r'd:\N2\JLPT N2 - 32 đề web\data\nghe\n2-%s.js'%k
    s=open(f,encoding='utf-8').read(); i=s.index('= {'); cache[k]=json.loads(s.rstrip().rstrip(';')[i+2:]); return cache[k]
for l in t.split('\n'):
    m=re.search(r'「(.+)」 \((\d+)/(\d{4}) · 問題(\d) câu ([\d-]+)\)',l)
    if not m: continue
    s,mo,y,n,c=m.groups(); k='%s-%02d'%(y,int(mo)); o=load(k)
    ok=False
    for md in o['mondai']:
        if str(md['n'])!=n: continue
        for it in md['items']:
            if it['id'].endswith('-m%s-%s'%(n,c.split('-')[0])):
                txt=' '.join(x['ja'] for x in it.get('script',[]))+it.get('question_ja','')
                ok=norm(s) in norm(txt)
    print('OK ' if ok else 'BAD',k,n,c,s[:30])
