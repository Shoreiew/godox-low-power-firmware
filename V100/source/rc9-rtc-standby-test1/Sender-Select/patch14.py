from pathlib import Path
from hashlib import sha256
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
import struct,sys,json
B=0x8008000
D=Path(__file__).resolve().parent
# image offsets, individually matched to the five Test1 inputs
# camera, page write, role cleanup, ui, request, role, local_TEST, free start/end
P={
'N':(0x7504,0x7572,0x7704,0x5af,0x3a8,0x34c,0x54a,0x96cfc,0x96ea8),
'F':(0x80e8,0x816c,0x8322,0x59f,0x398,0x33c,0x53c,0x8ab00,0x8ac00),
'O':(0x767c,0x76ea,0x78a6,0x5eb,0x3e8,0x38c,0x586,0x8ab00,0x8ac00),
'S':(0x80f0,0x815e,0x8318,0x5ef,0x3e8,0x38c,0x58c,0x8ab00,0x8ac00),
'C':(0x75e8,0x7664,0x77fa,0x5eb,0x3eb,0x38c,0x58b,0x8ab00,0x8ac00)}
# Local preflash readiness branch and local main M-enable test.
# Canon has no M selection. Preserve radio work before these branches.
G={'N':(0x2b2e,0x2b32,0x2c18,0x2ce4,0x2ce8,0x2d2c,'ldrb r0,[r4]',0,0x514),
'F':(0x30ae,0x30b2,0x31a8,0x3250,0x3258,0x3296,'',12,0x504),
'O':(0x2be6,0x2bea,0x2ce0,0x2d8c,0x2d90,0x2dca,'',1,0x54e),
'S':(0x3164,0x317e,0x3572,0x35e2,0x35e6,0x3614,'',7,0x556)}
def digest(d):return sha256(d).hexdigest()
def word(d,x):return struct.unpack_from('<I',d,x)[0]
def build(m,d):
 h,name=next(x.split() for x in (D/'inputs.txt').read_text().splitlines() if 'V100'+m+'_' in x)
 assert digest(d)==h
 c,p,t,ui,req,role,local,base,end=P[m]
 R=0x20000000
 a=bytearray(d);ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB)
 def asm(x,s):return bytes(ks.asm(s,x)[0])
 # Four remapped builds use the proven unused tail of the row decoder.
 if m!='N':
  lo={'F':0x7e3e8,'C':0x7e3fc,'S':0x7e378,'O':0x7d6a4}[m]
  assert lo+69312-18392<=base and end<=lo+69312 and word(d,lo+69312+8)==B+lo
 else: assert d[base:end]==b'\xff'*(end-base)
 assert word(d,((t+4)&~3)+d[t]*4)==R+role
 # Keep native mode restrictions. Skip unavailable RX by using the
 # existing shoe transition (also updates the focus and return page).
 cycle=dict(N=0x77674,F=0x972f4,O=0x965b0,C=0x97204,S=0x97284)[m]
 j=cycle+0x28
 assert d[j:j+2]==asm(j,f'cbnz r0,#{cycle+0x4a}')
 assert d[cycle+62:cycle+66]==asm(cycle+62,'movs r4,#0;movs r0,#0')
 a[j:j+2]=asm(j,f'cbnz r0,#{cycle+62}')
 at=base
 def block(s):
  nonlocal at
  addr=at
  b=asm(at,s+'\n.ltorg')
  at+=len(b)
  assert at<=end,(m,at-base,end-base)
  a[addr:at]=b
  return addr
 def hook(x,dest):
  b=asm(x,f'b.w #{dest}')
  assert len(b)==4
  a[x:x+4]=b
 # Preserve pending menu and sender role. Keep all downstream camera settings.
 resume=p+(8 if m=='C' else 12)
 assert d[p:p+2]==asm(p,'cmp r0,#2')
 hook(p,block(f"""
 push {{r1,r2}}
 ldr r2,={R+req}
 ldrb r1,[r2]
 cmp r1,#5
 beq keep
 ldr r1,={R+role}
 ldrb r1,[r1]
 cmp r1,#3
 beq keep
 cmp r0,#2
 it ne
 strbne r0,[r2]
 keep:
 pop {{r1,r2}}
 b.w #{resume}
 """))
 if m=='C':
  hook(t+2,block(f"""
  ldrb r1,[r0]
  cmp r1,#3
  beq done
  cmp r1,#0
  b.w #{t+6}
  done: b.w #0x780a
  """))
  hook(0x7820,block(f"""
  ldr r0,={R+role}
  ldrb r0,[r0]
  cmp r0,#3
  beq done
  ldrb.w r0,[lr]
  cmp r0,#5
  beq done
  b.w #0x7824
  done: b.w #0x782e
  """))
 else:
  # Both late clear paths share this store. r0 points at role or request.
  z=t+50
  assert d[z:z+4]==asm(z,'strb.w r8,[r0]')
  hook(z,block(f"""
  ldr r1,={R+role}
  ldrb r1,[r1]
  cmp r1,#3
  beq done
  ldrb r1,[r0]
  cmp r1,#5
  beq done
  strb.w r8,[r0]
  b.w #{z+4}
  done: b.w #{z+8}
  """))
  pre,yes,no,main,cont,skip,load,reg,en=G[m]
  # No heap dereference from IRQ. Selection uses existing TEST exclusion.
  # Return with Z set only in sender drawer while local is excluded.
  helper=block(f"""
  push {{r0}}
  ldr r0,={R+ui}
  ldrb r0,[r0]
  cmp r0,#5
  bne done
  ldr r0,={R+role}
  ldrb r0,[r0]
  cmp r0,#3
  bne done
  ldr r0,={R+local}
  ldrb r0,[r0]
  cmp r0,#1
  done: pop {{r0}}
  bx lr
  """)
  assert d[pre:pre+2]==asm(pre,'cmp r0,#1')
  hook(pre,block(f"""
  cmp r0,#1
  bne skip
  push {{r1,lr}}
  bl #{helper}
  pop.w {{r1,lr}}
  beq skip
  b.w #{yes}
  skip: b.w #{no}
  """))
  if not load:load=f'ldr r{reg},={R+en}\n ldrb r{reg},[r{reg}]'
  hook(main,block(f"""
  push {{r1,lr}}
  bl #{helper}
  pop.w {{r1,lr}}
  beq bypass
  {load}
  cmp r{reg},#0
  beq bypass
  b.w #{cont}
  bypass: b.w #{skip}
  """))
 return bytes(a),at-base
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:3]);dst.mkdir(exist_ok=True,parents=True)
 for m in P:
  p=next(src.glob('V100'+m+'_*.bin'))
  data,size=build(m,p.read_bytes())
  print(p.name,size,digest(data))
  (dst/p.name).write_bytes(data)
