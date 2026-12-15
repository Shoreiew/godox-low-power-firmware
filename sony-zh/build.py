"""Apply checked incremental patches to the supplied Multi Test7 / GitHub R Test8."""
from pathlib import Path
import hashlib, struct, os, subprocess, json, tempfile,sys
from elf import branch,contents
from words import labels
H=Path(__file__).resolve().parent
B=0x800c000
sha=lambda x: hashlib.sha256(x).hexdigest()
md=lambda x: hashlib.md5(x[:0xe1000]).digest()
pins=['4bbf87322a668f0ac6e6cd0eb5d7c2cb6a9bb6a80765697ed44b07480f0c5a21',
'f37bf9e15e82c8808815c2ff389bbf646106af2eaa20c899e277ba821d9c4e69',
'537385e31fbfd2eea0821c76f3c905f7216a97610d2b34d072809eb2a9424aa7']
paths=['iT32/iT32_V1.18.bin','iT32R/iT32R_V1.02.bin','iT32R-stock/iT32R_V1.02.bin']
def dictionary(tmp):
 glyphs={chr(int(k,16)):bytes.fromhex(v) for k,v in (l.split(':') for l in (H/'subset.hex').read_text().splitlines())}
 chars=''.join(glyphs);assert set(chars)==set(''.join(labels.values())) and len(chars)<=91
 sizes=list(map(len,glyphs.values()));assert sizes[:43]==[72]*8+[50]*35 and set(sizes[43:])=={41},sizes
 parts=[k.encode()+b'\0'+bytes(36+chars.index(c) for c in v)+b'\0' for k,v in labels.items()]
 code=f'#define FIRST 36\n#define TOTAL {len(chars)}\n#define GROUP_END {sum(map(len,parts[:2]))}\n'
 def block(name,data):return f'const uint8_t {name}[]={{'+','.join(map(str,data))+'};\n'
 head=b''.join(glyphs[c] for c in chars[:43]);tail=b''.join(glyphs[c] for c in chars[43:]);words=b''.join(parts)+b'\0'
 code+=block('pixels',head)+block('words',words)+block('mid',tail[:123]);assert len(head)<=2328 and len(words)+123<=720
 table=[]
 for i in range(123,len(tail),82):
  name='pair'+str(i);code+=block(name,tail[i:i+82]);table.append(name)
 code+='static const uint8_t*const small[]={'+','.join(table)+'};\n'
 (tmp/'texts.h').write_text(code)
def build(idx,raw,ordinary):
 assert __debug__ and sha(raw)==pins[idx] and raw[0xe1000:0xe1010]==md(raw)
 assert sha(ordinary)==pins[0]
 r=int(idx!=0);image=bytearray(raw);used=[]
 def patch(a,blob,name,old=None):
  off=a-B;end=a+len(blob);assert 0<=off<end-B<=0xa0000
  assert all(end<=l or a>=h for l,h,_ in used),(name,hex(a))
  if old is not None:assert raw[off:off+len(blob)]==old,(hex(a),raw[off:off+len(blob)].hex())
  used.append((a,end,name));image[off:off+len(blob)]=blob
 # Only reclaim private preset page glyphs. Preserve header line heights for layout.
 dlg,act,stat=(0x808be9c,0x8098a10,0x809871c) if r else (0x809174c,0x8091460,0x8092080)
 areas={'ui':(stat+28,stat+36),'guard':(0x80aaa88,0x80aab04) if r else (0x80952e8,0x8095400)}
 if r:areas.update(sony=(0x80abf4c,0x80abfb8),mode=(0x80a8ce4,0x80a8d38))
 loc=dict(draw_resume=0x80435a0-0x78*r,gate_resume=0x8010de0-0x78*r,cleanup=0x8010e68-0x76*r,post=0x8027a2e-0x3a*r,multi_resume=0x8027a4c-0x3a*r,return1=0x801704c,return2=0x803c494,return3=0x8027ce2,skip_data=0x801d06c,nonzero=0x801cf2a,zero=0x801cf30,apply_mode=0x801d1f4,keep_mode=0x801d20a)
 script='\n'.join(f'{k} = 0x{v:x};' for k,v in loc.items())+'\nSECTIONS {\n'
 for n,(a,h) in sorted(areas.items(),key=lambda i:i[1]):
  section={'ui':'*(.text*) *(.rodata*) *(.extra)'}.get(n,'*(.'+n+')')
  script+=f'.{n} 0x{a:x} : {{ {section} }}\n'
 script+='/DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) } }\n'
 with tempfile.TemporaryDirectory() as td:
  tmp=Path(td);(tmp/'map.ld').write_text(script)
  subprocess.run([os.environ.get('IT32_ZIG','zig'),'cc','-target','thumb-freestanding-eabi','-mcpu=cortex_m4','-Oz','-g','-ffreestanding','-fno-builtin','-fno-stack-protector','-nostdlib','-fno-unwind-tables','-Wl,--no-gc-sections','-Wl,-e,original','-Wl,-T,map.ld','-I.',f'-DIS_R={r}',H/'hooks.S','-o','app.elf'],cwd=tmp,check=True)
  chunks,syms=contents(tmp/'app.elf');print(syms)
 for n,(a,h) in areas.items():
  blob=chunks.pop(a);print(n,len(blob),'/',h-a);assert a+len(blob)<=h
  patch(a,blob,n,b'\xff'*len(blob) if n in ('guard','sony') else None)
 assert not chunks
 from linkbuild import extend
 syms.update(extend(raw,r,patch,dictionary,syms['original'],[(dlg+28,dlg+2356,0),(act+28,act+748,0),(stat+36,stat+756,0)]))
 for a in (dlg,act,stat):
  patch(a,struct.pack('<II',syms['metric']|1,syms['bitmap']|1),'preset font callbacks',struct.pack('<II',0x8047a95-0x78*r,0x8047999-0x78*r));patch(a+16,bytes(4),'unused font descriptor')
 def hook(pc,orig,name,bl=False):
  old=bytes.fromhex(orig);patch(pc,branch(pc,syms[name],bl)+b'\x00\xbf'*((len(old)-4)//2),name,old)
 hook(0x804359c-r*0x78,'2de9ff4f','translate')
 hook(0x8010ddc-r*0x78,'c6f818a0' if r else 'c6f81890','guard')
 hook(0x8027a28-r*0x3a,'237031f81300' if r else '337032f81300','normal')
 hook(0x8027a48-r*0x3a,'c0f16400','multi')
 if r:
  # Match Test7's addressed Multi receiver. Preserve OFF and cap malformed high codes.
  patch(0x8026dda,bytes.fromhex('642a'),'Multi RX 100',bytes.fromhex('462a'))
  patch(0x8026de6,bytes.fromhex('6422'),'Multi RX clamp',bytes.fromhex('4622'))
  hook(0x801cf26,'f07910b1','fields');hook(0x801d1f0,'8bf078bd','mode')
  # Position-independent packet filter from the paired iT32 image, including literal.
  a=0x80abfb8;patch(a,ordinary[0x809fb8c-B:0x809fbd4-B],'D0',b'\xff'*72)
  patch(0x80287ae,branch(0x80287ae,a,True),'filter',bytes.fromhex('8df81700'))
 else:
  hook(0x8017048,'c0f15000','aux1');hook(0x803c490,'c0f15000','aux2');hook(0x8027cde,'c0f16400','hss')
 image[0xe1000:0xe1010]=md(image)
 assert len(image)==len(raw) and image[0xa0000:0xe1000]==raw[0xa0000:0xe1000] and image[0xe1010:]==raw[0xe1010:]
 # Only the linked iT32R receives the X5 S camera-side M guard.
 if idx == 1:
  sys.path.insert(0, str(H.parent))
  try:
   from iT32R.source.sony_m256.build import apply_guard, BASE, START, SITE, GUARD
  finally:
   sys.path.pop(0)
  guarded = apply_guard(bytes(image))
  assert image[:0xa0000] == guarded[:0xa0000]
  image = guarded
  for pc, size, label in ((SITE, 4, 'X5 S M read'), (GUARD, 12, 'X5 S M limit')):
   addr = B + START + pc - BASE
   used.append((addr, addr + size, label))
 return bytes(image),dict(before=sha(raw),after=sha(image),x5=sha(image[0xa0000:0xe1000]),symbols=syms,edits=[[hex(l),hex(h),n] for l,h,n in sorted(used)])
if __name__=='__main__':
 if not __debug__:raise SystemExit('Run without -O')
 inputs,out=map(Path,sys.argv[1:]);o=(inputs/paths[0]).read_bytes();manifest={}
 for i,f in enumerate(paths):
  dst=out/f;dst.parent.mkdir(parents=True,exist_ok=True);data,manifest[f]=build(i,(inputs/f).read_bytes(),o);dst.write_bytes(data);print(f,sha(data))
 assert (out/paths[1]).read_bytes()[:0xa0000]==(out/paths[2]).read_bytes()[:0xa0000]
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
