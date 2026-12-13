from test import *
from concurrent.futures import ProcessPoolExecutor
import hashlib
from PIL import Image
def audit(task):
 m,l=task
 folder=orig if m=='N' else Path('new')
 out=Path('audit')/m/('en' if l else 'zh')
 out.mkdir(parents=True,exist_ok=True)
 r=board(m,l,folder);u=r.u
 stats={}
 def snap(tag):
  shot(r,str(out/tag))
  stats[tag]=hashlib.sha256(r.lcd.frames[-1]).hexdigest()
 def press(idx):
  obj=u.get(u.get(r.root(),-1),idx)
  assert not u.rd(obj+28)&1, (m,idx)
  u.click(obj);u.settle();r.layout()
 def slot():return u.u.mem_read(0x1000fe90,1)[0]&7
 snap('menu');click(r,6)
 for j in range(8):
  assert slot()==j,(m,slot(),j)
  tag='P'+str(j+1)
  snap(tag)
  im=Image.open(out/(tag+'.png'))
  colors=[im.getpixel((60,y)) for y in (72,113,167,218,258)]
  assert colors[0]==colors[4] and colors[1]==colors[3] and len(set(colors))==3,(m,j,colors)
  assert all(c[1]<=c[0]+15 for c in colors),(m,j,colors)
  press(11)
 assert slot()==0
 for idx in [17,18,19,17,18,19]:
  press(idx);snap('field'+str(len(stats)))
 press(14);snap('saved')
 assert u.callfn('fields',0)==7,(m,'save')
 press(14);snap('overwrite')
 press(22);snap('cancel')
 addr=json.load(open('replay/checkout/link/page/native.json'))[m]['ram']['power']
 u.u.mem_write(addr,b'\x27');press(13)
 assert u.u.mem_read(addr,1)[0]==42
 snap('applied')
 press(16);snap('clear-confirm');press(23)
 assert u.callfn('fields',0)==7
 snap('cleared')
 press(15);snap('delete-confirm');press(23)
 assert u.callfn('fields',0)==0
 snap('deleted')
 press(4);snap('back')
 assert u.get(r.root(),-1)==u.drawer()
 click(r,9);snap('step')
 (out/'checks.json').write_text(json.dumps(stats,indent=2))
 return (m,l,stats)
if __name__=='__main__':
 with ProcessPoolExecutor(5) as ex:
  base={}
  for m,l,data in ex.map(audit,[(m,l) for l in [0,1] for m in 'NFCSO']):
   if m=='N':base[l]=data
   print(m,l,len(data),[k for k in data if data[k]!=base[l][k]],flush=True)
