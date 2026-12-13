from patch14 import *
from unicorn import *
from unicorn.arm_const import *
from itertools import product
R=0x20000000
def check(m,d,isnew):
 c,p,t,ui,req,role,local,base,end=P[m]
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 u.mem_map(B,0x100000);u.mem_write(B,d)
 u.mem_map(R,0x40000);u.mem_map(0x10000000,0x10000);u.mem_map(0x40000000,0x30000)
 def wr(k,x):u.mem_write(R+k,bytes([x]))
 def rd(k):return u.mem_read(R+k,1)[0]
 def run(pc,stops):
  seen=[]
  def stop(cpu,x,*args):
   seen.append(x-B);cpu.emu_stop()
  hooks=[u.hook_add(UC_HOOK_CODE,stop,begin=B+i,end=B+i) for i in stops]
  u.reg_write(UC_ARM_REG_SP,R+0x30000);u.reg_write(UC_ARM_REG_LR,B+0xf0001)
  u.emu_start(B+pc+1,B+0xff000,count=750)
  for h in hooks:u.hook_del(h)
  assert len(seen)==1 and u.reg_read(UC_ARM_REG_SP)==R+0x30000,(m,hex(pc),seen)
  return seen[0]
 frame=word(d,c+8+d[c+4]*4)-R
 hits=0
 for scene,who,want,bits in product([0,1,5],[0,3],[1,5],[1,5,9]):
  wr(frame+13-(m=='C'),1);wr(frame+34-(m=='C'),bits)
  wr(ui,scene);wr(role,who);wr(req,want)
  run(c,[0xf0000])
  if isnew and (who==3 or want==5):assert rd(req)==want and rd(role)==who,(m,scene,who,want,bits,rd(req))
  if scene==1 and who==3 and want==1 and bits==1:assert rd(req)==int(isnew)
  hits+=1
 print(m,digest(d),'camera',hits)
 if m not in G:return
 pre,yes,no,main,cont,skip,_,reg,en=G[m]
 cont=dict(F=0x325e,O=0x2d92,S=0x35e8,N=0x2ce8)[m]
 tests=0
 for screen,who,block,enable in product([1,5],[0,3],[0,1],[0,1]):
  wr(ui,screen);wr(role,who);wr(local,block);wr(en,enable)
  muted=isnew and screen==5 and who==3 and block==1
  u.reg_write(UC_ARM_REG_R0,enable)
  y=run(pre,[yes,no])
  assert y==(yes if enable and not muted else no),(m,'pre',screen,who,block,enable,hex(y))
  u.reg_write(UC_ARM_REG_R4,R+en)
  y=run(main,[cont,skip])
  assert y==(cont if enable and not muted else skip),(m,'main',screen,who,block,enable,hex(y))
  tests+=2
 print(m,'local branch checks',tests)
if __name__=='__main__':
 for m in P:check(m,next(Path(sys.argv[1]).glob('V100'+m+'_*.bin')).read_bytes(),sys.argv[2]=='new')
