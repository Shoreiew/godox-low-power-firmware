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
role=int(sys.argv[3]);home=['0','Gr','2'][role]
if role!=1:u.callfn('navigate',role,5);q.idle(680)
log('start')
for pg in sys.argv[4:]:
 if q.page()!=home:
  print('STOP',shot());break
 print('case',pg,flush=True)
 if pg!='Zoom':
  key()
  if q.page()!= 'Drawer' and sys.argv[2]=='base':edge()
  check(q.page()=='Drawer')
 go(pg);log('source')
 check(q.page().startswith(pg))
 key();check(q.page()==home and q.flags()==[0,0])
print('end',shot(),flush=True)
