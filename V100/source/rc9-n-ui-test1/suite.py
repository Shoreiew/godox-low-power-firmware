from common import *
from concurrent.futures import ProcessPoolExecutor
def work(m):
 import os
 im=get(m,Path('new'))
 os.chdir('replay/checkout')
 sys.path.insert(0,str(Path('../work/rc9-perf-n-dev/ports').resolve()))
 from test_ports import Board
 b=Board(m,im,0)
 return b.run(False)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as ex:
  for m,res in zip('FCSO',ex.map(work,'FCSO')):
   Path(m+'-suite.json').write_text(json.dumps(res,indent=2))
