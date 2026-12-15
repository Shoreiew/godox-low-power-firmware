from start import *
b.set(0x20000115,0)
b.poll(1);assert b.read(0x1000f6c0+52)==0
b.tap(33,94);b.tap(80,102);snap('localM')
assert b.read(0x1000ff34)==21 and b.read(0x20000b3c)==1
b.tap(33,94);assert not b.read(0x20000b3c)
b.drag(155,2,155,160);b.tap(226,37);assert not b.read(0x1000fda3)
b.drag(65,150,65,10)
for flag in (0,165):
 b.set(0x1000ff84,flag);b.tap(70,137);assert b.read(0x1000ff84)==flag
snap('gray')
print('PASS M and disabled group shooting, Link')
frames=[]
def packet(cpu,access,addr,size,value,_):frames.append(tuple(cpu.mem_read(addr-3,3))+(value,))
u.hook_add(UC_HOOK_MEM_WRITE,packet,begin=0x20000866,end=0x20000866)
u.ctl_remove_cache(0x08000000,0x08120000)
b.call(0x8027230)
assert not any(g==80 and k in (189,190,191) for h,g,k,v in frames)
frames.clear()
for j in range(12):
 b.set(0x1000ffa0+2*j,1);b.set(0x1000ffa1+2*j,50+j)
b.set(0x20000af9,0)
b.call(0x8027230)
print('Gr restore',frames[:24])
for j in range(12):
 assert (169,(j+14)%16,188,50+j) in frames
print('PASS Gr restore E,F,0-9')
