import sys,re
from pathlib import Path
sys.path.insert(0,str(Path('_xu_ly_nghe/scripts').resolve()))
from run_ky import inputs
from parse_options import rows
from pypdf import PdfReader
import pypdfium2 as pdf
p=inputs('2010-12')[3];reader=PdfReader(p);doc=pdf.PdfDocument(str(p))
for ky in ['2010-12','2018-07','2023-07','2018-12','2011-12']:
 y,m=map(int,ky.split('-')); pat=rf'(?:0?{m}[/.-]{y}|{y}[/.-]0?{m})'
 for i in reversed(range(len(reader.pages))):
  if any(re.search(pat,''.join(t for x,t,h in sorted(s))) for _,s in rows(reader.pages[i])):
   print(ky,i+1);doc[i].render(scale=2).to_pil().save(f'_xu_ly_nghe/build/tmp_F/{ky}-key-{i+1}.png');break
