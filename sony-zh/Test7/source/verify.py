from start import *
def press(n):
 for pin in [0x2002]*n+[0x7002]:
  u.mem_write(0x40020810,pin.to_bytes(4,'little'));b.poll(0)

def wheel():return list(u.mem_read(0x1000f6c0+51,6))
def pulse(i):return list(u.mem_read(0x1000f6c0+i*3,3))
assert wheel()[1:3]==[1,0]
b.set(0x20000115,0);press(1);assert pulse(1)[0]==20
for f in (1,2,3,0):
 press(6);assert wheel()[2]==f,wheel()
 if f==1:b.poll(1);assert pulse(1)[0]==21
 if f in (2,3):snap('idle'+str(f))
 if f==2:b.poll(-1);assert pulse(1)[1]==2
 if f==3:b.poll(-1);assert pulse(1)[2]==2
b.drag(297,149,76,149);snap('minPower')
assert pulse(1)[0]==100
b.tap(271,50)
for _ in range(7):b.poll(-1)
snap('zoom')
press(1);assert wheel()[2]==0
b.touch(177,148,1);b.touch(223,148,1);b.settle(3);snap('pressed')
assert wheel()[2]==1
b.touch(223,148,2);b.settle(3);snap('sample')
assert wheel()[2]==1
assert pulse(1)==[40,2,2]
b.drag(31,140,31,103);assert wheel()[1]==2
b.tap(30,100);b.tap(180,50);b.poll(-1);snap("hz");press(6);assert wheel()[2]==2
assert pulse(2)==[20,1,2]
b.drag(104,149,104,53)
assert pulse(2)[1]==6,pulse(2)
snap('count')
b.tap(281,20);assert wheel()[2]==0
frames=[]
def packet(cpu,access,addr,size,value,_):frames.append(tuple(cpu.mem_read(addr-3,3))+(value,))
u.hook_add(UC_HOOK_MEM_WRITE,packet,begin=0x20000866,end=0x20000866)
u.ctl_remove_cache(0x08000000,0x08120000)

def send(sync=False):
 frames.clear();b.call(0x8027230 if sync else 0x80273d0,raw=True)
 assert not any(g==80 and k in (189,190,191) for h,g,k,v in frames)
 print('sync' if sync else 'periodic',len(frames),frames[:9])
 return {(g,k):v for h,g,k,v in frames}
a=send(True)
assert [a[10,k] for k in [189,190,191,178]]==[40,2,2,105],a
assert [a[11,k] for k in [189,190,191]]==[20,6,2]
send();assert not send()
b.tap(30,99);assert send()=={(11,189):255}
for i in range(2,17):
 if i!=2:b.poll(-1)
 assert wheel()[1]==i,wheel()
 b.tap(31,100)
assert len([v for (g,k),v in send(True).items() if k==189 and v!=255])==16
from receive import test
test("iT32_V1.18.bin",3,frames)
