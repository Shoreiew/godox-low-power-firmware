from common import *
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
import itertools,hashlib
ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB)
def asm(a,s):
 data=ks.asm(s,B+a)[0]
 assert data
 return bytes(data)
def put(buf,i,v):struct.pack_into('<I',buf,i,v)
def only(buf,s):
 i=buf.index(s)
 assert buf.count(s)==1,(s.hex(),buf.count(s))
 return i
def hook(b,i,t,op='b.w'):
 v=asm(i,f'{op} {B+t:#x}')
 assert len(v)==4
 b[i:i+4]=v
class Bank:
 def __init__(self,m,buf):
  self.m=m;self.b=b=buf
  desc=only(b,struct.pack('<II',5+(152<<10)+(152<<21),69312))
  lo=word(b,desc+8)-B
  assert lo+69312==desc
  self.desc=desc; self.lo=lo
  # This RGB565+A8 picture has only one static use on the lock page.
  assert b.count(struct.pack('<I',B+lo))==1
  assert b.count(struct.pack('<I',B+desc))==1
  ref=next(Path('replay/references/repo/V100').rglob('V100'+m+'*.bin')).read_bytes()
  assert ref[lo:desc+12]==b[lo:desc+12]
  prev=only(b,bytes.fromhex('10b50c46374b9847'))
  slot=only(b,struct.pack('<II',B+prev+1,B+prev+49))
  rows=bytearray(304)
  for y in range(152):
   struct.pack_into('<H',rows,2*y,len(rows))
   i=lo+y*456
   for pix,g in itertools.groupby(bytes(b[j:j+3]) for j in range(i,i+456,3)):
    rows.append(len(list(g)));rows+=pix
  assert len(rows)<37000
  self.start=self.at=lo
  self.store(rows)
  # LVGL CF5 open/read-line. Existing decoder handles all other pictures.
  a=self.at
  self.store(asm(a,f"""
   ldrb r2,[r1,#16]
   cbnz r2, pass_open
   ldr r2,[r1,#4]
   ldr r3,={B+desc:#x}
   cmp r2,r3
   bne pass_open
   movs r0,#0
   str r0,[r1,#24]
   str r0,[r1,#36]
   movs r0,#1
   bx lr
  pass_open:
   b.w {B+prev:#x}
  """))
  read=self.at
  self.store(asm(read,f"""
   ldrb.w ip,[r1,#16]
   cmp.w ip,#0
   bne pass_read
   ldr.w ip,[r1,#4]
   push {{r4,r5,r6,r7}}
   ldr r4,={B+desc:#x}
   cmp ip,r4
   bne fallback
   ldr r6,[sp,#16]
   ldr r7,[sp,#20]
   cmp r3,#152
   bhs fail
   cmp r2,#152
   bhi fail
   rsb r5,r2,#152
   cmp r6,r5
   bhi fail
   cbz r6,done
   ldr r4,[r4,#8]
   ldrh r5,[r4,r3,lsl #1]
   add r4,r5
  run:
   ldr r5,[r4],#4
   uxtb r1,r5
   cmp r2,r1
   blo start
   subs r2,r1
   b run
  start:
   subs r1,r2
   movs r2,#0
   lsrs r0,r5,#8
   lsrs r3,r5,#16
   lsrs r5,#24
  pixel:
   strb r0,[r7],#1
   strb r3,[r7],#1
   strb r5,[r7],#1
   subs r6,#1
   beq done
   subs r1,#1
   bne pixel
   b run
  fail:
   movs r0,#0
   b finish
  done:
   movs r0,#1
  finish:
   pop {{r4,r5,r6,r7}}
   bx lr
  fallback:
   pop {{r4,r5,r6,r7}}
  pass_read:
   b.w {B+prev+48:#x}
  """))
  self.read=read
  put(b,slot,B+a+1);put(b,slot+4,B+read+1)
  self.code=self.at
 def store(self,data):
  p=self.at
  self.at=(p+len(data)+3)&~3
  assert self.at<=self.desc
  self.b[p:p+len(data)]=data
  return p
