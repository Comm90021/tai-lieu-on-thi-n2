import sys,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path('_xu_ly_nghe/scripts').resolve()))
from run_ky import inputs
from segment_audio import ff
p=inputs('2019-07')[2]
for threshold in ['-30dB','-25dB','-20dB']:
 s=subprocess.run([ff(),'-nostdin','-ss','2450','-i',str(p),'-af',f'silencedetect=noise={threshold}:d=1.5','-f','null','-'],capture_output=True).stderr.decode('utf8','replace')
 print(threshold, '\n'.join(x for x in s.splitlines() if 'silence_' in x))
