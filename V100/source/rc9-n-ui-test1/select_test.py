from test import *
from concurrent.futures import ProcessPoolExecutor
def work(m):
 r=board(m,0,orig if m=='N' else Path('new'));u=r.u
 addr=json.load(open('replay/checkout/link/page/native.json'))[m]['ram']['mode']
 def vals():return list(u.u.mem_read(addr,5))
 before=vals()
 click(r,10)
 def panel():return u.get(r.root(),-1)
 def tap(k):
  u.click(u.get(panel(),k));u.settle();r.layout()
 result=[before,vals()]
 for i in (2,4,18,18,19):
  tap(i);result.append(vals())
 assert vals()==before and panel()==u.drawer(),(m,result)
 click(r,10)
 r.swipe(15,124,170,0)
 assert panel()==u.drawer() and vals()==before,(m,vals(),r.scene())
 return m,result
if __name__=='__main__':
 with ProcessPoolExecutor(5) as ex:
  for row in ex.map(work,'NFCSO'):print(row,flush=True)
