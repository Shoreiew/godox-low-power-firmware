from audit import *
import csv
master=board(im,0xc000)
for a in [0x8030b48,0x8036c28]:master.mem_write(a,b'\x70\x47')
master.hook_add(UC_HOOK_CODE,lambda u,*_:packets.append(bytes(u.mem_read(0x20000863,4))),begin=0x8030b48,end=0x8030b48)
def gr(brand,tx,h,v):
 j=int(brand!=1)
 for a,x in [(0x200000c9,j),(0x200009f6,brand),(0x20000828,3),(0x20000b4a,26 if h else 10),(0x1000fa56,tx),(0x1000ff48+j,v)]:put(master,a,x)
 packets.clear()
 run(master,0x96990,j,185,v)
 assert len(packets)==1+tx*2 and packets[-1][1]==10
 return [bytes([169,80,192,brand]),bytes([169,10,177,0]),bytes([169,80,179,h])]+packets+[bytes([169,80,180,2])]
if __name__=='__main__':
 out=open('comparison.csv','w',encoding='utf-8-sig',newline='')
 w=csv.writer(out)
 w.writerow(['品牌分支','同步','B9 十进制','E5 十进制','神牛＋自动','精准＋自动','精准＋仅原厂','精准接收后品牌值'])
 for brand in [1,2,3,4,5,7]:
  for h in (0,1):
   v={1:142,2:120 if not h else 8,3:48,4:48,5:48,7:48}[brand]
   x,y=[gr(brand,tx,h,v) for tx in (0,1)]
   a=test(brand,x)
   b=test(brand,y)
   c=test(brand,y,0)
   print(brand,h,v,[f.hex() for f in y[3:-1]],a,b,c)
   assert a==c
   w.writerow([{1:'Canon',2:'Nikon',3:'Sony',4:'OM / Panasonic',5:'Fuji',7:'Leica'}[brand],'HSS 首个 PWM 值' if h else '普通主闪计数',v,y[-2][3],a[3],b[3],c[3],b[0]])
 out.close()
