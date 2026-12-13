from common import *
import os
sys.path.insert(0,str(Path('replay/checkout/ui/rc2/drawer').resolve()))
from verify_drawer import Replay,rect,PRESET,STEP
from verify_ui import png
from unicorn import UC_HOOK_BLOCK
from unicorn.arm_const import *
def board(m,lang=1,folder=orig):
 r=Replay(get(m,folder),language=lang,model=m)
 r.enter(1)
 return r
def shot(r,f):
 u=r.u
 r.layout()
 u.call(0x343f0+r.delta,r.root())
 u.call(r.lcd.refresh,r.lcd.timer)
 Path(f+'.png').write_bytes(png(r.lcd.frames[-1]))
def click(r,n):
 u=r.u
 u.click(r.key(n));u.settle();r.layout()
if __name__=='__main__':
 m=sys.argv[1];r=board(m);u=r.u
 shot(r,m+'d')
 blocks={}
 def hook(cpu,a,s,d):
  if a>=B+0x50000:blocks[a-B]=s
 h=u.u.hook_add(UC_HOOK_BLOCK,hook)
 click(r,int(sys.argv[2]))
 u.u.hook_del(h)
 shot(r,m+'p')
 import itertools
 for k,g in itertools.groupby(sorted(blocks),lambda i:i>>12):
  a=list(g);print(hex(min(a)),hex(max(a)+blocks[max(a)]),len(a))
 Path(m+sys.argv[2]+'.json').write_text(json.dumps(blocks))
