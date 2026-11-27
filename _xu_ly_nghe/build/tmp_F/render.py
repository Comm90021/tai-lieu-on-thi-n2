import sys
from pathlib import Path
sys.path.insert(0,str(Path('_xu_ly_nghe/scripts').resolve()))
from run_ky import inputs
from pypdf import PdfReader
import pypdfium2 as pdf
from PIL import Image,ImageDraw
out=Path('_xu_ly_nghe/build/tmp_F')
for ky in ['2012-12','2013-12','2019-12','2018-12','2018-07','2011-12','2010-12','2023-07']:
 for typ,path in zip(['script','paper','audio','key'],inputs(ky)):
  if typ not in ['script']:continue
  doc=pdf.PdfDocument(str(path)); print(ky,typ,len(doc))
  thumbs=[]
  for i,page in enumerate(doc):
   im=page.render(scale=2).to_pil().convert('RGB'); im.save(out/f'{ky}-{typ}-{i+1}.png')
   im.thumbnail((480,680)); thumbs.append((i+1,im))
  sheet=Image.new('RGB',(480*4,710*((len(thumbs)+3)//4)),'white'); d=ImageDraw.Draw(sheet)
  for j,(n,im) in enumerate(thumbs):
   x=j%4*480;y=j//4*710;sheet.paste(im,(x,y+25));d.text((x+5,y+5),str(n),fill='black')
  sheet.save(out/f'{ky}-sheet.jpg')
