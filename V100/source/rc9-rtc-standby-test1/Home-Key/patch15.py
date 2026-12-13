from pathlib import Path
import sys,struct
from hashlib import sha256
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
D=Path(__file__).resolve().parent
B=0x8008000
# Existing foreground router, native key, single-release call, role byte
P={'N':(0x9644c,0x9d2c,0x8270,0x34c),'C':(0x96f54,0x9da0,0x8500,0x38c),
'F':(0x96f40,0xab84,0x906c,0x33c),'S':(0x96ed0,0xa914,0x9064,0x38c),'O':(0x961fc,0x9c80,0x8418,0x38c)}
def build(m,d):
 h,name=next(x.split() for x in (D/'inputs.txt').read_text().splitlines() if 'V100'+m+'_' in x)
 assert sha256(d).hexdigest()==h
 r,k,pc,role=P[m]
 ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB);md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
 def asm(x,s):return bytes(ks.asm(s,x)[0])
 def target(x):return int(next(md.disasm(d[x:x+4],x)).op_str[1:],0)
 assert d[r:r+10].hex()=='0198aff2140101318842' and d[r+14:r+18].hex()=='20780128'
 assert target(pc)==target(pc+350)
 old=target(r+10)
 req=struct.unpack_from('<I',d,k+0xa4)[0]
 a=bytearray(d)
 # Unused tail after Sender-Select-Test1. No heap or persistent state.
 site=0x96dc0 if m=='N' else 0x8ac00
 if m=='N':assert d[site:site+160]==b'\xff'*160
 code=asm(site,f"""
 beq master
 ldr r1,={B+pc+5}
 cmp r0,r1
 beq key
 addw r1,r1,#350
 cmp r0,r1
 bne other
 key:
 ldrb r0,[r4]
 cmp r0,#3
 blo other
 cmp r0,#8
 bhi other
 ldr r1,={0x20000000+role}
 ldrb r1,[r1]
 cmp r1,#4
 ite eq
 moveq r1,#2
 movne r1,#0
 b post
 master:
 ldrb r0,[r4]
 cmp r0,#1
 bne submenu
 ldr r1,[r4,#0x61]
 cbz r1,done
 ldr r1,[r1,#16]
 lsrs r1,#25
 cmp r1,#45
 beq zoom
 movs r1,#5
 post:
 ldr r0,={req}
 strb r1,[r0]
 done:
 movs r0,#1
 bx lr
 other: b.w #{old}
 submenu: b.w #{r+18}
 zoom: b.w #{target(r+18)}
 .ltorg
 """)
 assert len(code)<=160
 destinations={int(i.op_str[1:],0) for i in md.disasm(code,site) if i.mnemonic=='b.w'}
 assert destinations=={old,r+18,target(r+18)},destinations
 a[site:site+len(code)]=code
 a[r+10:r+14]=asm(r+10,f'b.w #{site}')
 return bytes(a),len(code)
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:3]);dst.mkdir(exist_ok=True,parents=True)
 for m in P:
  p=next(src.glob('V100'+m+'_*.bin'))
  data,size=build(m,p.read_bytes())
  print(p.name,size,sha256(data).hexdigest())
  (dst/p.name).write_bytes(data)
