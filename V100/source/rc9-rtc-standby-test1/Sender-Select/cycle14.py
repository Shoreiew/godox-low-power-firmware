import sys,hashlib,json,os
from patch14 import P,word
from pathlib import Path
work=Path.cwd()
os.chdir('../v100-unify')
sys.path.insert(0,str(Path.cwd()))
import paths
from paths import *
m=sys.argv[1]
img=next((work/sys.argv[2]).glob('V100'+m+'*.bin')).read_bytes()
print(m,hashlib.sha256(img).hexdigest(),flush=True)
import test_ports
load=json.load
def cfg(f):
 d=load(f)
 if 'N' in d and 'zoom_tile' in d['N']:d['N'].update(references=[],scanner=0x819c,sched=0x39520,foreground=0x39e0c)
 return d
json.load=cfg
q=Board(m,img,0);u=q.u;r=q.board
def log(msg):
 print(m,msg,q.page(),r.role(),q.flags(),q.pool(),flush=True)
def tap(n):
 q.tap(r.key(n));q.idle(1000);log('button'+str(n))
def edge():
 q.drag(12,60,185);q.idle(950);log('edge')
def menu():
 print('menu_key',q.d.get('menu_key'),flush=True)
 u.call(q.d.get('menu_key',0x9d2c));q.idle(950);log('MENU')



def key():
 u.u.mem_write(0x40020810,bytes.fromhex('dfffffff'));q.idle(140)
 u.u.mem_write(0x40020810,b'\xff'*4);q.idle(1050);log('GPIO')



c,p,t,ui,req,role,local,base,end=P[m]
cam=word(img,c+8+img[c+4]*4)
def wr(k,x):u.u.mem_write(k,bytes([x]))
def rd(k):return u.u.mem_read(k,1)[0]
def update(bits=1):
 wr(cam+13-(m=='C'),1);wr(cam+34-(m=='C'),bits)
 u.call(c);q.idle(340);log('camera'+str(bits))
u.callfn('navigate',0,5);q.idle(640);update()
menu()
assert q.page()=='Drawer'
tap(0);edge()
assert q.page()=='Gr' and r.role()==3
update()
if sys.argv[2]=='base':sys.exit(0)
assert q.page()=='Gr' and r.role()==3
update(5);update(1)
assert q.page()=='Gr' and r.role()==3
edge()
assert q.page()=='Drawer'
if m!='C':
 prev=rd(0x20000000+local)
 tap(10)
 assert q.page()=='Picker'
 print('M before/entry',prev,rd(0x20000000+local))
 assert rd(0x20000000+local)==1
 update(1);assert rd(0x20000000+local)==1 and q.page()=='Picker'
 q.click(1);x=rd(0x20000000+local);q.click(1);y=rd(0x20000000+local)
 print('M toggles',x,y)
 q.click(19);assert q.page()=='Drawer'
 assert x!=y and rd(0x20000000+local)==prev
tap(1);edge();assert r.role()==0 and q.page()=='0'
wr(cam+13-(m=='C'),0);u.call(c);q.idle(600);menu()
assert q.page()=='Drawer'
tap(0);assert r.role()==3
tap(1);assert r.role()==4
tap(2);assert r.role()==0
print('PASS',m)
