from test import *
from concurrent.futures import ProcessPoolExecutor
def check(m):
 folder=orig if m=='N' else Path('new')
 pw=json.load(open('replay/checkout/link/page/native.json'))[m]['ram']['power']
 def fresh(pages=None):
  import verify_drawer as d
  from functools import partial
  ctor=d.UI
  if pages:d.UI=partial(ctor,pages=pages)
  try:r=Replay(get(m,folder),language=0,model=m)
  finally:d.UI=ctor
  r.enter(1);click(r,6)
  return r,r.u
 r,u=fresh()
 def k(i):
  obj=u.get(u.get(r.root(),-1),i)
  assert not u.rd(obj+28)&1
  u.click(obj);u.settle();r.layout()
 def slot():return u.u.mem_read(0x1000fe90,1)[0]&7
 def setval(j):
  u.u.mem_write(pw,bytes([30+j]))
  u.call(0xb4da0,0,j+1)
  u.callfn('lamp',1,j+1)
 def read():
  return u.u.mem_read(pw,1)[0],u.call(0xb4da4,0),u.call((u.fn['lamp']&~1)-B-16,1)
 for j in range(8):
  assert slot()==j
  setval(j)
  assert read()==(30+j,j+1,j+1),(m,read())
  k(14)
  assert u.callfn('fields',j)==7,(m,j)
  k(11)
 pages=u.pages()
 r,u=fresh(pages)
 for i in range(8):
  j=slot()
  setval((j+3)%8);k(13)
  assert read()==(30+j,j+1,j+1),(m,j,read())
  k(11)
 assert u.pages()==pages
 k(16);k(23)
 assert u.pages()==pages and u.call(0xb4da4,0)==255 and read()[2]==0xffffffff
 return m,'8 slots retained power, zoom, lamp across VM restart. Clear preserved journal.'
if __name__=='__main__':
 with ProcessPoolExecutor(5) as pool:
  for item in pool.map(check,'NFCSO'):print(item,flush=True)
