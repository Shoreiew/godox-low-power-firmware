"""Self-contained Cortex M4 LVGL / SPI / display harness for pinned RC9 images."""
from pathlib import Path
import sys,struct,json,os
from unicorn import *
from unicorn.arm_const import *
from PIL import Image
BASE=0x8008000; STOP=0x8110000;SP=0x200fb000
class Board:
 def __init__(self,m,image,*,start_multi=True,native_touch=False):
  self.cfg=c=json.loads(Path(__file__).with_name('mounts.json').read_text())[m];self.m=m;self.ui=c['screen'];self.fn=c;self.wire=bytearray();self.frames=[];self.devices={};self.sample=bytes(16);self.trip=None
  self.u=u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
  for addr,size in ((0x08000000,0x200000),(0x20000000,0x100000),(0x10000000,65536),(0x1fff7000,4096),(0x40000000,0x30000)):u.mem_map(addr,size)
  u.mem_write(BASE,image);u.mem_write(0x81fd000,b'\xff'*8192);u.mem_write(0x1fff7a20,struct.pack('<I',2048<<16))
  sp,reset=struct.unpack_from('<II',image);sysinit=self.rd(BASE+0x2c4)&~1
  def endpoint(cpu,pc,*_):
   if pc==c['spi'][1]:self.wire.append(cpu.reg_read(UC_ARM_REG_R0)&255)
   if pc==BASE+c['delay'] and self.trip:self.trip(self)
   cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
  for a in [sysinit,BASE+c['delay'],*c['spi']]:u.hook_add(UC_HOOK_CODE,endpoint,begin=a,end=a)
  u.reg_write(UC_ARM_REG_SP,sp);u.emu_start(reset,BASE+0x27e,count=2000000);assert u.reg_read(UC_ARM_REG_PC)==BASE+0x27e
  # Boot stops before the C library installs its locale table for strtol.
  assert image[0x6d4:0x6d8]==bytes.fromhex('00487047')
  u.mem_write(self.rd(BASE+0x6d8)+4,struct.pack('<I',0x200f0000));u.mem_write(0x200f0000,bytes(int(i in (9,10,11,12,13,32)) for i in range(256)))
  u.mem_write(c['language'],b'\0');self.call(c['lv']);self.call(c['driver']);self.call(c['indev']);self.call(c['nav'],3,0);self.settle()
  for kind,index in [('wheel',-8),('touch',-12)]:
   dev=self.rd(c['group']+index);drv=self.rd(dev);timer=self.rd(drv+20);fn=self.rd(drv+4)&~1;assert self.rd(timer+12)==dev
   self.devices[kind]=(self.rd(timer+8)&~1,timer)
   def read(cpu,*_):
    cpu.mem_write(cpu.reg_read(UC_ARM_REG_R1),self.sample);cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
   # Sensor-level replay keeps the firmware touch reader and its original timer.
   if kind != "touch" or not native_touch:
    u.hook_add(UC_HOOK_CODE,read,begin=fn,end=fn)
  display=self.call(c['ready']+14);driver=self.rd(display);self.timer=self.rd(display+4);self.refresh=(self.rd(self.timer+8)&~1)-BASE;flush_addr=self.rd(driver+20)&~1
  def flush(cpu,*_):
   a=struct.unpack('<4h',cpu.mem_read(cpu.reg_read(UC_ARM_REG_R1),8));assert a==(0,0,479,359),a
   pixels=cpu.reg_read(UC_ARM_REG_R2);self.frames.append(bytes(cpu.mem_read(pixels,480*360*2)));cpu.reg_write(UC_ARM_REG_PC,BASE+c['ready']+1)
  u.hook_add(UC_HOOK_CODE,flush,begin=flush_addr,end=flush_addr)
  if not start_multi:return
  u.mem_write(c['role'],b'\x03\x01\x00\x07');u.mem_write(c['ctrl'],b'\0');self.nav(5);u.mem_write(c['ctrl'],b'\x02');self.nav(1);self.wire.clear()
 def call(self,at,*args):
  u=self.u
  for i,v in enumerate(args):u.reg_write(UC_ARM_REG_R0+i,v)
  u.reg_write(UC_ARM_REG_SP,SP);u.reg_write(UC_ARM_REG_LR,STOP|1)
  try:u.emu_start(at+BASE|1,STOP,count=60000000)
  except Exception as e:raise RuntimeError(self.m,hex(at),hex(u.reg_read(UC_ARM_REG_PC)),hex(u.reg_read(UC_ARM_REG_LR))) from e
  assert u.reg_read(UC_ARM_REG_PC)==STOP and u.reg_read(UC_ARM_REG_SP)==SP,(hex(at),hex(u.reg_read(UC_ARM_REG_PC)),hex(u.reg_read(UC_ARM_REG_SP)))
  return u.reg_read(UC_ARM_REG_R0)
 def rd(self,addr):return int.from_bytes(self.u.mem_read(addr,4),'little')
 def feed(self,kind,state=0,x=0,y=0,diff=0):
  self.sample=struct.pack('<hhIIhBB',x,y,10,0,diff,state,0);fn,timer=self.devices[kind];self.call(fn-BASE,timer)
 def settle(self):
  for _ in range(3):self.call(self.cfg['tick'],300);self.call(self.cfg['anim'],0)
  for off in (0x78,0x74):
   timer=self.rd(self.ui+off);self.call((self.rd(timer+8)&~1)-BASE,timer)
  assert not self.u.mem_read(self.ui+2,1)[0]
 def layout_now(self):
  k=self.u.mem_read(self.ui+7,1)[0]
  if k in (1,5):self.call(self.cfg['layout'],self.rd(self.ui+(0x68 if k==1 else 0x64)))
 def nav(self,k):self.call(self.cfg['nav'],k,self.u.mem_read(self.ui+7,1)[0]);self.settle();self.layout_now();assert self.u.mem_read(self.ui+7,1)[0]==k
 def take(self,name,out):
  self.frames.clear();self.call(self.refresh,self.timer);assert self.frames,name
  if name:Image.frombytes('RGB',(480,360),self.frames[-1],'raw','BGR;16').save(out/(name+'.png'))
def setup(m,path):
 b=Board(m,path.read_bytes());return b,b,(b.wire,0)
def swipe(ui,points):
 for x,y in points:ui.feed('touch',1,x,y)
 ui.feed('touch',0,x,y);ui.settle();ui.layout_now()
