from lab import *
from unicorn import *
from unicorn.arm_const import *
def b0(b,mode=1,v=80,flag=16):
 p=bytearray(23);p[0]=flag;p[1]=mode;p[2]=1;p[6:9]=bytes([1,64,1]);p[13:21]=bytes([mode&3,v])*4
 b.u.mem_write(ram(0x20001469) if b.r else 0x20001469,bytes(p));b.set(0x20000a0a,1);b.call(0x801cd24)
def log(b):
 from collections import deque
 q=deque(maxlen=65)
 def h(u,a,s,d):q.append('%x'%a)
 b.u.hook_add(UC_HOOK_BLOCK,h);b.u.ctl_remove_cache(0x8000000,0x8120000)
 return q
if __name__=='__main__':
 for r in (0,1):
  b=board(r);b.set(0x200000c9,0);b.set(0x20000115,1)
  for v in (100,97,93,90,87,83,80,77,73,70,37,0):
   for mo in [0,1,16,17]:
    b.set(0x20000af9,1);b.set(0x1000ff20,v);b.set(0x20000b22,7);b0(b,mo,80 if mo&1 else 0);b.settle(1)
    print(v,mo,'=> M',b.get(0x20000af9),'power',b.get(0x1000ff20),'fec',b.get(0x20000b22),'slot',b.get(0x200000c8),b.get(0x200000c9))
  for scene in [0,1]:
   for mount in [3,1]:
    b=board(r,scene,mount=mount);b.drag(150,3,150,155);b.call(0x804f844,b.get(0x20000c88,4),0,0);b.settle(4);q=log(b)
    try:b.tap( 70 if not scene else 230,40);b.settle(7);b.capture(f'Menu{mount}-{scene}')
    except Exception as e:print(e,' '.join(q))
