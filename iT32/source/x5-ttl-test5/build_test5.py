from pathlib import Path
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
import hashlib,sys
PIN='32f3b4cdec5da7b8452184225af8704cdb73f82032537ac2f4cfb6380422273c'
BASE=0x0800c000
# Auto receiver, post group filter. B9 carries the exact native sample.
# E5 is quantized and can saturate. Consume the header on B9 to keep
# that sample intact. Only invert E5 when B9 was lost within this burst.
RX="""
 push {r0-r6,lr}
 ldr r4,=0x20000b87
 ldrb r4,[r4]
 cmp r4,#3
 beq sony
 cmp r4,#4
 beq om
 cmp r4,#5
 beq fuji
 cmp r4,#7
 beq leica
 b legacy
sony:
 movs r5,#32
 movs r6,#17
 b check
om:
 movs r5,#80
 movs r6,#10
 b check
fuji:
 movs r5,#64
 movs r6,#11
 b check
leica:
 movs r5,#96
 movs r6,#10
check:
 ldr r3,=0x1000fa53
 cmp r1,#0xc0
 beq clear
 cmp r1,#0xb3
 beq clear
 cmp r1,#0xb4
 beq clear
 cmp r0,#0x50
 beq legacy
 cmp r1,#0xb9
 beq clear
 cmp r1,#0xe5
 beq energy
 b legacy
clear:
 movs r0,#0
 strb r0,[r3]
legacy:
 pop.w {r0-r6,lr}
 b.w #0x08095e84
energy:
 ldrb r0,[r3]
 movs r1,#0
 strb r1,[r3]
 bic r1,r0,#1
 cmp r1,r5
 bne ignore
 ldr r1,=0x20000af9
 ldrb r1,[r1]
 tst r1,#3
 bne ignore
 cmp r2,#255
 beq ignore
 cmp r4,#3
 beq decode
 ubfx r1,r1,#4,#1
 and r0,r0,#1
 cmp r1,r0
 bne ignore
 cbz r1,decode
 cmp r4,#4
 it eq
 moveq r6,#9
 cmp r4,#5
 it eq
 moveq r6,#2
 cmp r4,#7
 it eq
 moveq r6,#5
decode:
 subs r2,#112
 add.w r2,r2,r2,lsl #2
 adds r2,#2
 asrs r2,r2,#2
 adds r2,r6
 cmp r2,#255
 bhi ignore
 str r2,[sp,#8]
 pop.w {r0-r6,lr}
 movs r1,#0xb9
 b.w #0x08095558
ignore:
 pop.w {r0-r6,lr}
 b.w #0x08026f04
 .ltorg
"""
# Never overwrite local FEC. Zero the operand only while the matching
# E6 display is active or a validated E6 awaits its first LVGL poll.
FEC="""
 ldrb r1,[r5]
 ldrb r0,[r0]
 push {r3-r6}
 ldr r3,=0x1000fa24
 ldrb r4,[r3,#40]
 cmp r4,#1
 bne done
 ldr r4,=0x20000af9
 ldrb r4,[r4]
 tst r4,#3
 bne done
 ldr r4,=0x20000828
 ldr r4,[r4]
 uxtb r5,r4
 cmp r5,#4
 bne done
 ldrb r5,[r3,#8]
 cbz r5,active
 ldr r5,[r3]
 eors r5,r4
 lsrs r5,r5,#8
 bne done
 b neutral
active:
 ldrb r5,[r3,#4]
 cbz r5,done
 ldr r5,[r3,#12]
 cmp r5,r4
 bne done
 ldrb r5,[r3,#6]
 cmp r5,r0
 bne done
neutral:
 movs r0,#0
done:
 pop {r3-r6}
 cmp r2,#1
 b.w #0x08025eaa
 .ltorg
"""
def build(raw):
 if hashlib.sha256(raw).hexdigest()!=PIN: raise ValueError('Requires ordinary iT32 Test4')
 ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB)
 image=bytearray(raw)
 for site,old,addr,limit,asm in [(0x8096928,'fff7acba',0x80871cc,516,RX),(0x8025ea4,'2978012a0078',0x808f5d8,252,FEC)]:
  code=bytes(ks.asm(asm,addr)[0])
  hook=bytes(ks.asm('b.w #'+hex(addr)+('; nop' if len(old)==12 else ''),site)[0])
  if len(code)>limit or len(hook)*2!=len(old):raise ValueError('size')
  if any(addr<=int.from_bytes(raw[j:j+4],'little')<addr+len(code) for j in range(0,0xa0000,2)):raise ValueError(hex(addr))
  for a,before,after in [(site,bytes.fromhex(old),hook),(addr,bytes([255])*len(code),code)]:
   i=a-BASE
   if image[i:i+len(before)]!=before:raise ValueError(hex(a))
   image[i:i+len(before)]=after
 if image[0xa0000:]!=raw[0xa0000:]:raise ValueError('X5')
 image[0xe1000:0xe1010]=hashlib.md5(image[:0xe1000]).digest()
 return bytes(image)
if __name__=='__main__':
 out=Path(sys.argv[2]);b=build(Path(sys.argv[1]).read_bytes())
 if out.exists() and out.read_bytes()!=b:raise FileExistsError(out)
 out.write_bytes(b);print(hashlib.sha256(b).hexdigest())
