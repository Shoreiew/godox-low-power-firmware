import link_steps as link
"""Save an edited pair from the ordinary controller and verify the cold RF stream."""
import os,struct
from pathlib import Path
from uiscan import board,drawer
from build import paths
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0 as R,UC_ARM_REG_LR as LR,UC_ARM_REG_PC as PC
out=Path(os.environ['OUT']);path=out/paths[0];W=0x1000f6c0
b=board(0,1,2,path=path);b.dir=out/'lcd/0';b.dir.mkdir(parents=True,exist_ok=True);b.set(0x20000115,1)
b.tap(31,98);b.drag(300,150,76,150);b.tap(31,144);b.tap(31,98);b.drag(300,150,76,150);b.poll(-3);drawer(b,162);b.tap(226,40);link.pick(b,[1,2]);b.tap(220,150)
for i in [2,3,4]:link.field(b,i);b.poll(-1)
link.done(b);expected=bytes(b.u.mem_read(W,51));assert list(expected[3:9])==[97,2,2,87,2,2];writes=[]
def flash(cpu,pc,*_):
 if pc==0x8019dbc:
  op,a,v=(cpu.reg_read(R+i) for i in range(3));assert op==2 and 0x800b000<=a<0x800b5e0 and b.read(a,4)==0xffffffff
  cpu.mem_write(a,struct.pack('<I',v));writes.append(a)
 cpu.reg_write(R,0);cpu.reg_write(PC,cpu.reg_read(LR))
for addr in (0x8019dbc,0x8019e80,0x8019da8):b.u.hook_add(UC_HOOK_CODE,flash,begin=addr,end=addr)
b.u.ctl_remove_cache(0x08000000,0x08120000);b.tap(69,120);b.tap(217,88);b.capture('multiSave');b.tap(237,136);assert len(writes)==25
sector=bytes(b.u.mem_read(0x8008000,0x4000));b=board(0,1,0,path=path,sector=sector);assert b.call(0x8094000,0,raw=True)==3;assert b.call(0x8094008,0,raw=True)==0
b.call(0x8053d5a,0);b.settle(5);assert b.get(0x20000af9)&3==2 and bytes(b.u.mem_read(W,51))==expected
frames=[]
def packet(cpu,access,addr,size,value,_):frames.append(tuple(cpu.mem_read(addr-3,3))+(value,))
b.u.hook_add(UC_HOOK_MEM_WRITE,packet,begin=0x20000866,end=0x20000866);b.u.ctl_remove_cache(0x08000000,0x08120000);b.call(0x8027230)
for g,p in [(10,97),(11,87)]:
 for k,v in [(189,p),(190,2),(191,2),(178,24)]:assert (169,g,k,v) in frames
print('PASS linked A/B after cold P1, both powers and count, Hz and 24 mm',frames[:9])
