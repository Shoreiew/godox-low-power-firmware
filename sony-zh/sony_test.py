"""Exercise the Cortex-M command, power, timing and interface paths on sealed images."""
from probe import *
from build import paths,sha,pins
out=Path(os.environ['OUT'])
inputs=lab/'inputs'
R=UC_ARM_REG_R0;PC=UC_ARM_REG_PC;SP=UC_ARM_REG_SP;LR=UC_ARM_REG_LR

def until(u,start,stop,cap=30000):
 u.reg_write(SP,0x2001fbc0);u.reg_write(LR,0x8001001)
 u.emu_start(start|1,stop,count=cap);assert u.reg_read(PC)==stop,(hex(start),hex(u.reg_read(PC)))

def check(idx,old=False):
 path=(inputs if old else out)/paths[idx];r=int(idx!=0);b=board(r,v=97,path=path);u=b.u;a=fn if r else lambda x:x;z=ram if r else lambda x:x
 b.set(0x200000c9,0);b.set(0x20000115,1);b.set(0x20000afa,1);b.set(0x20000b4a,10);u.mem_write(z(0x20000b42),struct.pack('<H',495))
 u.mem_map(0xe000e000,4096);loads=[]
 def tick(cpu,k,ptr,n,value,d):cpu.mem_write(ptr,struct.pack('<I',0x10005 if b.read(0xe000e014,4) else 5))
 def wr(cpu,k,ptr,n,value,d):loads.append(value)
 u.hook_add(UC_HOOK_MEM_READ,tick,begin=0xe000e010,end=0xe000e010);u.hook_add(UC_HOOK_MEM_WRITE,wr,begin=0xe000e014,end=0xe000e014)
 def end(cpu,addr,*args):cpu.reg_write(PC,cpu.reg_read(LR))
 for addr in [0x8018a80,0x801c1ec]:u.hook_add(UC_HOOK_CODE,end,begin=a(addr),end=a(addr))
 u.ctl_remove_cache(0x8000000,0x8120000)
 def d0():
  until(u,a(0x8028528),a(0x8028812));pkt=bytes(u.mem_read(u.reg_read(SP),24));assert pkt[23]==(0xd1+sum(pkt[:23]))%256
  return pkt
 b.set(0x20000b22,7);b0(b,0,v=0);print('M receives TTL, FEC',b.get(0x20000b22));
 if not old:assert b.get(0x20000b22)==7
 b.set(0x20000af9,0);b0(b,1,v=65);print('TTL receives M, mode',b.get(0x20000af9))
 if not old:assert b.get(0x20000af9)==0
 for row in (0,1):
  b.set(0x20000b7f,row);table=(0x809c000 if r else 0x809c274)+224*row
  seq=[100,97,93,90,87,83,80,77]+([] if old else list(range(101))+[100,97,90,87]*75)
  for i,v in enumerate(seq):
   b.set(0x20000af9,1);b.set(0x1000ff20,v);b.set(0x20000af6,v);b0(b,[0,1,16,17][i%4],min(80,v));
   if i<8:b.settle(1)
   assert b.get(0x1000ff20)==v and b.get(0x20000af9)&3==1,(i,v,b.get(0x1000ff20),b.get(0x20000af9))
   pkt=d0();assert pkt[14]==(v if old and r else min(80,v)),(v,pkt.hex())
   b.set(0x20000b4a,10);loads.clear();b.call(0x8010888)
   goal=b.read(table+2*(100-v),2)
   if i<8:print('row',row,'code',v,'D0',pkt[14],'counter',goal,'reload',loads)
   assert loads==[16800,168*goal] and goal>0,(i,v,goal,loads)
  print('PASS B0 + D0 + trigger',row,len(seq))
 b.set(0x20000b7f,0);b.set(0x1000ff20,97);b.set(0x20000af9,1);b.set(0x20000b4a,10)
 u.mem_write(z(0x20000b42),bytes(2));loads.clear()
 until_start=a(0x8010888);u.reg_write(SP,0x2001fbc0);u.reg_write(LR,0x8001001);u.emu_start(until_start|1,0x8001000,count=65000)
 print('ADC=0, PC',hex(u.reg_read(PC)),'LOAD',loads,'PRIMASK',u.reg_read(UC_ARM_REG_PRIMASK))
 if old:
  assert loads[-1]==0 and u.reg_read(PC) in range(a(0x8010e60),a(0x8010e68));return
 assert u.reg_read(PC)==0x8001000 and 0 not in loads and u.reg_read(UC_ARM_REG_PRIMASK)==0
 u.mem_write(z(0x20000b42),struct.pack('<H',495))
 for mode in [1,2]:
  for row in (0,1):
   b.set(0x20000b7f,row);b.set(0x20000af9,mode);b.set(0x20000b98,0);table=(0x809c000 if r else 0x809c274)+224*row
   for v in range(256):
    b.set(0x1000ff20 if mode==1 else 0x1000ff34,v);b.call(0x802777c);x=b.get(0x20000b5c,2)
    expected=b.read(table+2*(100-v),2) if v<=100 else 0
    assert x==expected,(v,mode,row,x,expected)
 print('PASS 1024 M/Multi normal table and OFF/reserved checks')
 for v in range(70,101):
  for d in (0,1):
   for s in (1,3,10):
    b.set(0x20000af9,1);b.set(0x1000fda2,100);y=b.call(0x802e4e4 if r else 0x802e504,d,v,s,0x20000942,raw=True)
    g=[67,70,73,77,80,83,87,90,93,97,100];e=(next((x for x in g if x>v),100) if d else max(x for x in g if x<v)) if s==3 else min(100,v+(s if d else -s))
    assert y==e,(v,d,s,y,e)
 print('PASS 186 step changes')
 u.ctl_remove_cache(0x8000000,0x8120000)
 for mount in [1,2,3,4,5,6,7]:
  b.set(0x200000bc,mount)
  for top in (0,16,32,48):
   for mode in (0,1,2):
    for value in (0,70,80,81,83,87,90,93,97,100,101,255):
     p=bytearray(24);p[0]=top;p[2]=mode;p[13:23]=bytes([mode,value])*5
     sp=0x2001fbc0;u.mem_write(sp,bytes(p));u.reg_write(R,0xd1);until(u,0x80287ae if r else 0x80287f6,0x80287b2 if r else 0x80287fa)
     p[23]=0xd1
     if mount==3 and mode==1 and 80<value<=100:p[14:23:2]=bytes([80])*5
     assert u.mem_read(sp,24)==p
 print('PASS 1008 five-pair D0 checks across 7 brands')
if __name__=='__main__':
 for i in [0,1,2]:
  if i!=2:check(i,True)
  check(i)
