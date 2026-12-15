from uiscan import *
from build import paths
out=Path(os.environ['OUT'])
def state(b):
 return b.get(0x1000ff84)
def group(r):
 folder=out/'lcd'/str(r);folder.mkdir(parents=True,exist_ok=True)
 def start(sector=None):
  b=board(r,scene=1,mode=0,path=out/paths[r],sector=sector);b.dir=folder
  if not r:b.call(0x809405c,raw=True)
  elif sector is not None:
   # Restore via the stock R startup before drawing the original tile.
   b.call(0x80239c4,raw=True)
   b.set(0x20000828,3);b.set(0x20000af9,0);b.set(0x20000be3,1)
  drawer(b,400);return b
 b=start();failure=True;writes=[]
 def flash(u,pc,*args):
  rc=0
  if pc==prog:
   a,p,x=[u.reg_read(UC_ARM_REG_R0+k) for k in range(3)]
   assert a==2 and 0x800b000<=p<0x800bfd0 and b.read(p,4)==0xffffffff,(a,hex(p),b.read(p,4))
   writes.append(p);rc=int(failure)
   if not rc:u.mem_write(p,struct.pack('<I',x))
  u.reg_write(UC_ARM_REG_R0,rc);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 prog=0x8019d04 if r else 0x8019dbc
 def arm():
  for x in (prog,prog-20,prog+196):b.u.hook_add(UC_HOOK_CODE,flash,begin=x,end=x)
  b.u.ctl_remove_cache(0x8000000,0x8120000)
 def snap(name,expected):
  b.capture(name);pixels=memoryview(b.frame).cast('H');counts=[sum(pixels[320*y+20:320*y+145].tolist().count(c) for y in range(115,158)) for c in (0xffff,0xfea0,0x73ae)]
  print('tile',name,counts,'live',state(b),'writes',len(writes),flush=True);assert state(b)==expected and counts[int(bool(expected))]>65 and counts[int(not expected)]==0
 def tap():
  tile=b.get(0x1000ff88,4);assert tile
  x,y,X,Y=struct.unpack('<4h',b.u.mem_read(tile+20,8));print('rect',x,y,X,Y);b.tap((x+X)//2,(y+Y)//2);b.settle(3)
 for old,new in ((0,165),(165,0)):
  arm()
  if r:
   snap('on' if old else 'off',old);tap();snap('live'+str(new),new);b.set(0x20000820,1);failure=False;b.call(0x801fedc,raw=True);assert writes;b=start(bytes(b.u.mem_read(0x8008000,0x4000)));snap('cold'+str(new),new);continue
  snap('on' if old else 'off',old);writes.clear();failure=True;before=bytes(b.u.mem_read(0x8008000,0x4000));tap();snap('fail'+str(new),old);assert writes and b.u.mem_read(0x8008000,0x4000)==before
  failure=False;tap();snap('live'+str(new),new);b=start(bytes(b.u.mem_read(0x8008000,0x4000)));snap('cold'+str(new),new)
 print('PASS toggle color cold restore', 'deferred save' if r else 'failure retry')
if __name__=='__main__':group(int(sys.argv[1]))
