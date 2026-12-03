k=open(r'd:\N2\_tai_lieu_chot\script\s3_khau_ngu_da_soat.txt',encoding='utf-8').read()
t=open(r'd:\N2\_tai_lieu_chot\script\s3_main.md.tpl',encoding='utf-8').read().replace('@@KHAU_NGU@@',k)
open(r'd:\N2\_tai_lieu_chot\ban_nhap\s6_nghe.md','w',encoding='utf-8').write(t)
print(len(t))
