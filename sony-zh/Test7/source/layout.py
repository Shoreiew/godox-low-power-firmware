from start import *
def press(n):
 for pin in [0x2002]*n+[0x7002]:
  u.mem_write(0x40020810,pin.to_bytes(4,'little'));b.poll(0)

def wheel():return list(u.mem_read(0x1000f6c0+51,6))
def pulse(i):return list(u.mem_read(0x1000f6c0+i*3,3))

b.tap(32,95);b.tap(265,48)
for _ in range(3):b.poll(-3)
assert wheel()[2]==4
snap('zoompage');b.tap(200,16)
assert wheel()[2]==0
for name,level,n,hz in [('maxtrim',91,4,16),('trim',21,4,1),('wide',70,40,100),('many',70,100,5),('middle',40,5,5),('short',20,1,1),('lower',50,5,10),('p8',30,3,5),('p64',60,3,5)]:
 u.mem_write(0x1000f6c3,bytes([level,n,hz]))
 snap(name)

u.mem_write(0x1000f6c3,bytes([40,4,16]));snap('four')
b.tap(117,45);snap('pair')
assert wheel()[2]==2
press(10);snap('right');assert wheel()[2:4]==[3,0]
press(6);assert wheel()[2]==2
press(6);assert wheel()[2]==3
b.drag(220,110,220,62);snap('changed')
press(1);assert wheel()[2]==0;snap('back')
b.tap(258,50);b.tap(286,140);snap('second')
assert wheel()[1]==2
b.drag(178,138,178,65);snap('scroll')
b.tap(201,17);assert wheel()[1:3]==[1,0]
snap('original')
assert pulse(1)==[40,4,19] if 'pulse' in globals() else list(u.mem_read(0x1000f6c3,3))==[40,4,19]
print('PASS zoom scroll return',b.minfree)
