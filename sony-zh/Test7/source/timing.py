"""Synthetic X5 meter -> R parser -> native A9 serializer, with SPI replaced."""
from unicorn import *
from unicorn.arm_const import UC_ARM_REG_R0 as R,UC_ARM_REG_SP as SP,UC_ARM_REG_PC as PC,UC_ARM_REG_LR as LR
from pathlib import Path
BASE=0x800c000
from struct import pack
def board(path):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 for a,n in [(0x8000000,0x120000),(0x20000000,0x30000),(0x10000000,0x10000),(0x40000000,0x30000),(0xe000e000,4096)]:u.mem_map(a,n)
 u.mem_write(BASE,Path(path).read_bytes())
 return u
def run(u,start,*args,end=0x8001000):
 u.reg_write(SP,0x2001f000);u.reg_write(LR,end|1)
 for i,v in enumerate(args):u.reg_write(R+i,v)
 try:
    u.emu_start(start|1,end,count=65000)
    assert u.reg_read(PC)==end
 except Exception:
    print('pc/lr',hex(u.reg_read(PC)),hex(u.reg_read(LR)))
    raise
 return u.reg_read(R)
def w(u,p,v,n=1):u.mem_write(p,int(v).to_bytes(n,'little'))
def r(u,p,n=1):return int.from_bytes(u.mem_read(p,n),'little')
def test(ver,m,seq,local=8):
 u=board(ver)
 it='V1.18' in ver
 for a in (0x3e3f8,0x3e508,0x3e484,0x3d982,0x36c28,0x2a1d4) if it else (0x36be0,0x3e3b0,0x187c4,0x18814,0x2a180,0x3d926,0x3e4ec,0x3e468,0x3e3e4,0x1c194):u.mem_write(0x8000000+a,b'\x70\x47')
 u.hook_add(UC_HOOK_MEM_READ,lambda *_:w(u,0xe000e010,0x10005,4),begin=0xe000e010,end=0xe000e010)
 q=[]
 u.hook_add(UC_HOOK_CODE,lambda u,*_:u.reg_write(R,q.pop(0)),begin=(0x803e3f8 if it else 0x803e3e4),end=(0x803e3f8 if it else 0x803e3e4))
 for a,v in [(0x828,4),(0x82a,10),(0xb3b,0),(0xbc,m),(0xa23,1),(0xb87,m),(0xa4,4),(0xb2c,local%256)]:w(u,0x20000000+a,v)
 w(u,0x20000b42,495,2)
 def feed(*p):
    q[:]=p;run(u,0x8022e94 if it else 0x8022f58);assert not q
 def data():return u.mem_read(0x20000000,0x1000)+u.mem_read(0x1000f000,0x1000)
 print(ver)

 from unicorn.arm_const import UC_ARM_REG_R1,UC_ARM_REG_R4,UC_ARM_REG_R8
 feed(169,80,177,2)
 for v in (60,63,67,70,73,77,80,83,87,90,93,97,99,100,255):
  feed(169,10,189,v)
  raw=r(u,0x1000ff34)
  assert raw==v,(raw,v)
  if raw==255:continue
  vals=[]
  for row in (0,1):
   base=r(u,0x8027a70,4)+224*row
   assert 0x8090000<base<0x80a0000,hex(base)
   u.reg_write(R+2,base)
   u.reg_write(R+6,0x2000f100)
   u.reg_write(UC_ARM_REG_R8,2)
   w(u,r(u,0x8027abc,4),495,2)
   run(u,0x8027a44,end=0x8027a40)
   assert r(u,0x2000f100)==100-v
   vals.append(r(u,r(u,0x8027ab8,4),2))
  print('code',v,'counter',vals)
test('iT32_V1.18.bin',3,None)
