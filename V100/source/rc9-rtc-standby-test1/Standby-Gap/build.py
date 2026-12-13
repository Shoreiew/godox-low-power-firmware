from pathlib import Path
import hashlib,sys,struct
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_MODE_MCLASS
from unicorn.arm_const import UC_ARM_REG_LR,UC_ARM_REG_SP,UC_ARM_REG_PC
D=Path(__file__).resolve().parent
src,dest=map(Path,sys.argv[1:3])
dest.mkdir(exist_ok=True,parents=True)
sig=bytes.fromhex('022808bf782004d0032808bfb42000d05a20b7f800c000ebc0080cf1010c1ffa8cfc08eb0010a7f800c0bceb400f')
def test(data,x,levels):
 B=0x8008000
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 u.mem_map(B,0x100000)
 u.mem_write(B,data)
 R=0x20000000
 u.mem_map(R,0x10000)
 en,settings,lock,display,flags,stage,aux,idle,_,_,_,role,_,sleep=struct.unpack_from('<14I',data,x+0x7c)
 def put(p,v,n=1):u.mem_write(p,v.to_bytes(n,'little'))
 def read(p,n=1):return int.from_bytes(u.mem_read(p,n),'little')
 def tick():
  u.reg_write(UC_ARM_REG_SP,R+0xf000)
  u.reg_write(UC_ARM_REG_LR,B+1)
  u.emu_start(B+x-292+1,B,count=300)
  assert u.reg_read(UC_ARM_REG_PC)==B
 def init(k,mode=0):
  u.mem_write(R,bytes(0x8000))
  put(en,4);put(settings+14,k);put(role,mode)
 for k,sec in enumerate(levels):
  off=(1,2,4,6)[k]*1500
  init(k)
  put(display,off-2,4);tick();assert read(flags+4)==0
  tick();assert read(flags+4)==1
  init(k)
  put(idle,sec*50-2,2);tick();assert read(stage)==0 and read(idle,2)==sec*50-1
  tick();assert read(stage)==1 and read(sleep)==0
  put(flags+6,248,2);tick();assert read(sleep)==0
  tick();assert read(sleep)==1
  for mode in (2,4):
   init(k,mode);put(idle,sec*50-1,2);tick();assert read(stage)==0 and read(idle,2)==0
  init(k);put(settings+data[x-126],1);put(idle,sec*50-1,2);tick();assert read(stage)==0 and read(idle,2)==0
  init(k);put(0x20000055,1);put(flags+10,2999,2);put(flags+1,29);tick();assert read(flags+2)==1
def sha(b):return hashlib.sha256(b).hexdigest()
for m in sys.argv[3]:
 h,name=next(l.split() for l in (D/'inputs.txt').read_text().splitlines() if 'V100'+m+'_' in l)
 d=(src/name).read_bytes()
 assert sha(d)==h and d.count(sig)==1
 x=d.index(sig)
 assert d[x-292:x-264]==bytes.fromhex('2de9f001dff8988198f8000010f0040f04bfbde8f0017047624ca07b')
 test(d,x,[90,90,120,180])
 a=bytearray(d)
 a[x+4],a[x+12],a[x+16]=180,240,120
 test(bytes(a),x,[120,120,180,240])
 assert sum(i!=j for i,j in zip(d,a))==3
 print(name,hex(x),sha(a),flush=True)
 (dest/name).write_bytes(a)
