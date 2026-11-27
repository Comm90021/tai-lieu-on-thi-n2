import sys, pypdfium2 as pdfium, os
src=sys.argv[1]; out=sys.argv[2]; pages=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
os.makedirs(out, exist_ok=True)
pdf=pdfium.PdfDocument(src)
print('pages', len(pdf))
for i in (pages or range(len(pdf))):
    img=pdf[i].render(scale=2).to_pil()
    img.save(os.path.join(out, 'p%02d.png' % (i+1)))
print('ok')
