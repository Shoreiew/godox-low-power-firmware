import lcd
import sys
lcd.old=sys.argv[1] if len(sys.argv)>1 else "base.bin"
from cross import gr
from lcd import *
R=UC_ARM_REG_R0
PC=UC_ARM_REG_PC
LR=UC_ARM_REG_LR
def r(u,p):return u.mem_read(p,1)[0]
def w(u,p,v):u.mem_write(p,bytes([v]))
def receiver(local):
 b=LCD(True,3);u=b.u
 b.scene(0)
 for a,v in [(0x20000af9,0),(0x20000828,4),(0x20000b2c,local%256),(0x2000082a,10),(0x20000843,1),(0x1000fa4c,1),(0x200000a4,4),(0x20000b87,2),(0x1000ff48,117)]:
    w(u,a,v)
 b.scene(2);b.capture('before'+str(local))
 q=[]
 def stub(cpu,pc,*_):
    if pc==0x803e3f8:cpu.reg_write(R,q.pop(0))
    cpu.reg_write(PC,cpu.reg_read(LR))
 for a in [0x803e508,0x803e484,0x803e3f8,0x8018824,0x8036c28,0x803e3c4,0x8018874,0x802a1d4,0x803d982]:
    u.hook_add(UC_HOOK_CODE,stub,begin=a,end=a)
 u.ctl_remove_cache(0x08000000,0x08120000)
 def feed(pkt):
    q[:]=pkt
    b.call(0x8022e94)
    assert not q

 b.set(0x20000b3b,0)
 u.mem_write(0x20000b42,pack('<H',495))
 b.set(0x20000b44,1)
 b.set(0x20000b03,0)
 feed(bytes.fromhex('a90ab100'));feed(bytes.fromhex('a90ae6b2'))
 b.settle(2);b.capture('display'+str(local))
 assert r(u,0x1000fa28) and r(u,0x1000fa29)==238
 for packet in gr(3,1,0,48):feed(packet)
 assert r(u,0x1000fa28) and r(u,0x1000fa29)==238
 b.call(0x8030ec4)
 print('RESULT raw local,display,brand,energy,index,timer',r(u,0x20000b2c),r(u,0x1000fa29),r(u,0x20000b87),r(u,0x1000ff48),r(u,0x20000b88),b.read(0x20000b5c,2))
 assert r(u,0x20000b2c)==local%256
 timer=b.read(0x20000b5c,2)
 if lcd.old!='base.bin':
    assert timer==52
    w(u,0x20000829,r(u,0x20000829)^1)
    b.settle(3)
    assert not r(u,0x1000fa28)
    b.call(0x8030ec4)
    restored=b.read(0x20000b5c,2)
    print('after CH change raw, timer',local,restored)
    assert restored=={8:36,0:52,248:85}[local]
    assert r(u,0x20000b2c)==local
for local in [8,0,248]:receiver(local)
