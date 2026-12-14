"""Synthetic X5 meter -> R parser -> native A9 serializer, with SPI replaced."""
from unicorn import *
from unicorn.arm_const import UC_ARM_REG_R0 as R,UC_ARM_REG_SP as SP,UC_ARM_REG_PC as PC,UC_ARM_REG_LR as LR
from pathlib import Path
from integrate import ram,loc,BASE
from struct import pack
def board(path):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 for a,n in [(0x8000000,0x120000),(0x20000000,0x30000),(0x10000000,0x10000),(0x40000000,0x30000),(0xe000e000,4096)]:u.mem_map(a,n)
 u.mem_write(BASE,Path(path).read_bytes())
 return u
def run(u,start,*args,end=0x8001000):
 u.reg_write(SP,0x2001f000);u.reg_write(LR,end|1)
 for i,v in enumerate(args):u.reg_write(R+i,v)
 try:
    u.emu_start(start|1,end,count=65000)
    assert u.reg_read(PC)==end
 except Exception:
    print('pc/lr',hex(u.reg_read(PC)),hex(u.reg_read(LR)))
    raise
 return u.reg_read(R)
def w(u,p,v,n=1):u.mem_write(p,int(v).to_bytes(n,'little'))
def r(u,p,n=1):return int.from_bytes(u.mem_read(p,n),'little')
def send(ver='v5',mount=2,h=0,fec=0,tx=0,val=32,live=None,test=False,manual=None):
 ref=ver=='ref'
 addr=lambda a:a if ref else BASE+loc(a-BASE)
 u=live or board('upstream/iT32/iT32_V1.18.bin' if ref else 'engineering/'+ver+'/iT32R_V1.02.bin')
 spi=[]
 def stub(cpu,pc,*_):
    if pc==addr(0x803e484):spi.append(cpu.reg_read(R)&255)
    cpu.reg_write(PC,cpu.reg_read(LR))
 hooks=[]
 for a in [0x803e484,0x8022454,0x803e508,0x803d982,0x8036c28,0x8022430]:
    a=addr(a)
    hooks.append(u.hook_add(UC_HOOK_CODE,stub,begin=a,end=a))
 off=int(mount!=1)
 for a,v in [(0x200000bc,mount),(0x200009f6,mount),(0x20000828,3),(0x200000cf,1),(0x200000c9,off),((0x40003808 if ref else 0x40013008),2),(0x20000be3,1)]:
    w(u,a if ref else ram(a),v)
 if live is None:
    w(u,(0x20000b26 if ref else 0x20000b28)+off,fec&255)
    w(u,0x1000ffc0+6*off+3,128)
 if ref:w(u,0x1000fa56,tx)
 else:w(u,0x1000fc00,tx*2)
 w(u,0x20001638 if ref else ram(0x20001638),0x40003800 if ref else 0x40013000,4)
 payload=[h,0,val,val,val,val,0]
 u.ctl_remove_cache(0x08000000,0x08120000)
 if test:
    for a,v in [(0x200000a4,4),(0x20000b44,1),(0x20000b77,1),(0x20000af9,1)]:
        w(u,a if ref else ram(a),v)
    w(u,0x1000ff84,165)
    u.mem_write(0x1000ffa0,bytes([2,70])*12)
    u.mem_write((0x20000afa if ref else 0x20000afc)+off,bytes([int(manual!=None),2,2,2]))
    if manual!=None:w(u,0x1000ff20+off,manual)
    run(u,addr(0x8030400))
 else:
    for b in (0xb6,*payload,(0xb7+sum(payload))&255):run(u,addr(0x80289b8),b)
 for a in hooks:u.hook_del(a)
 data=bytes(spi)
 assert not test or data.endswith(bytes.fromhex("7fd509353b"))
 return [data[i+1:i+5] for i in range(len(data)-6) if data[i]==127 and data[i+1] in (169,213) and data[i+5:i+7]==b'\x35\x3b']
if __name__=='__main__':
 # TEST has a separate two-byte trigger. The helper checks it before returning A9s.
 frames=[send('v5/X5',tx=1,fec=f,test=True) for f in [6,0,-6]]
 assert frames[0]==frames[1]==frames[2] and not any(x[2] in [185,229] for x in frames[0])
 assert bytes.fromhex('a90ab100') in frames[0]
 print('TEST TTL -1, 0, +1: same A9s + D5 09, no A B9/E5')
 for power in (40,60):
    assert bytes((169,10,188,power)) in send('v5/X5',tx=1,test=True,manual=power)
 print('TEST M: A BC follows manual 40 / 60')
 for f in [6,0,-6]:
    x=send('v5/X5',tx=1,fec=f)
    assert x==send('ref',tx=1,fec=f)
    print('Nikon simulated B6, EV',-f//6,'A B9/E5',[(p[2],p[3]) for p in x if p[1]==10])
