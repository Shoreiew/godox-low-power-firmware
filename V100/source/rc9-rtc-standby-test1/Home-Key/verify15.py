from patch15 import *
from unicorn import *
from unicorn.arm_const import *
import json
for m,(r,k,pc,role) in P.items():
 d=next(Path(sys.argv[1]).glob('V100'+m+'_*.bin')).read_bytes()
 digest=sha256(d).hexdigest()
 if sys.argv[2]=='old':
  assert digest in (D/'inputs.txt').read_text()
 else:assert digest in (D/'DIFF.json').read_text()
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 u.mem_map(B,0x100000);u.mem_write(B,d)
 u.mem_map(0x20000000,0x40000);u.mem_map(0x10000000,0x10000)
 scene,req=[struct.unpack_from('<I',d,k+i)[0] for i in (0x98,0xa4)]
 u.mem_write(scene,b'\x01')
 u.mem_write(scene+0x61,struct.pack('<I',0x10001000))
 u.mem_write(0x20000000+role,b'\x03')
 u.mem_write(req,b'\x01')
 u.mem_write(0x20030004,struct.pack('<I',B+r-15))
 u.reg_write(UC_ARM_REG_SP,0x20030000);u.reg_write(UC_ARM_REG_LR,B+0xf0001)
 u.reg_write(UC_ARM_REG_R4,scene)
 u.emu_start(B+r+1,B+0xf0000,count=300)
 assert u.reg_read(UC_ARM_REG_PC)==B+0xf0000
 actual=u.mem_read(req,1)[0]
 print(m,digest,'Gr request',actual)
 assert actual==(1 if sys.argv[2]=='old' else 5)
