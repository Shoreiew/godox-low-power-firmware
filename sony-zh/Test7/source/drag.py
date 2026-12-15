from start import *
def press(n):
 for pin in [0x2002]*n+[0x7002]:
  u.mem_write(0x40020810,pin.to_bytes(4,'little'));b.poll(0)

def wheel():return list(u.mem_read(0x1000f6c0+51,6))
def pulse(i):return list(u.mem_read(0x1000f6c0+i*3,3))

b.set(0x20000115,0);b.tap(31,98)
def sample(x,state):
 b.touch(x,150,state)
 return pulse(1)[0]
def drag(dx,ms):
 u.mem_write(0x1000f6c3,bytes([60,1,1]))
 assert sample(132,1)==60
 if ms:b.call(0x08053410,ms)
 val=sample(132+dx,1)
 assert sample(132+dx,2)==val and wheel()[2]==1
 print('dx',dx,'extra delay',ms,'60 ->',val)
 return val
assert drag(0,0)==60
assert drag(2,100)==59
assert drag(-2,100)==61
slow=drag(30,100);fast=drag(30,0)
assert fast<slow<60
assert sample(130,1)==fast
assert sample(306,1)==20
assert sample(300,1)>20
assert sample(69,1)==100
assert sample(75,1)<100
sample(75,2)
print('PASS relative fine/fast and end reversal')
