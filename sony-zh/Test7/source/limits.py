from start import *
def press(n):
 for pin in [0x2002]*n+[0x7002]:
  u.mem_write(0x40020810,pin.to_bytes(4,'little'));b.poll(0)

def wheel():return list(u.mem_read(0x1000f6c0+51,6))
def pulse(i):return list(u.mem_read(0x1000f6c0+i*3,3))

b.tap(31,98)
def settings():
 b.drag(155,2,155,160);snap('drawer')
 b.tap(232,43);assert b.read(0x1000fda3)==0
 b.drag(65,150,65,10);snap('stepEntry');b.tap(231,134);snap('step')
 assert b.read(0x1000fda3)==2
def close():
 b.tap(279,18)
 for _ in range(3):
  if not b.read(0x20000db4):break
  b.drag(157,150,157,3);b.settle(4)
 assert not b.read(0x20000db4)
frames=[]
def packet(cpu,access,addr,size,value,_):frames.append(tuple(cpu.mem_read(addr-3,3))+(value,))
u.hook_add(UC_HOOK_MEM_WRITE,packet,begin=0x20000866,end=0x20000866)
u.ctl_remove_cache(0x08000000,0x08120000)
for idx in [3,2,1,0]:
 settings();b.tap(78,20+idx*43);b.tap(229,62 if idx%2 else 132);snap('step'+str(idx))
 close()
 b.drag(300,150,76,150);snap('low'+str(idx));assert pulse(1)[0]==70+10*idx,pulse(1)
 frames.clear();b.call(0x8027230,raw=True)
 assert (169,10,189,70+10*idx) in frames,frames
 print('A BD',70+10*idx)
 b.tap(290,102);snap('up'+str(idx))
 assert pulse(1)[0]==70+idx*10-(1 if idx%2 else 3),pulse(1)
print('PASS',b.minfree)
