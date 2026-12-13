from patch14 import *
from unicorn import *
from unicorn.arm_const import *
isnew=sys.argv[2]=='new'
a=next(Path(sys.argv[1]).glob('V100N_*.bin')).read_bytes()
for local,en in [(0,1),(1,1),(1,0)]:
 for ready in (1,0):
  u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
  for base,size in [(B,0x100000),(0x20000000,0x40000),(0x40020000,0x2000)]:u.mem_map(base,size)
  u.mem_write(B,a)
  for addr,v in [(0x5af,5),(0x34c,3),(0x54a,local),(0x514,en),(0x51c,ready),(0x4be,1),(0x3dc+10,2),(0x1001,9)]:u.mem_write(0x20000000+addr,bytes([v]))
  u.reg_write(UC_ARM_REG_R6,0x200003dc);u.reg_write(UC_ARM_REG_R9,0x20001000);u.reg_write(UC_ARM_REG_R8,1)
  u.emu_start(B+0x10a91,B+0x10868,count=15)
  assert u.mem_read(0x200003f9,1)[0]==1
  u.reg_write(UC_ARM_REG_SP,0x20030000);u.reg_write(UC_ARM_REG_LR,B+0x50001)
  seen=[]
  def hook(cpu,pc,size,d):
   if pc-B in (0x2b20,0x2b5c,0x2c18):seen.append(hex(pc-B))
   if pc-B in (0x2b5c,0x2c18):cpu.emu_stop()
  u.hook_add(UC_HOOK_CODE,hook)
  u.emu_start(B+0x61d5,B+0x50000,count=150)
  print('local_block',local,'M_enable',en,'ready',ready,seen)
  assert seen==['0x2b20','0x2b5c' if ready and not (isnew and local) else '0x2c18']
