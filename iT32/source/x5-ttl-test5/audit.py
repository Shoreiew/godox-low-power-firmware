from link import *
s=board(im[0xc1000:0xcb000],0x2000)
for a in (0x9128,0xb154):s.mem_write(0x8000000+a,b'\x70\x47')
s.hook_add(UC_HOOK_CODE,lambda u,*_:packets.append(bytes(u.mem_read(0x200002d7,4))),begin=0x8009128,end=0x8009128)
def sony(tx,h,val):
 packets.clear()
 for a,v in [(0x6a5,165 if tx else 255),(0x149,1),(0x11d,10),(0x3fb,0)]:put(s,0x20000000+a,v)
 run(s,0x7ce0)
 run(s,0x7cb0 if h else 0x7bb4,val)
 return list(packets)
def test(brand,frames,rx=1,local=0,shadow=None):
 reset(rx)
 put(r,0x200000bc,brand)
 put(r,0x20000b2c,local%256)
 if shadow!=None:
  feed(bytes([169,10,177,0]))
  feed(bytes([169,10,230,shadow]))
 for frame in frames:assert feed(frame)==0
 before=state()
 h=before[3]==26
 assert before[3] in (10,26),before
 rem=feed(bytes.fromhex('d5190000'),stop=0x312c4 if h else 0x314d8)
 return before[0],before[1],get(0x20000b88),get(0x20000b74 if h else 0x20000b5c,2),rem
if __name__=='__main__':
 for brand in (3,2):
  for h in range(2):
   for v in ([20,48,76] if brand==3 else [0,32,60]):
    a,b=[(sony if brand==3 else send)(tx,h,v) for tx in (0,1)]
    print(brand,h,v,[p.hex() for p in b],test(brand,a),test(brand,b),test(brand,b,0))
  for fec in (-8,0,6):
   seq=(sony if brand==3 else send)(1,0,48 if brand==3 else 32)
   print('local',brand,fec,test(brand,seq,1,fec,178),test(brand,seq,1,fec,None))
