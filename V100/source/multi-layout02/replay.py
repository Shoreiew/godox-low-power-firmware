import link_steps_v as link
from vsim import *
from hashlib import sha256
here=Path(__file__).resolve().parent
m=sys.argv[1];out=Path(os.environ['VO']);conf=json.loads((here/'mounts.json').read_text())[m];p=out/conf['name'];dst=out/'lcd'/m;dst.mkdir(exist_ok=True,parents=True)
assert sha256(p.read_bytes()).hexdigest()==json.loads((out/(m+'.json')).read_text())['output']
ui,cap,(wire,_)=setup(m,p);u=ui.u;S=0x1000fbc0
sym=json.loads((out/(m+'.json')).read_text())['symbols']
def show(s):
 ui.layout_now();print(s,hex(ui.rd(S+64)),hex(ui.rd(S+68)),list(u.mem_read(S+72,16)),list(u.mem_read(S,12)),hex(ui.rd(ui.ui+28)));cap.take(s,dst)
def tap(x,y):ui.feed('touch',1,x,y);ui.feed('touch',0,x,y)
def spin(v):ui.feed('wheel',diff=v)
def frames():return [tuple(wire[i+2:i+5]) for i in range(len(wire)-6) if wire[i:i+2]==b'\x7f\xa9' and wire[i+5:i+7]==b'\x35\x3b']
def send(n=1):
 wire.clear()
 for _ in range(n):ui.call(dict(C=0x10244,F=0x104d4,S=0x100d4,N=0xf8c8,O=0xf9d8)[m])
 print('send',frames()[:22], 'flags',list(u.mem_read(0x1000fe38,12)));return frames()
def byte(a):return u.mem_read(a,1)[0]
def state():return bytes(u.mem_read(S,64))
def row(i):return list(u.mem_read(S+4*i,4))
def mask():return ui.rd(S+64)>>16
def key(long=False):
 ui.feed('wheel',1)
 if long:ui.call(conf['tick'],520);ui.feed('wheel',1)
 ui.feed('wheel',0)
def run(entry,v=0):wire.clear();ui.call(conf[entry],v);return frames()
checks=shots=0
def verify(a,full=True):
 global checks
 w={};live=mask();mm=(0,24,28,35,50,70,80,105,135,200);head=max(1,min(9,byte(conf['ctrl']+7)&15));v={}
 for i in range(16):
  p,n,h,z=row(i);idx=13*(min(p//10,7)-2)+sum(h>k for k in (1,2,3,4,5,7,9,10,11,14,19,59));assert 20<=p<=100 and 1<=h<=100 and 1<=n<=byte(BASE+conf['limit']+idx) and z<=9
  g=(10+i)%16;v[g,189]=p if live>>i&1 else 255
  if live>>i&1:v.update({(g,190):n,(g,191):h,(g,178):mm[z or head]})
 for g,k,x in a:
  if k==177:assert (g,x)==(80,2),(g,k,x)
  if k in (189,190,191,178):assert (g,k) in v and v[g,k]==x,(g,k,x,v);w[g,k]=x
 if full:assert w==v and (80,177,2) in a,(a,v)
 checks+=len(w)
def shoot(kind):
 global shots
 a=run('fire',kind);assert bytes([0x7f,213,kind,53,59])==wire[-5:],wire.hex();verify(a,False);shots+=1;return a
show('initial');tap(24,78);tap(160,77);spin(-24);show('A');tap(24,159);tap(24,159);tap(159,157);spin(-21);show('B');tap(334,23);show('link')
# Pick A without B. All and Select are independent live adjustments.
tap(284,55);assert not ui.rd(S+64)&65535
tap(125,55);tap(386,302);assert not ui.rd(S+64)&65535
tap(125,55);swipe(ui,[(186,206),(186,118),(186,57)]);tap(350,300)
assert (row(0)[0],row(1)[0])==(97,90)
tap(108,115);tap(340,301);show('scopeAll');assert (row(0)[0],row(1)[0])==(93,87)
link.apply(tap);tap(392,42);assert (row(0)[0],row(1)[0])==(97,87);verify(run('sync'))
tap(107,299);link.apply(tap);assert (row(0)[0],row(1)[0])==(100,90)
# Commit Select, then undo All. Tapping closed C must not change scope.
tap(203,44);tap(284,55);link.pick(tap);assert byte(S+174)==0
tap(340,301);tap(340,111);tap(340,301);assert (row(0)[0],row(1)[0])==(93,87)
link.apply(tap);tap(392,42);assert (row(0)[0],row(1)[0])==(97,90);verify(run('sync'))
tap(107,299);link.apply(tap);assert (row(0)[0],row(1)[0])==(100,90)
swipe(ui,[(208,111),(208,203),(208,255)]);tap(197,55);show('picked');link.pick(tap)
spin(1);show('adjust');assert row(0)==[97,1,1,0] and row(1)==[87,1,1,0] and mask()==3
tap(74,203);show('parameters');tap(361,83);spin(2);link.field(tap,3);spin(15);link.field(tap,4);spin(7);show('linked-zoom');assert row(0)==[97,3,16,7] and row(1)==[87,3,16,7]
a=send(24);verify(a,False);assert sorted((g,k) for g,k,v in a)==[(g,k) for g in (10,11) for k in (178,189,190,191)];assert not run('periodic');verify(run('sync'));link.apply(tap);show('applied')
tap(200,43);assert ui.rd(S+64)&65535==3;tap(197,55);link.pick(tap);spin(1);assert row(0)[3]==8 and row(1)[3]==7;tap(390,45);assert row(0)[3]==7;show('reset');spin(1);link.leave(tap);assert row(0)[3]==7
show('rows');tap(306,82);show('detail');old=row(0);swipe(ui,[(85,202),(85,130)]);assert row(0)==[97,7,16,7];key(True);assert byte(S+74)==3;spin(2);assert row(0)==[97,7,18,7];key();tap(87,329);show('zoom');tap(321,330);show('exit');assert byte(S+75)==0
swipe(ui,[(210,0),(210,60),(210,130),(210,268),(210,332)]);show('shortcut');assert byte(ui.ui+29);swipe(ui,[(466,y)for y in range(344,0,-18)]);show('closed');assert (ui.rd(ui.rd(ui.call(conf['child'],ui.rd(ui.ui+0x68),-1)+8)+16)>>16)==65176
# Numeric boundaries, selecting closed groups, and held SET.
tap(102,18);key(True);assert byte(S+74)==1;spin(-1);assert row(0)[0]==98;spin(1);key();tap(102,18)
for i in range(1,16):
 spin(1);assert byte(S+72)==i
 if i!=1:key()
 assert mask()==(1<<(i+1))-1,(i,mask());key(True);spin(-i);key();assert byte(S+74)==0
show('number9');spin(1);assert byte(S+72)==0;tap(330,22);link.pick(tap);link.field(tap,2);spin(100);link.field(tap,3);spin(100);link.field(tap,1);spin(100);assert all(row(i)[:3]==[20,2,100] for i in range(16));verify(run('sync'));link.apply(tap);spin(-24);link.field(tap,3);spin(-100);link.field(tap,2);spin(100);assert all(row(i)[:3]==[100,100,1] for i in range(16));show('limit');verify(run('sync'));link.apply(tap);link.field(tap,1);spin(1)
# Interrupt dispatch at a physical delay and require a retry before D5.
def stop(bus):
 if len(bus.wire)>=7:bus.u.mem_write(0x20000035,b'\x80');bus.trip=None
ui.trip=stop;run('fire',9);assert b'\x7f\xd5\x09' not in wire and byte(0x20000035)==128
u.mem_write(0x20000035,bytes(1));assert len(shoot(9))>=64
for j in range(8):
 link.field(tap,1);spin(1 if j%2==0 else -1);link.field(tap,2);spin(-2 if j%2==0 else 2);link.field(tap,3);spin(1 if j%2==0 else -1);link.field(tap,4);spin(1 if j%2==0 else -1)
 a=shoot(25 if j%2 else 9);assert len(a)==64,len(a);assert not run('periodic')
 link.done(tap);snapshot=state();swipe(ui,[(x,40)for x in range(10,221,30)]);assert byte(ui.ui+7)==5
 if j==0:show('menu')
 swipe(ui,[(212,178),(245,175)]);assert byte(S+75)!=3
 tap(240,181);assert byte(S+75)==3 and ui.rd(S+64)&65535==0
 if j==0:show('menuLink')
 link.pick(tap);link.field(tap,2);spin(-1);assert row(0)[1]==snapshot[1]-1;assert len(shoot(9))>=64;spin(1);assert state()==snapshot
 if j%2:key()
 else:link.leave(tap)
 assert byte(S+75)==0 and byte(ui.ui+7)==5
 if j==0:show('menuBack')
 ui.nav(1);assert state()==snapshot and byte(conf['ctrl'])&3==2
 u.mem_write(conf['ctrl'],b'\0');a=send(36);assert not any(k in (189,190,191) for g,k,v in a);assert len({g for g,k,v in a if k==177 and g<16})==16
 ui.nav(5);ui.nav(1);cap.take('gr' if not j else None,dst);u.mem_write(conf['ctrl'],b'\2');ui.nav(5);ui.nav(1);assert state()==snapshot;assert mask()==65535
 u.mem_write(conf['role']+1,bytes([j+2]));a=shoot(9);verify(a);cap.take('return' if not j else None,dst);tap(330,22);assert byte(S+75)==3;link.pick(tap)
 print('cycle',j+1,'frames',len(a),flush=True)
assert bytes(u.mem_read(0x81fd000,8192))==b'\xff'*8192
print('PASS',m,shots,'D5 releases, 1 blocked and retried, 8 mixed rounds,',checks,'field checks')
