import pypdfium2 as p,glob
f=glob.glob(r"d:\N2\_xu_ly_nghe\raw\2012-07\*script*.pdf")[0]
d=p.PdfDocument(f);n=len(d);print(n)
for i in range(max(0,n-5),n):
    d[i].render(scale=2).to_pil().save(rf"d:\N2\_xu_ly_nghe\build\tmp_S\s{i}.png")
f=glob.glob(r"d:\N2\_xu_ly_nghe\raw\_dap_an\*.pdf")[0]
d=p.PdfDocument(f);print(len(d))
