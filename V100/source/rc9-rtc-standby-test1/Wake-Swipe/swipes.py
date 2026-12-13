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

for page in sys.argv[3:]:
 for name,x,dx in [('right',12,180),('left',465,-180)]:
  if q.page()!='Gr':key()
  assert q.page()=='Gr'
  if page not in ('Gr','Zoom'):key()
  if page!='Gr':go(page)
  start=q.page()
  assert start.startswith(page),(page,start)
  y={'Preset':285,'Lamp':42,'Gr':100,'Zoom':125,'Link':48}.get(page,130)
  q.drag(x,y,dx);q.idle(750)
  print('RESULT',m,start,name,q.page(),q.flags(),flush=True)
