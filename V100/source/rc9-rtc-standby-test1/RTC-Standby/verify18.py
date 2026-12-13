from pathlib import Path
from hashlib import sha256
import struct,sys
from unicorn import *
from unicorn.arm_const import *
from capstone import *
from keystone import *
from patch18 import P,sites,build,branch,D
B=0x8008000;R=0x20000000;T=0x8100000
def test(path):
 d=path.read_bytes()
 m=path.name[4];changed=sys.argv[2]=='new' and m in sites
 if changed:assert sha256(d).hexdigest() in (D/'OUTPUTS.txt').read_text()
 else:assert sha256(d).hexdigest()==P[m][1]
 def pos(h):
  b=bytes.fromhex(h);assert d.count(b)==1
  return d.index(b)
 def w(x):return struct.unpack_from('<I',d,x)[0]
 def target(i):return int(next(Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(d[i:i+4],i)).op_str[1:],0)
 x=pos('688940f6b83100f1010080b2688188423cbfbde8f00170476a816878401cc0b26870')+66
 z=pos('3078012829d13749087801281ed136490878')
 end=target(z+0x56)
 assert end==target(z+0x62)
 final=pos('0b488178012918bf10bd847009480470bde81040')
 off=target(final+20)
 en,cfg,disable,lcd,state,stage,aux,idle,_,auto,_,role,ctrl,sleep=struct.unpack_from('<14I',d,x+124)
 opt=w(z+238)
 assert opt==cfg+d[x-126]+1 and auto==0x20000055
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS);u.mem_map(B,0x100000);u.mem_write(B,d);u.mem_map(R,0x40000)
 def put(p,v,n=1):u.mem_write(p,v.to_bytes(n,'little'))
 def read(p,n=1):return int.from_bytes(u.mem_read(p,n),'little')
 def init(mode,k,st,ao,mins=0):
  u.mem_write(R,bytes(0x8000));put(en,12);put(role,mode);put(cfg+14,k);put(opt-1,1-st);put(auto,ao);put(opt,mins)
  u.reg_write(UC_ARM_REG_SP,R+0x30000)
 def execute(start,stop,limit=200):
  u.reg_write(UC_ARM_REG_LR,B+1)
  u.emu_start(B+start+1,B+stop,count=limit)
  assert u.reg_read(UC_ARM_REG_PC)==B+stop,(path.name,hex(u.reg_read(UC_ARM_REG_PC)),hex(stop))
 # Run native ROM in a tight loop, stop on a sleep/off request or tick budget.
 runner=bytes(Ks(KS_ARCH_ARM,KS_MODE_THUMB).asm('''loop: blx r9
 subs.w r10,r10,#1
 beq done
 ldrb r0,[r11,#2]
 cbnz r0,done
 ldrb r0,[r8]
 cmp r0,#0
 beq loop
 done: bx r7''',T)[0])
 u.mem_write(T,runner)
 def ticks(count):
  for reg,val in [(7,B+1),(8,sleep),(9,B+x-292+1),(10,count),(11,state)]:u.reg_write(UC_ARM_REG_R0+reg,val)
  u.emu_start(T+1,B,timeout=10000000)
  assert u.reg_read(UC_ARM_REG_PC)==B
  return count-u.reg_read(UC_ARM_REG_R10)
 def shutdown():
  assert read(state+2)==1
  u.reg_write(UC_ARM_REG_SP,R+0x30000)
  execute(final,off)
  assert read(state+2)==0
 report=[path.name+' '+sha256(d).hexdigest()+' tick='+hex(x-292)+' rtc='+hex(z)+' shutdown='+hex(off)]
 for mode in [0,3,4]:
  for k in range(4):
   init(mode,k,1,1)
   dark=(1,2,4,6)[k]*1500
   assert ticks(dark-1)==dark-1 and not read(state+4)
   ticks(1);assert read(state+4)==1
   # Execute the firmware backlight handler, stubbing only external LCD/timer calls.
   srv=final-82
   darkfn=target(srv+2)
   calls=[target(i.address) for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(d[darkfn:darkfn+84],darkfn) if i.mnemonic in ('bl','b.w')]
   assert len(calls)==2,calls
   hooks=[u.hook_add(UC_HOOK_CODE,lambda cpu,pc,*_:cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR)),begin=B+q,end=B+q) for q in calls]
   execute(srv,0)
   for hook in hooks:u.hook_del(hook)
   assert not read(state+4) and read(0x20000031)&8 and not read(state+2)
   elapsed=dark+ticks(15000-dark)
   assert not read(state+2)
   report.append(f'role={mode} level={k} backlight={dark} stop={elapsed} sleep={read(sleep)} off=0')
   assert bool(read(sleep))==(mode!=4)
 for mins in range(3):
  init(0,0,0,1,mins)
  count=(mins+1)*90000
  assert ticks(count-1)==count-1 and read(state+2)==0
  ticks(1);shutdown();report.append(f'awake off={count} ticks')
 for mode in (3,4):
  init(mode,0,0,1);assert ticks(91000)==90000;shutdown()
 init(0,0,0,0);assert ticks(360000)==360000 and not read(state+2)
 for mins in range(3):
  init(3,0,1,1,mins)
  before=ticks(15000);assert read(sleep)==1
  u.reg_write(UC_ARM_REG_R6,state)
  expected=(mins+1)*1800-before//50
  for n in range(1,expected+2):
   put(state,1);execute(z,end)
   if read(state)==0:break
  assert n==expected and u.reg_read(UC_ARM_REG_R8)==1,(n,expected)
  execute(z+102,z+116);shutdown()
  report.append(f'sleep off after awake={before} ticks RTC={n} alarms')
 init(0,0,1,0);u.reg_write(UC_ARM_REG_R6,state)
 for n in range(3600):
  put(state,1);execute(z,end);assert read(state)==1
 put(state,0);execute(z,end);execute(z+102,z+116);assert read(state+2)==0
 report.append('off disabled: 360000 awake ticks, 3600 RTC events + wake: no shutdown')
 # Wake in last minute of the 30-minute timeout. Simulate non-RTC wake and resume cleanup.
 init(3,0,1,1);before=ticks(15000);u.reg_write(UC_ARM_REG_R6,state)
 for alarm in range(1800-before//50-1):
  put(state,1);execute(z,end)
 assert read(state+1)==29 and not read(state+2)
 put(state,0);execute(z,end);execute(z+102,z+116)
 assert read(state+1)==read(state+2)==read(state+10,2)==read(sleep)==0
 assert ticks(15000)==before and not read(state+2)
 report.append('wake before deadline: timers cleared; next sleep not power-off')
 # Check lockout and accessory cases with a 30-min auto-off setting.
 for mode in (0,3):
  init(mode,0,1,1);put(aux,1);assert ticks(15000)==15000 and not read(state+2)
  init(mode,0,1,1);put(disable,1);assert ticks(15000)==15000 and not read(state+2)
 report.append('inhibit/attached flags: no shutdown at 5 minutes')
 if m not in sites:
  assert d[w(0xe4)-B-1+42:w(0xe4)-B-1+46]==bytes.fromhex('01200870')
  init(3,0,1,1);ticks(15000);assert read(sleep)==1
  for initial in (0,1):
   for vector,begin,stop in [(0xe0,0x3c,0x46),(0x9c,0x62,0xc0)]:
    irqbase=w(vector)-B-1
    put(state,initial)
    u.reg_write(UC_ARM_REG_R4,sleep)
    execute(irqbase+begin,irqbase+stop)
    assert read(state)==initial
  report.append('control: unchanged SHA, PA15/PC8 sleeping IRQs preserve both pending and absent RTC')
  return '\n'.join(report)
 x1,x2,guard=sites[m]
 retry=branch(d,guard+22)
 alarm=w(0xe4)-B-1+40
 assert w(alarm+8)==state
 u.mem_map(0x40000000,0x30000)
 def reg(i,v):u.reg_write(UC_ARM_REG_R0+i,v)
 def stub(cpu,pc,*args):cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 for pc in [branch(d,x1-16),branch(d,guard)]:
  u.hook_add(UC_HOOK_CODE,stub,begin=B+pc,end=B+pc)
 def irq(source,high=True):
  if source=='RTC':
   execute(alarm,alarm+6)
  else:
   reg(4,sleep);reg(5,1);reg(8,1);reg(9,1)
   if source=='PA15':
    put(0x40020010,0x8000 if high else 0,4)
    execute(x1-24,x1+6)
   elif source=='PC8':
    put(0x40020810,0x100 if high else 0,4)
    execute(x2-(26 if m=='S' else 30),x2+8)
 def loop():
  reg(4,0);reg(6,state)
  execute(end-8,retry if read(state)==2 else end)
 init(3,0,1,1);before=ticks(15000);assert read(sleep)==1
 for pin in ('PA15','PC8'):
  for pri in (0,1):
   for initial in (0,1,2,3):
    for high in (False,True):
     put(state,initial);u.reg_write(UC_ARM_REG_PRIMASK,pri)
     irq(pin,high)
     assert u.reg_read(UC_ARM_REG_PRIMASK)==pri
     expected=(initial or 2) if changed else 1
     assert read(state)==(expected if high else initial),(m,pin,high,initial,read(state))
  u.reg_write(UC_ARM_REG_PRIMASK,0)
  init(3,0,1,1);before=ticks(15000)
  initial=read(state+10,2),read(state+1)
  for k in range(1,2001):
   put(state,0);irq(pin);loop()
   if u.reg_read(UC_ARM_REG_PC)==B+end and not read(state):break
  now=read(state+10,2),read(state+1)
  assert (k==2000 and now==initial) if changed else (k==1676 and u.reg_read(UC_ARM_REG_R8)==1)
  report.append(f'{pin}: events={k}, counters={initial}->{now}, timeout={k==1676}')
 init(3,0,1,1);before=ticks(15000)
 for k in range(1,1801):
  put(state,0)
  if changed:
   irq('PC8');loop();assert read(state)==0
   irq('PA15')
  irq('RTC')
  if changed:irq('PC8')
  assert read(state)==1
  loop()
  if read(state)==0:break
 assert k==1676 and u.reg_read(UC_ARM_REG_R8)==1
 execute(z+102,z+116);shutdown()
 report.append(f'RTC timeout at alarm {k}; mixed inputs={changed}')
 for flag in (0,3):
  put(state,flag)
  if flag==3:
   irq('RTC')
   if changed:irq('PA15')
   assert read(state)==3
  loop();assert not u.reg_read(UC_ARM_REG_R8)
  execute(z+102,z+116);assert not read(state+2)
 report.append('wake flags 0/3: resume, no shutdown')
 return '\n'.join(report)
if __name__=='__main__':
 for m in (sys.argv[3] if len(sys.argv)>3 else 'SFOCN'):
  print(test(Path(sys.argv[1])/P[m][0]),flush=True)
