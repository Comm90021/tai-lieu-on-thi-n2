# Opus: kiem tra tu kana tung la nhieu co de thanh dap an ky sau hon tu kana trong sach chua ra khong
import json,collections
d=json.load(open(r'd:\N2\_tai_lieu_chot\ban_nhap\t4_kana_raw.json',encoding='utf-8'))
de=d['de']; sach=d['sach']
kys=sorted({x.split('/')[0] for v in de.values() for x in v['dap_an']+v['nhieu']})
first_key={k:min([x.split('/')[0] for x in v['dap_an']],default=None) for k,v in de.items()}
first_dis={k:min([x.split('/')[0] for x in v['nhieu']],default=None) for k,v in de.items()}
A=[0,0];B=[0,0];C=[0,0]
for t in kys[10:]:
    keys_t={k for k,v in de.items() if any(x.startswith(t) for x in v['dap_an'])}
    for k in de:
        fd=first_dis[k]; fk=first_key[k]
        if fd and fd<t and (fk is None or fk>=t):
            A[1]+=1; A[0]+= k in keys_t
        if fk and fk<t:
            C[1]+=1; C[0]+= k in keys_t
    pool=[k for k in sach if (first_key.get(k) is None or first_key[k]>=t) and (first_dis.get(k) is None or first_dis[k]>=t)]
    B[1]+=len(pool); B[0]+=sum(k in keys_t for k in pool)
for n,x in (('nhieu truoc, chua la dap an',A),('trong sach, chua xuat hien',B),('da la dap an',C)):
    print(n, x, round(x[0]/x[1]*100,2) if x[1] else None,'% / ky')
print('so dap an kana moi ky', sum(len(v['dap_an']) for v in de.values())/32)
