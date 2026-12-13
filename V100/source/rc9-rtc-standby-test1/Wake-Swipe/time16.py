import sys,hashlib,json,os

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




def shot():
 return q.page(),r.role(),q.flags()
def go(page):
 if page=='Zoom':q.tap(u.rd(q.d['zoom_tile']));q.idle(540)
 elif page!='Drawer':
  tap({'Settings':3,'Radio':4,'Step':9,'Preset':6,'Picker':10,'Link':11,'Lamp':8}[page])
def check(cond):
 if not cond and sys.argv[2]!='base':raise AssertionError(shot())


def trial(x,dx,dt,y=60):
 before=q.page();q.frames=[];start=q.now
 for j in range(8):
  q.pointer(x+j*dx//7,y,1);q.tick(dt)
 q.pointer(x+dx,y,0)
 lock=None;first=None
 for i in range(40):
  q.tick(10)
  if q.page()!=before and first is None:first=q.now-start
  if q.page()!=before and q.flags()==[0,0] and lock is None:lock=q.now-start
 print('RESULT',m,before,x,dx,dt,q.page(),first,lock,len(q.frames),flush=True)
def home():
 if q.page()!='Gr':key()
 assert q.page()=='Gr'
for x,dx in [(12,185),(12,48),(12,52),(31,180),(32,180),(45,180)]:
 home();trial(x,dx,12)
for x,dx in [(465,-180),(12,180),(240,-160),(240,160),(465,-52),(12,52)]:
 if q.page()!='Drawer':key()
 assert q.page()=='Drawer'
 trial(x,dx,12)
for pause in [0,40,100,200]:
 home();q.drag(12,60,185);q.idle(pause);a=q.page();q.drag(465,60,-185);q.idle(700);print('reverse',m,pause,a,q.page(),q.flags(),flush=True)
