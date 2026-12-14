"""Run the R stock startup, settings, extended records and rollover in Unicorn."""
import sys,struct
from pathlib import Path
from unicorn import Uc,UC_HOOK_CODE,UC_ARCH_ARM,UC_MODE_MCLASS,UC_MODE_THUMB
from unicorn.arm_const import *
from hashlib import sha256
from power.manual_r import BASE
rom=Path(sys.argv[1] if len(sys.argv)>1 else 'engineering/link.bin').read_bytes()
SECTOR=0x8008000
STOP=0x080ff000
def call(u,offset,*args):
 for r,v in zip([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3],args):u.reg_write(r,v)
 u.reg_write(UC_ARM_REG_SP,0x2001fbc0)
 u.reg_write(UC_ARM_REG_LR,STOP|1)
 u.emu_start(BASE+offset+1,STOP,count=3000000)
 assert u.reg_read(UC_ARM_REG_PC)==STOP,hex(u.reg_read(UC_ARM_REG_PC))
 assert u.reg_read(UC_ARM_REG_SP)==0x2001fbc0
 return u.reg_read(UC_ARM_REG_R0)
def boot(sector,mount):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 for p,n in [(0x8000000,0x100000),(0x20000000,0x20000),(0x10000000,0x10000),(0x40000000,0x30000)]:u.mem_map(p,n)
 u.mem_write(BASE,rom)
 u.mem_write(SECTOR,sector)
 ops=[]
 def flash(cpu,pc,size,unused):
  a,b,c=[u.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
  if pc==BASE+0xdd04:
   assert a==2 and 0x800b000<=b<0x800bfd0 and not b%4,(hex(a),hex(b))
   assert int.from_bytes(u.mem_read(b,4),'little')&c==c
   u.mem_write(b,struct.pack('<I',c));ops.append(b)
  if pc==BASE+0xdbec:
   assert int.from_bytes(u.mem_read(a,4),'little')==0 and int.from_bytes(u.mem_read(a+8,4),'little')==2
   u.mem_write(SECTOR,b'\xff'*0x4000);ops.append('erase')
  cpu.reg_write(UC_ARM_REG_R0,0)
  cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 for at in (0xdd04,0xdbec,0xddc8,0xdcf0):u.hook_add(UC_HOOK_CODE,flash,begin=BASE+at,end=BASE+at)
 u.reg_write(UC_ARM_REG_SP,0x2001fbc0)
 u.emu_start(BASE+0x191,BASE+0x262,count=4000000)
 assert u.reg_read(UC_ARM_REG_PC)==BASE+0x262
 u.mem_write(0x200000bc,bytes([mount]))
 call(u,0x179c4)
 return u,ops
def save(u):
 u.mem_write(0x20000820,b'\x01')
 call(u,0x13edc)
def sector(u):return bytes(u.mem_read(SECTOR,0x4000))
def check():
 for mount in [1,2,3,4,5,7]:
  u,ops=boot(b'\xff'*0x4000,mount)
  pairs=0x1000ffa0
  default=bytes([2,70])*12
  assert u.mem_read(pairs,24)==default
  ops.clear();save(u);assert not ops,ops
  data=bytes(sum(([1+n%2,(100-7*n)] for n in range(12)),[]))
  u.mem_write(pairs,data)
  u.mem_write(0x200009f6,bytes([mount]))
  u.mem_write(0x20000b00,b'\x01')
  u.mem_write(0x1000ff24,b'\x64')
  save(u)
  assert ops[-5:]==[0x800b794,*range(0x800b610,0x800b620,4)],ops
  snap=sector(u)
  u,ops=boot(snap,mount)
  assert u.mem_read(pairs,24)==data
  if mount!=1:
   assert u.mem_read(0x20000b00,1)==b'\x01' and u.mem_read(0x1000ff24,1)==b'\x64'
  save(u);ops.clear()
  for n in range(1,13):
   u.mem_write(pairs+1,bytes([n]));save(u)
  assert len(ops)>0
  u,ops=boot(sector(u),mount)
  assert u.mem_read(pairs+1,1)==b'\x0c'
  call(u,0x90a8)
  assert u.mem_read(pairs,24)==default
  broken=bytearray(snap);broken[0x361c:0x3620]=b'\xff'*4
  u,ops=boot(bytes(broken),mount)
  assert u.mem_read(pairs,24)==default
  print('mount',mount,'cold settings / torn journal / reset OK')
if __name__=='__main__':check()
