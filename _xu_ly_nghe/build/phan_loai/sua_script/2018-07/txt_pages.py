import fitz
doc = fitz.open(r"d:\N2\_xu_ly_nghe\raw\2018-07\9. N2 7-2018(script).pdf")
print("=== PAGE 14")
print(doc[13].get_text())
print("=== PAGE 13 images:", len(doc[12].get_images()), "PAGE 14 images:", len(doc[13].get_images()))
