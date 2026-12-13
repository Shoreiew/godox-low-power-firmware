from port import *
sys.path.insert(0,str(Path('replay/checkout/space').resolve()))
from native import Machine,DSC
from draw import frame,prepare
import draw
draw.W=draw.H=168
def check(m):
 old=get(m);bank,loc=build(m)
 x=Machine(bytes(bank.b),m)
 assert x.call(x.symbols['open'],DSC,B+bank.desc,0,0)==1
 dec=word(x.u.mem_read(DSC,40),0)
 assert not word(x.u.mem_read(DSC,40),24)
 for y in range(152):
  for start,count in [(0,152),(40,68),(151,1),(0,0)]:
   pos=bank.lo+(152*y+start)*3
   x.u.mem_write(DSC+508,b'\xcc'*(count*3+8))
   assert x.call(bank.read,dec,DSC,start,y,count,DSC+512)==1
   assert x.u.mem_read(DSC+508,count*3+8)==b'\xcc'*4+old[pos:pos+count*3]+b'\xcc'*4
 x.call(x.symbols['close'],DSC)
 before=prepare(old,m);after=prepare(bytes(bank.b),m)
 for clip in [(0,0,167,167),(30,24,80,74)]:
  r=dict(width=152,height=152,descriptor=bank.desc)
  raw=frame(before,r,0,256,clip)
  assert raw!=b"\x35\xa7"*(168*168)
  assert raw==frame(after,r,0,256,clip)
 print(m,'PASS 152 full lines, 456 partial/zero length, two native draws')
if __name__=='__main__':
 for m in 'FCSO':check(m)
