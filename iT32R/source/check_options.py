from check_storage import *
import itertools
for m in [1,2]:
 u,ops=boot(b'\xff'*0x4000,m)
 for cap,step,allshoot in itertools.product((100,90,80,70),(1,0),(0,165)):
  for k,v in [(0x1000fda2,cap),(0x20000115,step),(0x1000ff84,allshoot)]:u.mem_write(k,bytes([v]))
  ops.clear();save(u)
  u,ops=boot(sector(u),m)
  result=tuple(u.mem_read(k,1)[0] for k in [0x1000fda2,0x20000115,0x1000ff84])
  assert result==(cap,step,allshoot),(cap,step,allshoot,result)
  ops.clear();save(u);assert not ops,ops
 print(m,'16 setting combinations OK')
