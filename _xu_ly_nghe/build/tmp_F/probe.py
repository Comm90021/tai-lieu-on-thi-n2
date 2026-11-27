import sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path('_xu_ly_nghe/scripts').resolve()))
from run_ky import inputs
from segment_audio import ff
s=subprocess.run([ff(),'-nostdin','-i',str(inputs('2019-07')[2]),'-f','null','-'],capture_output=True).stderr.decode('utf8','replace');print(s[-1200:])
