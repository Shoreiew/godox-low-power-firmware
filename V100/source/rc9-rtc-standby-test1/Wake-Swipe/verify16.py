from patch16 import *
from unicorn import *
from unicorn.arm_const import *
R=0x20000000
new=sys.argv[2]=='new'
for m,(event,finish,packet,session) in P.items():
 d=next(Path(sys.argv[1]).glob('V100'+m+'_*.bin')).read_bytes()
 print(m,sha256(d).hexdigest())
 service=dict(N=0x158c0,F=0x16268,S=0x1640c,C=0x161b0,O=0x157dc)[m]
 assert struct.unpack_from('<I',d,service+108)[0]==R+0x30
 for event_id,active,valid,off in [(0xb0,1,64,8),(0xb0,0,0,8),(0xb0,0,64,8),(0xb1,1,0,8),(0xb6,1,0,8),(0xb2,1,0,8),(0,1,0,8),(0,1,0,0)]:
  u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
  u.mem_map(B,0x100000);u.mem_write(B,d);u.mem_map(R,0x40000)
  def wr(x,v):u.mem_write(R+x,bytes([v]))
  def rd(x):return u.mem_read(R+x,1)[0]
  wr(0x31,off|2);wr(0x35,0x30);wr(session,active);wr(0x2000,event_id);wr(0x2008,valid)
  u.reg_write(UC_ARM_REG_R0+packet,R+0x2000)
  u.reg_write(UC_ARM_REG_SP,R+0x30000);u.reg_write(UC_ARM_REG_LR,B+0xf0001)
  j=event if event_id else finish
  u.emu_start(B+j+1,B+j+4,count=100)
  assert u.reg_read(UC_ARM_REG_PC)==B+j+4 and u.reg_read(UC_ARM_REG_SP)==R+0x30000
  expected=bool(new and off and (event_id in [0,0xb1,0xb6] or (event_id==0xb0 and not active and valid)))
  assert rd(0x31)==(off|2|(16 if expected else 0)),(m,event_id,rd(0x31))
  u.reg_write(UC_ARM_REG_LR,B+0xf0001)
  u.hook_add(UC_HOOK_CODE,lambda cpu,*_:cpu.emu_stop(),begin=B+0xf0000,end=B+0xf0000)
  u.emu_start(B+service+1,B+service+64,count=140)
  reached=u.reg_read(UC_ARM_REG_PC)==B+service+64
  assert reached==expected and u.reg_read(UC_ARM_REG_PC) in (B+service+64,B+0xf0000)
  print(hex(event_id),active,valid,off,'LCD on call',reached)
