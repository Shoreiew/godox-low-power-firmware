import fonts,hashlib,sys,os,subprocess,json,struct
from pathlib import Path as P
from struct import pack,unpack_from
import build_zoom_step as lib
B=0x800c000
raw=fonts.b=P('base.bin').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='61f33733caf01e46c1c7ee20a8820a485fff694ddbaa5720cd4c6308ffa7d6f6'
class Image:
 data=bytearray(raw)
 def change(self,i,v,label):self.data[i:i+len(v)]=v
img=Image()
faces=[(0x782f0,16),(0x7acf4,6),(0x6c67c,10),(0x69068,16),(0x6f934,13),(0x63fd0,126),(0x7cfe4,22),(0x6e6e8,22),(0x591ac,100),(0x5b9f0,102),(0x5ec48,104),(0x6cda4,8)]
spaces=[fonts.face(img,*f) for f in faces]
print([(hex(a),h-a)for a,h in spaces])


zig=os.getenv('IT32_ZIG',str(P('../ip-audit-20261206/tools/ziglang/zig.exe').resolve()))
cc=[zig,'cc','-target','thumb-freestanding-eabi','-mcpu=cortex_m4','-Oz','-g','-Wno-deprecated-non-prototype','-ffreestanding','-fno-builtin','-fno-stack-protector','-nostdlib','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-ffunction-sections','-fdata-sections']
def run(args):subprocess.run(cc+args,check=True)
sites={0x4b36c:('boot6',1),0x4e98c:('draw6',1),0x58b86:('draw6',1),0xab10c:('touch6',1),0x3b670:('enc6',0),0x27252:('multi_gr_sync',0),0x274aa:('multi_gr_periodic',0),0x272d0:('multi_sync',0),0x2761a:('multi_periodic',0),0x275fa:('multi_rearm',1),0x4fb6c:('drawer_state',0)}
sites.update({0x8d518:("queue6",0),0xa08f6:("shoot6",1),0x94000:('fields6',0),0x94004:('save6',0),0x94008:('apply6',0),0x9498c:('aux6',0),0x90bcc:('action6',0),0x90972:('savemask6',0),0x9085a:('toggle6',0)})
ld=P('it32_zoom_step.ld').read_text().split('SECTIONS')[0].replace('ENTRY(logical_touch_hook)','ENTRY(boot6)')+'\nEXTERN('+' '.join(x[0] for x in sites.values())+')\nSECTIONS {\n'
tail='/DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) } }'
objs=[]
for f in ['main.c','glyph.c','radio.S']:
 run(['-c',f,'-o',f+'.o']);objs.append(f+'.o')
def link(body):
 P('run.ld').write_text(ld+body+tail)
 run(['-Wl,-e,boot6','-Wl,--gc-sections','-Wl,-T,run.ld',*objs,'-o','run.elf'])
link('.pool 0x8060000 : { *(.text*) *(.rodata*) }\n')

def sections(path):
 x=P(path).read_bytes()
 off=unpack_from('<I',x,32)[0];sz,n,t=unpack_from('<HHH',x,46)
 tabs=[unpack_from('<10I',x,off+sz*i) for i in range(n)]
 a=tabs[t][4]
 for k in tabs:
  if k[2]&2 and k[5]:
   yield x[a+k[0]:x.index(0,a+k[0])].decode(),k[5]
keys=sorted(set(k for f in objs for k,n in sections(f) if k.startswith(('.text','.rodata'))))
link(''.join(f'.s{i} : {{ *({k}) }}\n'for i,k in enumerate(keys)))
parts=sorted([(n,keys[int(k[2:])]) for k,n in sections('run.elf')],reverse=True)
print(sum(n for n,k in parts),parts[:12])
alloc={a:[] for a,h in spaces}
for n,k in parts:
 fits=[(h-a-sum((v+3)&~3 for v,x in alloc[a]),a)for a,h in spaces]
 a=min((left,a)for left,a in fits if left>=n)[1]
 alloc[a].append((n,k))
lib.PATCH_RANGES=[('.a%d'%a,a,h) for a,h in sorted(spaces) if alloc[a]]
link(''.join('%s 0x%x : { '%(name,a)+''.join('*(%s) '%k for n,k in alloc[a])+'}\n' for name,a,h in lib.PATCH_RANGES))
payloads,syms=lib.read_elf(P('run.elf'))
for a,v in payloads.items():img.change(a-B,v,'payload')
for f,n in faces:img.change(f+4,pack('<I',syms['glyph_read']|1),'glyph')
for site,(name,bl) in sites.items():
 img.change(site-0xc000,lib.branch(site+0x8000000,syms[name],bl),'hook')
P('symbols.json').write_text(json.dumps(syms,indent=2))
# Encode these two short Thumb B instructions without a native assembler dependency.
for a,t in [(0x9091c,0x909aa),(0x90c12,0x90c18)]:
 delta=t-a-4
 assert delta % 2 == 0 and -2048 <= delta <= 2046
 img.change(a-0xc000,pack('<H',0xe000|((delta//2)&0x7ff)),'allow Multi page')
out=img.data
assert len(out)==len(raw) and out[0xa0000:]==raw[0xa0000:]
out[0xe1000:0xe1010]=hashlib.md5(out[:0xe1000]).digest()
P('iT32_V1.18.bin').write_bytes(out)
print(hashlib.sha256(out).hexdigest())
