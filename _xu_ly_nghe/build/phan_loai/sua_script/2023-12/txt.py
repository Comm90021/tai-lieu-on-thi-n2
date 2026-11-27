import fitz
doc = fitz.open(r"d:\N2\_xu_ly_nghe\raw\2023-12\14. script N2 12-2023.pdf")
print(doc[12].get_text())
print("=== PAGE 14 (none, 13 pages)")
