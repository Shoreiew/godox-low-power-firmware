from pathlib import Path
import sys,struct
from hashlib import sha256
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
D=Path(__file__).resolve().parent
B=0x8008000

# protocol idle reset call, post-sync location, packet register, session indicator
P={'N':(0x1097e,0x5232,9,0x4be),'F':(0x115a4,0x5850,5,0x4ae),'S':(0x116ce,0x5c94,8,0x4fe),'O':(0x10a74,0x5304,5,0x4f8),'C':(0x1136c,0x528a,5,0x4fd)}
def build(m,d):
 h,name=next(x.split() for x in (D/'inputs.txt').read_text().splitlines() if 'V100'+m+'_' in x)
 assert sha256(d).hexdigest()==h

 event,finish,packet,session=P[m]
 site=0x96e20 if m=='N' else 0x8ad00
 ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB);md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
 def asm(x,s):return bytes(ks.asm(s,x)[0])
 def target(x):return int(next(md.disasm(d[x:x+4],x)).op_str[1:],0)
 reset=target(event)
 assert d[reset:reset+6].hex()=='084900200c4a'
 # A B0 parameter poll is not evidence of a half-press. Only add the
 # inactive -> active edge. Leave OEM changed-parameter processing intact.
 # Use one native backlight request bit, without calling LVGL from IRQ.
 tail=struct.unpack_from('<I',d,((finish+4)&~3)+4*d[finish])[0]
 assert d[finish:finish+4]==bytes([d[finish]])+(bytes.fromhex('490120') if m in 'NC' else bytes.fromhex('480570'))
 replay=f'ldr r1,={tail}; movs r0,#1' if m in 'NC' else f'ldr r0,={tail}; strb r5,[r0]'
 code=asm(site,f'''
 push {{r3,lr}}
 ldrb r0,[r{packet}]
 cmp r0,#0xb1
 beq active
 cmp r0,#0xb6
 beq active
 cmp r0,#0xb0
 bne usual
 ldrb r0,[r{packet},#8]
 tst r0,#0x40
 beq usual
 ldr r0,={0x20000000+session}
 ldrb r0,[r0]
 cbnz r0,usual
 active:
 bl light
 usual:
 pop.w {{r3,lr}}
 b.w #{reset}
 light:
 ldr r0,=0x20000031
 ldrb r1,[r0]
 tst r1,#8
 beq done
 orr r1,r1,#16
 strb r1,[r0]
 ldrb r1,[r0,#4]
 bic r1,r1,#48
 strb r1,[r0,#4]
 done: bx lr
 sync:
 push {{r0-r3,r12,lr}}
 bl light
 bl #{reset}
 pop.w {{r0-r3,r12,lr}}
 {replay}
 b.w #{finish+4}
 .ltorg
 ''')
 assert len(code)<=136
 if m=='N':assert d[site:site+len(code)]==b'\xff'*len(code)
 sync=site+code.index(asm(0,'push.w {r0-r3,r12,lr}'))
 a=bytearray(d);a[site:site+len(code)]=code
 a[event:event+4]=asm(event,f'bl #{site}')
 a[finish:finish+4]=asm(finish,f'b.w #{sync}')
 # Only the fast master transitions (126/127). Keep OEM 300/800.
 sig=bytes.fromhex('99bf412150224ff496714ff44872a86f0160686f0260bde8f88f')
 assert d.count(sig)==1
 off=d.index(sig)
 a[off+2]=50
 a[off+4]=60
 # Match N's successful 48 px horizontal swipe, keep direction and edge guards.
 if m!='N':
  pos={'F':0x7c63e,'S':0x7c5ce,'O':0x7b8fa,'C':0x7c652}[m]
  assert d[pos:pos+2]==b'\x31\x29' and d[pos+12:pos+14]==b'\x1f\x28'
  a[pos]=48
 return bytes(a),len(code)
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:3]);dst.mkdir(exist_ok=True,parents=True)
 for m in P:
  p=next(src.glob('V100'+m+'_*.bin'))
  data,size=build(m,p.read_bytes())
  print(p.name,size,sha256(data).hexdigest())
  (dst/p.name).write_bytes(data)
