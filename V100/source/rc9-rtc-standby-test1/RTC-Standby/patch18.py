from pathlib import Path
from hashlib import sha256
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
from struct import unpack_from
import sys
D=Path(__file__).resolve().parent
P={name[4]:(name,h) for h,name in (l.split() for l in (D/'inputs.txt').read_text().splitlines())}
sites={'S':(0x5cc8,0x5f5a,0x97b8c),'F':(0x5884,0x5b10,0x97bfc),'O':(0x5338,0x55c4,0x96eb8)}
def word(d,j):return unpack_from('<I',d,j)[0]
def branch(d,j):
 i=next(Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(d[j:j+4],j))
 return int(i.op_str[1:],0)
def build(m,d):
 assert sha256(d).hexdigest()==P[m][1]
 if m not in sites:return d,0
 x,y,retry=sites[m]
 state=word(d,word(d,0xe4)-0x8008001+48)
 assert d[retry+4:retry+16]==bytes.fromhex('3078022804d0032808bf3470')
 assert d[x:x+6].hex()=='1cbf19480570'
 assert d[y:y+8].hex()==('1cbf294880f80090' if m=='S' else '1cbf284880f80080')
 # Inside the verified unused tail of the compressed 152x152 resource.
 addr=0x8ad80
 lo={'F':0x7e3e8,'O':0x7d6a4,'S':0x7e378}[m]
 assert word(d,lo+69312+8)==0x8008000+lo and lo+69312-18392<addr<lo+69312-64
 ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB)
 def asm(pc,s):return bytes(ks.asm(s,pc)[0])
 # Reuse existing non-counting retry 2. Do not overwrite a pending
 # RTC alarm (1) or an accepted touch wake (3), even in a nested IRQ.
 code=asm(addr,f"""
 .byte 0xef,0xf3,0x10,0x82
 cpsid i
 ldr r0,={state}
 ldrb r1,[r0]
 cbnz r1,done
 movs r1,#2
 strb r1,[r0]
 done:
 .byte 0x82,0xf3,0x10,0x88
 bx lr
 .ltorg
 """)
 assert len(code)<=64
 a=bytearray(d);a[addr:addr+len(code)]=code
 for j,size in ((x,6),(y,8)):
  assert word(d,((j+6)&~3)+4*d[j+2])==state
  assert d[j-2:j]==b'\x00\x28'
  patch=asm(j,f'beq #{j+size};bl #{addr}'+(';nop' if size==8 else ''))
  assert len(patch)==size
  a[j:j+size]=patch
  assert branch(a,j)==j+size and branch(a,j+2)==addr
 return bytes(a),len(code)
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:3]);dst.mkdir(parents=True,exist_ok=True)
 for m in sys.argv[3] if len(sys.argv)>3 else 'SFOCN':
  name=P[m][0];a,n=build(m,(src/name).read_bytes())
  (dst/name).write_bytes(a)
  print(name,n,sha256(a).hexdigest())
