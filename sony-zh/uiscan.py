from probe import *
def trace(b):
 seen=set();a=fn(0x804359c) if b.r else 0x804359c
 def h(u,a,s,d):
  p,x,z=[u.reg_read(UC_ARM_REG_R0+k) for k in (1,2,3)];st=bytes(u.mem_read(z,48)).split(b'\0')[0].decode('utf8','replace') if z else ''
  if st and (st[0].isascii() and (st[0].isalpha() or st[-1].isalpha()) or st[0]<'\ue000' and st[0]>'\x7f'):
   info=(st,hex(b.read(p,4)),hex(b.read(p+12,2)),b.read(p+28),hex(z),hex(u.reg_read(UC_ARM_REG_LR)))
   if info not in seen:print('TEXT',info,struct.unpack('<4h',u.mem_read(x,8)),flush=True);seen.add(info)
 b.u.hook_add(UC_HOOK_CODE,h,begin=a,end=a); b.u.ctl_remove_cache(0x8000000,0x8120000)
def drawer(b,i):
 b.drag(150,3,150,155);b.call(0x804f844,b.get(0x20000c88,4),i,0);b.settle(3)
def scan(r,path=None):
 for scene,action in [(0,'menu'),(0,'step'),(1,'preset'),(1,'link'),(1,'zoom'),(1,'select')]:
  b=board(r,scene,path=path);trace(b);b.capture(action+'home');b.dir=lab/('new' if path else 'old')/str(r);b.dir.mkdir(parents=True,exist_ok=True)
  if action=='menu':
   drawer(b,0);b.capture('top');b.tap(70,40);b.settle(10);b.capture('menu');a=b.read(0x1000fae0 if r else 0x1000fa40,4);print('ttl card',hex(a));
   if a:
    x,y,_,_=struct.unpack('<4h',b.u.mem_read(a+20,8));b.call(0x804f808,b.get(0x20000cd4,4),x-128,0);b.settle(7);b.capture('card');b.tap(160,70);b.capture('ttl')
  if action=='step':b.tap(156,12);b.capture('step')
  if action=='preset':
   drawer(b,400);b.capture('bottom');b.call(0x804f844,b.get(0x20000c88,4),162,0);b.settle(5);b.capture('mid');b.tap(70,120);b.capture('preset');b.tap(217,88);b.capture('save')
  if action=='link':drawer(b,162);b.tap(226,40);b.capture('link');b.drag(210,133,210,25);b.settle(7);b.capture('tune')
  if action=='zoom':b.drag(305,102,142,100);b.capture('zoom')
  if action=='select':b.drag(10,65,136,65);b.capture('select')
if __name__=='__main__':scan(int(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else None)
