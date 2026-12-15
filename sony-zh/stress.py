import link_steps as link
from uiscan import *
from build import paths
out=Path(os.environ['OUT']);W=0x1000f6c0
idx=int(sys.argv[1]);r=int(bool(idx));folder=out/'lcd'/str(idx);folder.mkdir(parents=True,exist_ok=True)
b=board(r,scene=1,mode=2,path=out/paths[idx]);b.dir=folder;u=b.u;frames=[]
def packet(cpu,access,addr,size,value,_):frames.append(tuple(cpu.mem_read(addr-3,3))+(value,))
u.hook_add(UC_HOOK_MEM_WRITE,packet,begin=0x20000866,end=0x20000866);u.ctl_remove_cache(0x08000000,0x08120000)
def snap(name):
 print(name,b.get(0x20000af9),'pulse',list(u.mem_read(W,12)),'W',list(u.mem_read(W+51,6)),'L',list(u.mem_read(W+72,8)),'zoom',list(u.mem_read(0x1000fd80,3)));b.capture(name)
def send(force=False):
 frames.clear();b.call(0x8027230 if force else 0x80273d0);a={(g,k):v for h,g,k,v in frames};print('packets',len(frames),frames[:12]);return a
def press(n=1):
 for pin in [0x2002]*n+[0x7002]:u.mem_write(0x40020810,struct.pack('<I',pin));b.poll(0)
def close():
 for _ in range(4):
  if not b.get(0x20000db4):break
  b.drag(155,150,155,2);b.settle(5)
 assert not b.get(0x20000db4)
def pulse(i):return list(u.mem_read(W+i*3,3))
FIELD=W+73; MASK=W+76; sent=0; table=b.u.mem_read((0x8061d8a if r else 0x8061ff6),78)
def validate(a,full=True):
 global sent
 assert not any(g==80 and k in (189,190,191) for g,k in a)
 for i in range(1,17):
  g=(i+9)%16;v,n,h=pulse(i);k=(min((v&127)//10,7)-2)*13+sum(h>x for x in [1,2,3,4,5,7,9,10,11,14,19,59]);assert 20<=v&127<=b.read(0x1000fda2) and 1<=h<=100 and 1<=n<=table[k],(i,v,n,h,k,table[k]);
  for cmd,val in [(189,255 if v&128 else v)]+([] if v&128 else [(190,n),(191,h)]):
   if full or (g,cmd) in a:assert a[g,cmd]==val,(g,cmd,val,a)
 sent+=len(a)
def switch(target):
 drawer(b,0);b.call(0x8053d5a,0);b.settle(3);b.tap(232,121);b.call(0x8053d5a,0);b.settle(3);close();b.call(0x8053d5a,0);b.settle(5);b.heap('switch');assert b.get(0x20000af9)&3==target
b.set(0x20000115,1);snap('initial');b.tap(31,98);b.drag(300,150,76,150);snap('active');b.tap(31,144);b.tap(31,98);b.drag(300,150,76,150);b.poll(-3);snap('two');validate(send(True))
assert pulse(1)==[100,1,1] and pulse(2)==[90,1,1];old=pulse(3)
drawer(b,162);snap('drawer');b.tap(226,40);snap('linked');assert b.read(FIELD)==1
# Clear, closed cells, swipe navigation, both edit scopes and RF rollback.
b.tap(182,23);assert not b.read(MASK,4)
b.tap(79,24);b.tap(130,24);snap('picked');b.tap(272,150);assert not b.read(MASK,4)
b.tap(79,24);b.drag(151,144,151,36);assert b.read(W-4)==1
b.tap(230,150);assert (pulse(1)[0],pulse(2)[0])==(97,90)
b.tap(60,55);b.tap(232,150);assert (pulse(1)[0],pulse(2)[0])==(93,87);snap('scopeAll')
link.apply(b);b.tap(36,16);assert (pulse(1)[0],pulse(2)[0])==(97,87);validate(send(True))
b.tap(50,148);link.apply(b);assert (pulse(1)[0],pulse(2)[0])==(100,90)
# Commit only A while All is pending. Reset should keep A and undo B.
b.tap(232,150);b.tap(220,56);b.tap(232,150);assert (pulse(1)[0],pulse(2)[0])==(93,87)
link.apply(b);b.tap(36,16);assert (pulse(1)[0],pulse(2)[0])==(97,90);validate(send(True))
b.tap(50,148);link.apply(b);assert (pulse(1)[0],pulse(2)[0])==(100,90)
b.drag(155,15,155,122);assert b.read(W-4)==0;b.tap(131,24);b.tap(109,150)
b.tap(220,150);snap('adjust');validate(send());assert pulse(1)[0]==97 and pulse(2)[0]==87
b.tap(41,104);snap('parameters');b.tap(77,42)
for f,name in [(2,'count'),(3,'hz'),(4,'mm')]:
 link.field(b,f);b.poll(-1);snap(name);assert b.read(FIELD)==f;a=send();validate(a,False)
 if f==4:assert a[10,178]==a[11,178]==24
 else:assert a[10,188+f]==a[11,188+f]==2
assert pulse(3)==old
link.apply(b);snap('applied');b.tap(150,17);b.tap(130,24);link.pick(b);link.field(b,1);b.tap(222,152);assert pulse(1)[0]==93 and pulse(2)[0]==87
b.drag(178,102,112,102);assert pulse(1)[0]>93 and pulse(2)[0]==87
b.tap(36,18);assert pulse(1)==[97,2,2] and pulse(2)==[87,2,2];snap('reset')
b.tap(224,150);assert pulse(1)[0]==93
press();assert b.read(FIELD)==0;assert pulse(1)==[97,2,2];snap('exit');close();snap('afterLink');b.heap('end');print(b.minfree,b.minlargest)
# Activate the remaining groups through the group wheel, including F to 0 wrap.
for j in range(3,17):
 b.poll(-1);assert b.read(W+52)==j,(j,b.read(W+52));b.tap(31,98);assert pulse(j)[0]<128
validate(send(True));assert not send();snap('number9')
for cycle in range(int(sys.argv[2])):
 b.poll(-1);g=b.read(W+52)
 if not g:
  b.tap(268,50);assert b.read(W+69)==0;b.poll(-1);g=b.read(W+52)
 print('cycle',cycle,'group',g)
 b.drag(300,150,76,150);assert pulse(g)[0]==b.read(0x1000fda2)
 b.poll(-1);b.tap(118,48);assert b.read(W+69)==1;b.drag(96,148,96,55);press(6);assert b.read(W+53)==3;b.poll(-2);press();assert b.read(W+69)==0
 b.tap(268,50);assert b.read(W+69)==2;b.poll(-2);press();assert b.read(W+52)==g
 drawer(b,162);b.tap(225,40);assert b.read(FIELD)==1
 assert b.read(MASK,4)==0 and not b.read(W-3)
 link.pick(b)
 for f in [1,2,3,4]:
  link.field(b,f);b.poll(-3 if cycle%2 else 1);validate(send(),False)
 link.done(b);assert not b.read(FIELD);close();validate(send(True))
 drawer(b,400);b.tap(233,135);print('Step',b.read(0x1000fda3));assert b.read(0x1000fda3)==2
 cap=70+10*(cycle%4);b.tap(79,20+43*(cycle%4));b.tap(230,62 if cycle%2 else 132);b.tap(279,16);close();assert b.read(0x1000fda2)==cap;validate(send(True))
 saved=bytes(u.mem_read(W,51));switch(0);a=send(True);assert not any(k in (189,190,191) for g,k in a);switch(2);assert u.mem_read(W,51)==saved;validate(send(True));b.heap('roundtrip '+str(cycle))
 if not cycle:snap('roundtrip')
 assert b.sample()[1]<=0xf66c and b.minfree>0 and b.minlargest>0
print('PASS mixed UI, 16 groups, link and channel validation',sys.argv[2],'rounds',sent,'checked entries','free min',b.minfree,'largest min',b.minlargest,'samples',b.samples)
