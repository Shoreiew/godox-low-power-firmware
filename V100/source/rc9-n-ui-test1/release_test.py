from common import *
from concurrent.futures import ProcessPoolExecutor
def run(m):
 import paths
 from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
 from unicorn.arm_const import UC_ARM_REG_R0
 board=paths.Board(m,get(m,paths.root/'new'),0);u=board.u
 roots=[]; freed=[];results=[]
 def wr(cpu,t,a,s,val,d):
  if val and a in [u.ui+100,u.ui+104]:roots.append((a-u.ui,val))
 def cleanup(cpu,a,*args):freed.append(cpu.reg_read(UC_ARM_REG_R0))
 u.u.hook_add(UC_HOOK_MEM_WRITE,wr,begin=u.ui+100,end=u.ui+107)
 release=u.fn['release_mem']&~1
 u.u.hook_add(UC_HOOK_CODE,cleanup,begin=release,end=release)
 for i in range(4):
  roots.clear();freed.clear()
  prev=board.board.root()
  board.drag(12,60,185);board.idle(140)
  board.stable('Drawer')
  drawer=board.board.root()
  assert prev in freed,(m,i,'Gr not freed')
  board.tap(board.board.key(6));board.idle(100)
  assert board.page()=='Preset'
  popup=u.get(drawer,-1)
  if i%2==0:
   board.tap(u.get(popup,4));board.idle(100)
   assert popup in freed and board.board.root()==drawer and board.page()=='Drawer'
   board.drag(14,125,184);board.idle(150)
  else:board.power()
  board.stable('Gr')
  assert [a for a,p in roots]==[100,104] and drawer in freed and popup in freed,(m,i,roots)
  results.append((i,board.pool(),len(roots),len(freed)))
 return m,results
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:
  for row in pool.map(run,'FCSO'):print(row,flush=True)
