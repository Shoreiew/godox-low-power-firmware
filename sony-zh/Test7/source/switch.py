from lcd import *
mode=int(sys.argv[1])
b=LCD(True,3);u=b.u
b.scene(0);b.set(0x20000af9,int(sys.argv[1]));b.set(0x20000828,3);b.scene(1);b.touch(0,0,2)
b.drag(155,2,155,160)
b.call(0x804f844,b.read(0x20000c88,4),0,0);b.settle(2);b.capture('Head'+sys.argv[1])
b.call(0x8053d5a,0,raw=True);b.settle(3)
for i in range(1):
 b.tap(232,121);b.call(0x8053d5a,0,raw=True);b.settle(3);b.capture('after'+sys.argv[1]+str(i));b.heap('tap');print('mode',b.read(0x20000af9),'min',b.minfree)

for swipe in range(3):
 if not b.read(0x20000db4):break
 b.drag(155,153,155,2);b.settle(6)
b.call(0x8053d5a,0,raw=True);b.settle(5);b.capture('closed'+sys.argv[1]);b.heap('exit')
print('drawer',b.read(0x20000db4),'min',b.minfree)
assert not b.read(0x20000db4)
assert b.read(0x20000af9)==(0 if int(sys.argv[1])==2 else 2)

if int(sys.argv[1])==0:
 b.drag(155,2,155,160);b.capture('reopened');b.drag(65,150,65,10);b.capture('afterSwitch')
 b.tap(231,134);assert b.read(0x1000fda3)==2
 print('PASS Step after Gr to Multi',b.minfree)
