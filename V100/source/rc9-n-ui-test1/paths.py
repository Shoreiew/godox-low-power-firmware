from common import *
import os
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import *
root=Path.cwd()
os.chdir('replay/checkout')
sys.path.insert(0,str(Path('../work/rc9-perf-n-dev/ports').resolve()))
from test_ports import Board
def test(m):
 board=Board(m,get(m,root/'new'),0);u=board.u; changes=[];nav=[]
 def write(cpu,t,a,s,value,_):
  changes.append((hex(a-u.ui),hex(value)))
 def call(cpu,pc,*args):
  nav.append((cpu.reg_read(UC_ARM_REG_R0),hex(cpu.reg_read(UC_ARM_REG_LR)-B)))
 p=u.fn['navigate']&~1
 u.u.hook_add(UC_HOOK_CODE,call,begin=p,end=p)
 u.u.hook_add(UC_HOOK_MEM_WRITE,write,begin=u.ui+0x64,end=u.ui+0x6f)
 def log(txt):
  board.idle(500)
  state=u.rd(0x1000fe84)
  print(m,txt,board.page(),nav,changes,[u.rd(state+i) for i in [108,112,124]] if state else [],board.pool(),flush=True)
  changes.clear();nav.clear()
 board.open('Picker');log('pick')
 board.drag(456,130,-176);log('park-picker')
 board.drag(15,124,177);log('restore-picker')
 board.drag(15,124,177);log('picker-close')
 board.drag(15,125,177);log('picker-home')
 board.open('Preset');log('enter')
 board.drag(456,285,-176);log('park')
 board.drag(15,124,177);log('restore')
 if board.page()=='Preset':board.drag(15,285,177);log('arrow')
 if board.page()=='Drawer':board.drag(15,125,177);log('home')
 if board.page()=='Gr':
  board.open('Step');log('step')
  board.drag(456,130,-176);log('park-step')
  board.drag(15,124,177);log('restore-step')
if __name__=='__main__':test(sys.argv[1])
