from pathlib import Path
from unicorn import *
from unicorn.arm_const import *
from capstone import *
import struct,hashlib
B=0x8008000;R=0x20000000;EXIT=B+0xf0000;S=R+0x4d0
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
def trace(image,role,irq,high,rtc=False,mask=0):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 u.mem_map(B,0x100000);u.mem_write(B,image);u.mem_map(R,0x40000);u.mem_map(0x40000000,0x30000)
 u.mem_map(0xe000e000,0x2000)
 def w(a,n,size=1):u.mem_write(a,n.to_bytes(size,'little'))
 def rd(a,size=1):return int.from_bytes(u.mem_read(a,size),'little')
 def reg(i,v):u.reg_write(UC_ARM_REG_R0+i,v)
 def go(pc,end=EXIT):
  u.reg_write(UC_ARM_REG_LR,EXIT|1)
  u.emu_start(pc|1,end,count=10000)
  assert u.reg_read(UC_ARM_REG_PC)==end,(hex(u.reg_read(UC_ARM_REG_PC)),hex(end))
 def stub(cpu,pc,*args):
  if pc-B in (0x187e8,0x93cc):calls.append((hex(pc-B),cpu.reg_read(UC_ARM_REG_R0)))
  cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 calls=[]
 for a in {int(i.op_str[1:],0) for i in md.disasm(image[0x162a4:0x162ec],0x162a4) if i.mnemonic=='bl'}|{0x1d114,0x187e8,0x93cc,0x1d098}:
  u.hook_add(UC_HOOK_CODE,stub,begin=B+a,end=B+a)
 u.reg_write(UC_ARM_REG_SP,R+0x30000)
 # Recreate post-STOP state. Sleep entry clears the link flag.
 w(R+0x38c,role);w(R+0x5ef,1 if role else 0)
 w(R+0x586,1);w(R+0x31,8);w(R+0x35,0x30);w(R+0x34,4)
 w(R+0x55,1);w(R+0x134d,5);w(S+1,2);w(S+10,249,2)
 w(S,mask)
 if rtc:
  reg(1,S);go(B+0x97b72,B+0xd2ba)
 if irq:
  w(0x40013c14,irq,4)
  w(0x40020010,0x8000 if high else 0,4);w(0x40020810,0x100 if high else 0,4)
  go(rd(B+(0xe0 if irq==0x8000 else 0x9c),4))
 tag=rd(S)
 reg(4,0);reg(6,S);reg(7,R+0x34)
 u.reg_write(UC_ARM_REG_PRIMASK,1)
 if tag in (1,2):
  go(B+0x16260,B+(0x1620a if tag==2 else 0x1630c))
  assert not calls and rd(R+0x586)==1
 else:
  go(B+0x16260,B+0x97a3c)
  assert rd(R+0x586)==0 and rd(R+0x31)&0x18==0 and rd(R+0x35)&2 and not rd(S+2)
  assert ('0x187e8',41) in calls and any(a=='0x93cc' and v>0 for a,v in calls)
 return tag,rd(S+10,2),calls,rd(R+0x586)
def run():
 prev=Path('V100-RC9-Wake-Swipe-Test1/V100S_V1.06.bin')
 cur=Path('V100-RC9-RTC-Standby-Test1/V100S_V1.06.bin')
 pair=[p.read_bytes() for p in (prev,cur)]
 for p,d in zip((prev,cur),pair):
  h=hashlib.sha256(d).hexdigest();assert h in (p.parent/'SHA256SUMS.txt').read_text();print(p,h)
 for role in (0,3):
  for irq in (0x8000,0x100):
   for high,rtc,mask in [(0,0,0),(1,0,0),(0,1,0),(1,1,0),(0,0,3),(1,0,3)]:
    x,y=[trace(d,role,irq,high,rtc,mask) for d in pair]
    print(role,hex(irq),'high',high,'rtc',rtc,'touch',mask,'old',x,'new',y,flush=True)
    assert not (x[2] and not y[2])
    assert bool(y[2])==(mask==3 or (not high and not rtc))
if __name__=='__main__':run()
