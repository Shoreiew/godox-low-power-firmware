import link_steps as link
"""Exercise R modal, two-part journal, loss of power and mode changes on the merged image."""
from uiscan import board,drawer
from build import paths
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0 as R,UC_ARM_REG_LR as LR,UC_ARM_REG_PC as PC
import os,sys,struct,json
from pathlib import Path
idx=int(sys.argv[1]);out=Path(os.environ['OUT']);path=out/paths[idx];d=out/'lcd'/str(idx);d.mkdir(exist_ok=True,parents=True)
sym=json.loads((out/'manifest.json').read_text())[paths[idx]]['symbols'];W=0x1000f6c0
def boot(blob=None,mode=2):
 b=board(1,1,mode,path=path,sector=blob);b.dir=d;u=b.u;b.writes=[]
 def wr(cpu,pc,*args):
  if pc==0x8019d04:
   op,a,v=[cpu.reg_read(R+i) for i in range(3)];assert op==2 and 0x800b000<=a<0x800b5e0 and b.read(a,4)==0xffffffff,(op,hex(a),hex(b.read(a,4)))
   cpu.mem_write(a,struct.pack('<I',v));b.writes.append((a,v))
  cpu.reg_write(R,0);cpu.reg_write(PC,cpu.reg_read(LR))
 for a in [0x8019d04,0x8019dc8,0x8019cf0]:u.hook_add(UC_HOOK_CODE,wr,begin=a,end=a)
 u.ctl_remove_cache(0x08000000,0x08120000);assert b.read(0x1000fdc3)==1
 return b
def sector(b):return bytes(b.u.mem_read(0x8008000,0x4000))
def act(b,s,*args):return b.call(sym[s+'R'],*args,raw=True)
def values(b):return bytes(b.u.mem_read(W,51))
def report(b,tag):print(tag,'mode',b.get(0x20000af9)&3,'rows',len(b.rows()),'bytes',list(values(b)[:9]),'zoom',list(b.u.mem_read(0x1000fd80,2)),'mask',b.read(0x1000fdc6));b.heap(tag)
b=boot();b.set(0x20000115,1);b.tap(31,98);b.drag(300,150,76,150);b.tap(31,144);b.tap(31,98);b.drag(300,150,76,150);b.poll(-3)
drawer(b,162);b.capture('multiDrawer');b.tap(226,40);assert b.read(W+73)==1;link.pick(b,[1,2]);b.tap(221,150)
for i in [2,3,4]:link.field(b,i);b.poll(-1)
link.done(b);expected=values(b);assert expected[3:9]==bytes([97,2,2,87,2,2]);report(b,'linked');b.tap(69,120);assert b.read(0x1000fcda)==5
b.tap(217,88);b.tap(261,76);b.capture('multiSave');assert b.read(0x1000fb2b)==3
b.tap(237,136);b.capture('multiSaved');assert b.read(0x1000fdc6)==1 and len(b.writes)==25
b.u.mem_write(W+3,bytes([80,3,4]));b.tap(217,48);assert values(b)==expected;first=sector(b);print('P1 applied')
b=boot(first);assert act(b,'apply',0)==0 and values(b)==expected and b.read(0x1000fd80,2)==257;report(b,'restored')
assert act(b,'save',5,1)==0;assert b.read(0x1000fa78,4);b.u.mem_write(0x1000fd80,bytes([3,5]));assert act(b,'apply',5)==0 and b.read(0x1000fd80,2)==1283
b.settle(4);drawer(b,162);b.tap(227,40);assert b.read(W+73)==1;link.pick(b,[1,2]);b.tap(222,152);link.done(b);assert values(b)!=expected
pre=sector(b);b.writes.clear();rc=act(b,'save',0,3);print('overwrite',rc,len(b.writes));assert rc==0 and len(b.writes)==24;modified=values(b);journal=b.writes
for cut in range(25):
 raw=bytearray(pre)
 for a,v in journal[:cut]:struct.pack_into('<I',raw,a-0x8008000,v)
 t=boot(bytes(raw));assert act(t,'apply',0)==0 and values(t)==(expected if cut<24 else modified),(cut,list(values(t)[:9]));assert act(t,'apply',5)==0 and values(t)==expected
 print('journal',cut,'OK')
b=boot(first,0);report(b,'Gr');assert act(b,'save',1,3)==0;drawer(b,162);b.tap(69,120);assert b.read(0x1000fcda)==5;b.tap(217,48);b.tap(290,14);b.call(0x8053d5a,0)
for _ in range(4):
 if not b.get(0x20000db4): break
 b.drag(155,150,155,2);b.settle(6)
assert not b.get(0x20000db4);b.call(0x8053d5a,0);b.settle(8);assert len(b.rows())==4;report(b,'from Gr');b.capture('presetToMulti');assert b.get(0x20000af9)&3==2 and values(b)==expected
assert act(b,'apply',1)==0;b.call(0x8053d5a,0);b.settle(8);assert len(b.rows())==17;report(b,'back Gr');b.capture('presetToGr');assert b.get(0x20000af9)&3!=2
print('PASS R link, P1/P6, optional zoom, cold boot, interrupted overwrite, Gr / Multi')
