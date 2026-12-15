from start import *
def snap(tag): b.capture(tag)
def press(n):
 for pin in [0x2002]*n+[0x7002]:
  u.mem_write(0x40020810,pin.to_bytes(4,'little'));b.poll(0)
snap('initial')
b.tap(33,95);snap('enabled')
press(6);snap('focus')
b.poll(1);snap('lower')
b.drag(301,150,150,151);snap('drag')
b.tap(98,47);b.poll(-1);snap("num");b.tap(280,20)
b.drag(31,140,31,103);snap('next')
b.tap(32,99);b.tap(181,46);b.poll(-1);snap("rate");b.tap(281,20)

def flash(b):
 writes=[]
 def simulate(cpu,pc,*args):
    if pc==BASE+0xddbc:
        a,ptr,v=[cpu.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
        assert a==2 and 0x800b000<=ptr<0x800b5e0 and b.read(ptr,4)==0xffffffff
        cpu.mem_write(ptr,pack('<I',v));writes.append(ptr)
    cpu.reg_write(UC_ARM_REG_R0,0)
    cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 for at in (0xddbc,0xde80,0xdda8):b.u.hook_add(UC_HOOK_CODE,simulate,begin=BASE+at,end=BASE+at)
 b.u.ctl_remove_cache(0x08000000,0x08120000)
 return writes

writes=flash(b)
b.tap(266,50);b.poll(-1);b.poll(-1);b.poll(-1);b.poll(-1);press(1)
b.drag(155,2,155,160);snap('drawer')
b.tap(69,120);snap('slots')
b.tap(217,88);snap('save')
b.tap(237,137);snap('saved')
print(len(writes),list(u.mem_read(0x1000fde0,40)))
import json
assert len(writes)==25
syms=dict(preset_fields=0x8094000,preset_save=0x8094004,preset_apply=0x8094008)
def call(name,*args):return b.call(syms[name],*args,raw=True)
expect=u.mem_read(0x1000f6c0,51)
sector=bytes(u.mem_read(0x8008000,0x4000))
b=LCD(True,3,sector);u=b.u;b.init()
assert call('preset_fields',0)==3
assert b.read(0x20000af9)&3!=2
flash(b)
assert call('preset_save',1,3)==0
b.drag(155,2,155,160);b.tap(67,120);snap('reload')
b.tap(215,51);snap('recall')
assert b.read(0x20000af9)&3==2 and u.mem_read(0x1000f6c0,51)==expect
b.tap(287,15);b.call(0x8053d5a,0,raw=True)
for swipe in range(3):
 if not b.read(0x20000db4):break
 b.drag(155,153,155,2);b.settle(6)
b.settle(5);snap('cold')
assert not b.read(0x20000db4)
print('Cold PASS',b.minfree)

assert call('preset_apply',1)==0
assert b.read(0x20000af9)&3==0
b.call(0x8053d5a,0);b.settle(5);snap('returned')
assert call('preset_apply',0)==0
b.settle(5)
assert b.read(0x20000af9)&3==2 and u.mem_read(0x1000f6c0,51)==expect
snap('restored')
print('Roundtrip PASS',b.minfree)
