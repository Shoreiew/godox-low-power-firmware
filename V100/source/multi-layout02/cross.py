"""Reinject the bytes sent by one emulated controller into other receivers' SPI reads."""
from vsim import *
import gc
out=Path(os.environ['VO']);conf=json.loads(Path(__file__).with_name('mounts.json').read_text())
RX = {
    'C': (0x8210,0x20000553,0x2000133c,0x801417c,0x802ce1c,0x801def8,0x8019bc4),
    'N': (0x7ef0,0x20000513,0x20001300,0x80143b8,0x802c64c,0x801d608,0x8019068),
    'S': (0x8ce4,0x20000555,0x20001340,0x8014cd8,0x802cfe8,0x801e14c,0x8019e68),
    'F': (0x8cec,0x20000503,0x200012f0,0x8014f60,0x802cf80,0x801dfbc,0x8019d5c),
    'O': (0x8098,0x2000054d,0x2000133c,0x80144bc,0x802c484,0x801d530,0x8019208),
}
def board(m):return Board(m,(out/conf[m]['name']).read_bytes())
def rx(m,seqs):
 ui=board(m);u=ui.u;c=conf[m];inc,slot,settings,spi,read,f1,f2=RX[m];q=[]
 def device(cpu,pc,*_):
  if pc==read:cpu.reg_write(UC_ARM_REG_R0,q.pop(0))
  cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 for pc in (read,f1,f2):u.hook_add(UC_HOOK_CODE,device,begin=pc,end=pc)
 u.ctl_remove_cache(BASE,BASE+0x100000)
 def set1(a,v):u.mem_write(a,bytes([v]))
 def byte(a):return u.mem_read(a,1)[0]
 def receive(*f):q.extend(f);ui.call(spi-BASE);assert not q
 set1(c['role'],4)
 for src,seq in seqs.items():
  for i in range(16):
   idx=c['shift']+min(5,i);g=(i+10)%16;set1(c['role']+2,g);set1(slot,idx);set1(settings+23,g)
   set1(c['ctrl'],0)
   for f in seq:receive(*f)
   assert byte(c['ctrl'])&3==2
   v=[byte(c['power']+idx),byte(c['count']),byte(c['hz'])];assert v==expected(seq,g)[:3],(m,src,i,v,expected(seq,g))
   assert byte(c['ctrl']+7)==zoom(expected(seq,g)[-1]),(m,src,i,byte(c['ctrl']+7))
   receive(169,(g+1)%16,190,8);receive(169,(g+1)%16,191,9);assert v==[byte(c['power']+idx),byte(c['count']),byte(c['hz'])]
  print('PASS',src,'-> V100'+m,'16 addresses, power/count/Hz/native zoom and neighbor isolation')
sys.path.insert(0,os.environ['SRC'])
from uiscan import board as itboard, drawer
from build import paths
import receive as arm
import link_steps as itlink
import link_steps_v as vlink
itout=Path(os.environ['OUT'])
def zoom(mm):return max(2,min(7,[0,24,28,35,50,70,80,105,135,200].index(mm)))
def expected(seq,g):
 d={k:v for h,id,k,v in seq if h==169 and id==g};return [d[189],d[190],d[191],d[178]]
def vtx(m, mm=135):
 assert mm in (135, 200)
 ui=board(m);wire=ui.wire
 def tap(x,y):ui.feed('touch',1,x,y);ui.feed('touch',0,x,y)
 def spin(n):ui.feed('wheel',diff=n)
 tap(24,78);tap(160,77);spin(-24);tap(24,159);tap(24,159);tap(159,157);spin(-21);tap(334,23);vlink.pick(tap,[0,1]);spin(1);vlink.field(tap,2);spin(2);vlink.field(tap,3);spin(15);vlink.field(tap,4);spin(7 if mm == 135 else 8);vlink.done(tap)
 for i in range(2,16):
  spin(1)
  assert ui.u.mem_read(0x1000fc08,1)[0]==i
  ui.feed('wheel',1);ui.feed('wheel',0)
 tap(330,20);vlink.pick(tap);vlink.field(tap,4);spin(1);vlink.apply(tap);wire.clear();ui.call(ui.cfg['sync'])
 seq=[tuple(wire[i+1:i+5]) for i in range(len(wire)-6) if wire[i:i+2]==b'\x7f\xa9' and wire[i+5:i+7]==b'\x35\x3b']
 print('V100'+m,len(seq),seq[:10]);assert expected(seq,10)==[97,3,16,mm] and expected(seq,11)==[87,3,16,mm];return seq
def ittx(j, mm=28):
 assert mm in (28, 200)
 b=itboard(int(j!=0),1,2,path=itout/paths[j]);u=b.u;seq=[]
 b.set(0x20000115,1);b.tap(31,98);b.drag(300,150,76,150);b.tap(31,144);b.tap(31,98);b.drag(300,150,76,150);b.poll(-3)
 drawer(b,162);b.tap(226,40);itlink.pick(b,[1,2]);b.tap(220,150)
 for i in (2,3,4):itlink.field(b,i);b.poll(-1)
 itlink.done(b)
 for _ in range(4):
  if not b.get(0x20000db4):break
  b.drag(155,150,155,2);b.settle(5)
 assert not b.get(0x20000db4)
 for k in range(3,17):b.poll(-1);b.tap(31,98)
 drawer(b,162);b.tap(226,40);itlink.pick(b);itlink.field(b,4)
 # The iT32 encoder caps one sample at three detents. Advance from 24 mm.
 for _ in range(1 if mm == 28 else 8):b.poll(-1)
 itlink.done(b)
 def write(cpu,access,addr,size,value,_):seq.append(tuple(cpu.mem_read(addr-3,3))+(value,))
 u.hook_add(UC_HOOK_MEM_WRITE,write,begin=0x20000866,end=0x20000866);u.ctl_remove_cache(0x08000000,0x08120000);b.call(0x8027230)
 seq=[f for f in seq if f[0]==169 and f[2] in (177,178,189,190,191)]
 print(paths[j],len(seq),seq[:10]);assert expected(seq,10)==[97,2,2,mm] and expected(seq,11)==[87,2,2,mm];return seq
def itrx(j,seqs):
 it=j==0;u=arm.board(itout/paths[j]);q=[]
 for a in (0x3e3f8,0x3e508,0x3e484,0x3d982,0x36c28,0x2a1d4) if it else (0x36be0,0x3e3b0,0x187c4,0x18814,0x2a180,0x3d926,0x3e4ec,0x3e468,0x3e3e4,0x1c194):u.mem_write(0x8000000+a,b'\x70\x47')
 u.hook_add(UC_HOOK_MEM_READ,lambda *_:arm.w(u,0xe000e010,0x10005,4),begin=0xe000e010,end=0xe000e010)
 pc=0x803e3f8 if it else 0x803e3e4;u.hook_add(UC_HOOK_CODE,lambda u,*_:u.reg_write(arm.R,q.pop(0)),begin=pc,end=pc)
 delta=2*(not it)
 for a,v in [(0x828,4),(0x82a,10),(0xb3b+delta,0),(0xbc,3),(0xa23,1),(0xb87+delta,3),(0xa4,4),(0xb2c+delta,8)]:arm.w(u,0x20000000+a,v)
 arm.w(u,0x20000b42+delta,495,2)
 def feed(*p):q[:]=p;arm.run(u,0x8022e94 if it else 0x8022f58);assert not q
 for src,seq in seqs.items():
  for g in range(16):
   arm.w(u,0x20000af9+delta,0)
   arm.w(u,0x2000082a,g)
   for frame in seq:feed(*frame)
   fields=[0x1000ff34,0x20000ae0+2*(not it),0x20000ae2+2*(not it),0x20000b00+2*(not it)]
   v=[arm.r(u,p) for p in fields];exp=expected(seq,g);exp[-1]=zoom(exp[-1]);assert v==exp,(j,src,g,v,exp)
   assert arm.r(u,0x20000af9+delta)&3==2
   for k,x in [(189,80),(190,8),(191,9),(178,50)]:feed(169,(g+1)%16,k,x)
   assert [arm.r(u,p) for p in fields]==v
  print('PASS',src,'->',paths[j], '16 addresses, power/count/Hz/zoom')
 arm.w(u,0x2000082a,10)
 for v in (20,60,67,70,73,77,80,83,87,90,93,97,99,100,101,254,255):
  feed(169,10,189,v);level=255 if v==255 else min(v,100);assert arm.r(u,0x1000ff34)==level
  for row in range(2):
   arm.w(u,0x20000b7f+delta,row);arm.w(u,0x20000b98+delta,0);arm.run(u,0x802777c if it else 0x8027768)
   want=arm.r(u,(0x809c274 if it else 0x809c000)+row*224+2*(100-level),2) if level<=100 else 0
   got=arm.r(u,0x20000b5c+delta,2);assert got==want,(j,v,row,want,got)
  print('RX timer',j,v,level,got)
if __name__=='__main__':
 seqs={}
 for j in range(3):seqs[paths[j].split('/')[0]]=ittx(j);gc.collect()
 for m in conf:seqs['V100'+m]=vtx(m);gc.collect()
 for k,seq in seqs.items():assert (169,80,177,2) in seq and len(seq)==65,(k,len(seq))
 (out/'checks'/'cross-frames.json').write_text(json.dumps(seqs,indent=1))
 for j in range(3):itrx(j,seqs);gc.collect()
 for m in conf:rx(m,seqs);gc.collect()
 print('PASS 8 TX x 8 RX x 16 groups')
 # Also check the upper zoom endpoint on real emulated UI and B2 transmit paths.
 high = {}
 for j in range(3):
  high[paths[j].split('/')[0]] = ittx(j, 200)
  gc.collect()
 for m in conf:
  high['V100'+m] = vtx(m, 200)
  gc.collect()
 for name, seq in high.items():
  assert (169, 10, 178, 200) in seq and (169, 11, 178, 200) in seq, name
 (out/'checks'/'zoom-200-frames.json').write_text(json.dumps(high, indent=1))
 for j in range(3):
  itrx(j, high)
  gc.collect()
 for m in conf:
  rx(m, high)
  gc.collect()
 print('PASS 200 mm A/B on all 8 transmitters, native zoom mapping on 8 receivers')
