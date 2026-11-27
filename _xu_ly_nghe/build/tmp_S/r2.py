import pypdfium2 as p,glob
d=p.PdfDocument(glob.glob(r"d:\N2\_xu_ly_nghe\raw\_dap_an\*.pdf")[0])
t=d[5].get_textpage().get_text_range()
i=t.find("聴解");print(t[i:i+400])
