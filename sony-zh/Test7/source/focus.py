from start import *
def check(tag,f):
 b.capture(tag)
 assert b.read(0x1000f6c0+53)==f and b.read(0x1000f6c0+52)==1
 pixel=b.frame[2*(150*320+100):2*(150*320+101)]
 val=int.from_bytes(pixel,'little')
 print(tag,hex(val),b.read(0x1000f6c3))
 assert val==(0xfd00 if f==1 else 0x8410)
b.set(0x20000115,0)
b.tap(31,98)
b.drag(235,150,205,150)
check('released',1)
before=b.read(0x1000f6c3)
b.poll(1);b.poll(0);b.settle(15)
assert b.read(0x1000f6c3)==before+1
check('dialIdle',1)
for pin in [0x2002]*6+[0x7002]:
 u.mem_write(0x40020810,pack('<I',pin));b.poll(0)
check('countFocus',2)
b.tap(190,103)
check('powerAgain',1)
b.tap(31,50)
assert b.read(0x1000f6c0+53)==0
print('PASS')
