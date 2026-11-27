import sys
from pathlib import Path
sys.path.insert(0,str(Path('_xu_ly_nghe/scripts').resolve()))
from run_ky import inputs
from pypdf import PdfReader
for ky,pages in [('2013-12',[9,10]),('2012-12',[8,9,10])]:
 doc=PdfReader(inputs(ky)[0]); print('\n',ky)
 for n in pages:
  print('PAGE',n); print(doc.pages[n-1].extract_text())
