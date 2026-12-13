from test import *
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageChops
def other(task):
 m,l=task
 folder=orig if m=='N' else Path('new')
 out=Path('audit')/m/('en' if l else 'zh')
 for i,tag in [(11,'Link'),(10,'Select'),(8,'Lamp'),(5,'Shoot')]:
  r=board(m,l,folder)
  click(r,i)
  shot(r,str(out/tag))
 return m,l
if __name__=='__main__':
 with ProcessPoolExecutor(5) as ex:
  for m,l in ex.map(other,[(m,l) for l in (0,1) for m in 'NFCSO']):
   for tag in ['Link','Select','Lamp','Shoot']:
    def read(s):return Image.open(Path('audit')/s/('en' if l else 'zh')/(tag+'.png'))
    print(m,l,tag,ImageChops.difference(read('N'),read(m)).getbbox(),flush=True)
