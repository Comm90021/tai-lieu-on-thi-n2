import sys, pypdf
r=pypdf.PdfReader(sys.argv[1])
for i,p in enumerate(r.pages):
    t=(p.extract_text() or '').replace('\n',' ')
    print(i+1, t[:120])
