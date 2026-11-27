import sys, os
import fitz
pdf = r"d:\N2\_xu_ly_nghe\raw\2018-07\9. N2 7-2018(script).pdf"
out = r"d:\N2\_xu_ly_nghe\build\phan_loai\sua_script\2018-07"
doc = fitz.open(pdf)
print("pages", doc.page_count)
for i in range(doc.page_count):
    t = doc[i].get_text()
    hit = any(k in t for k in ["問題5", "問題 5", "問題５"])
    print(i+1, len(t), "HIT" if hit else "")
    if i+1 >= 1:
        pass
for n in range(doc.page_count):
    doc[n].get_pixmap(dpi=110).save(os.path.join(out, f"p{n+1}.png"))
