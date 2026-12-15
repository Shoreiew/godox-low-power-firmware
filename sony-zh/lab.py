import os,sys,struct,json,csv,re
from pathlib import Path
repo=Path(os.environ['REPO']); lab=Path(os.environ['LAB'])
B=0x800c000
files=[repo/'iT32/iT32_V1.18.bin',repo/'iT32R/iT32R_V1.02.bin',repo/'iT32R/stock-X5/iT32R_V1.02.bin']
m=json.loads((repo/'iT32R/source/align.json').read_text());ram_map={int(row['old'],16):int(row['r'],16) for row in csv.DictReader(open(repo/'iT32R/source/layout/ram.csv',encoding='utf-8-sig'))}
def ram(w):
 if w in ram_map:return ram_map[w]
 x=w-0x20000000
 if 0xa90<=x<0xbbc:return w+2
 if 0xbbc<=x<0xbfc:return w+4
 if 0xbfc<=x<0xc10:return w+2
 if 0xd74<=x<0x11a8 or 0x1720<=x<0x17f8:return w-4
 if 0x11a8<=x<0x2000:return w+68
 return w
def fn(a):return B+m[str((a-B)&~1)]+(a&1)
def word(d,i):return struct.unpack_from('<I',d,i)[0]
def board(r=0,scene=0,mode=1,v=97,lang=0,mount=3,path=None,sector=None):
 import lcd
 lcd.fn,lcd.ram=(fn,ram) if r else ((lambda x:x),)*2
 lcd.old=path or files[r];lcd.OUT=lab/str(r)
 b=lcd.LCD(True,mount,sector); b.r=r
 for a,n in [(0x200000bd,0),(0x200009f6,mount),(0x20000af9,mode),(0x20000b0d,1),(0x20000b44,1),(0x20000b3c,1),(0x200000c8,0),(0x1000ff20,v),(0x2000152c+b.get(0x200000d8),lang)]:b.set(a,n)
 fields=[0]+([1] if mount==1 else [])+list(range(2,8))+([12] if mount==3 else [])+[13,8,9,10,11]
 for i,f in enumerate(fields):b.set(0x200000d0+f,i)
 b.set(0x2000152c+b.get(0x200000d8),lang)
 b.scene(0)
 if scene:b.scene(scene);b.set(0x20000828,{1:3,2:4}.get(scene,scene))
 b.touch(0,0,2); return b
if __name__=='__main__':
 import capstone as c
 cs=c.Cs(c.CS_ARCH_ARM,c.CS_MODE_THUMB|c.CS_MODE_MCLASS);cs.skipdata=True
 for r,path in enumerate(files[:2]):
  d=path.read_bytes();base=B
  if len(sys.argv)>1:
   if r!=int(sys.argv[1])%2:continue
   if int(sys.argv[1])>1:d=d[0xc1000:0xcb000];base=0x8002000
   for rg in sys.argv[2:]:
    start,end=map(lambda x:int(x,16),rg.split('-'))
    if start<base:start+=base;end+=base
    for a,n,mn,op in cs.disasm_lite(d[start-base:end-base],start):
     match=re.search(r'\[pc, #([0-9xa-f]+)\]',op);extra=''
     if match:
      off=((a+4)&~3)+int(match[1],0)-base
      if off<len(d)-4:extra='; '+hex(word(d,off))
     print(f'{a:07x} {mn:8s} {op:27s}{extra}')
  else:
   print(r,[(hex(i.start()+B),i.end()-i.start()) for i in re.finditer(b'\xff{48,}',d[:0xa0000])]);
   for s in re.finditer(rb'[ -~\x80-\xfe]{3,}\x00',d[:0xa0000]):
    try:t=s[0][:-1].decode()
    except: continue
    if re.search('[a-zA-Z]{2}|[\u4e00-\u9fa5]',t) and len(t)<70:print(hex(B+s.start()),t)
