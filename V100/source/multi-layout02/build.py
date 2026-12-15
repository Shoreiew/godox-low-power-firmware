"""Build from the pinned five RC9 images. Keep the 0xb8000+ journal and auxiliary data intact."""
from pathlib import Path
import hashlib,struct,os,subprocess,json,sys,tempfile
from elf import branch,contents
from packfont import optimal
here=Path(__file__).resolve().parent
B=0x8008000
cfg=json.loads((here/'mounts.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()

def decode(v):
 out=bytearray();i=0
 while v[i]:
  k=v[i];i+=1
  if k<128:out.extend(v[i:i+k]);i+=k
  else:
   for _ in range(k-125):out.append(out[-v[i]])
   i+=1
 assert i+1==len(v);return bytes(out)

def build(m,src,dst):
 c=cfg[m];d=(src/c['name']).read_bytes();assert __debug__ and sha(d)==c['sha'];im=bytearray(d);used=[]
 word=lambda a:struct.unpack_from('<I',d,a)[0]
 def patch(a,b,tag):
  assert all(a>=j or a+len(b)<=i for i,j,_ in used) and 0<=a<a+len(b)<=0xb8000
  used.append((a,a+len(b),tag));im[a:a+len(b)]=b
 font,g,p,n=c['fonts'][0];desc=word(font+16)-B
 assert word(desc)==p+B and word(desc+4)==g+B and word(font+4)==B+c['glyph']+1 and d.count(struct.pack('<I',B+p))==1
 packed=bytearray();metrics=bytearray(d[g:g+8*n]);end=0
 for j in range(n):
  v,w,h=struct.unpack_from('<IBB',metrics,8*j);size=(w*h+1)//2;assert end==v&0xfffff and size<=420
  if size:
   raw=d[p+end:p+end+size];z=optimal(raw);assert decode(z)==raw
   struct.pack_into('<I',metrics,j*8,(v&0xfff00000)|len(packed));packed+=z;end+=size
 assert end==35322 and g-p==36092
 patch(g,metrics,'32px glyph positions');patch(p,packed,'reversible glyph packing');start=(p+len(packed)+3)&~3
 assert d[c['flush']:c['flush']+4].hex()=='69469847' and d[c['send']:c['send']+8].hex()=='094b5b7813f0800f'
 for a,k in [('heap','init'),('input','read'),('poll','service'),('full','service'),('gate','oldfire')]:assert d[c[a]:c[a]+4]==branch(c[a],c[k],True)
 const={k.upper():c[k] for k in ('role','ctrl','group','screen','power','count','hz','shift','mask','sel')}
 const.update(HEAD=c["ctrl"]+7,LIMIT=B+c['limit'],SMALL=B+c['fonts'][1][1],SMBITS=B+c['fonts'][1][2],MED=B+c['fonts'][2][1],MEBITS=B+c['fonts'][2][2],LARGE=B+c['fonts'][1][2]+0x5c974-0x4b868,LGBITS=B+c['fonts'][1][2]+0x5b150-0x4b868)
 calls=dict(child=c["child"],legacy_init=c['init'],tx_tail=c['send']+4,old_read=c['read'],legacy_poll=c['service'],legacy_gate=c['oldfire'],delay=c['delay'],get_mask=c['api'],set_mask=c['api']+4,bitmap=c['glyph'],now=c['tick']-20,invalid=dict(S=0x34d10,F=0x34ca0,C=0x34bc4,N=0x343f0,O=0x341a4)[m])
 with tempfile.TemporaryDirectory() as td:
  t=Path(td);(t/'cfg.h').write_text(''.join(f'#define {k} {hex(v)}u\n'for k,v in const.items()))
  (t/'link.ld').write_text(''.join(f'{k} = 0x{v+B+1:x};\n'for k,v in calls.items())+'SECTIONS { .link0 '+hex(start+B)+' : { *(.text*) *(.rodata*) } /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) } }')
  subprocess.run([os.environ.get('IT32_ZIG','zig'),'cc','-target','thumb-freestanding-eabi','-mcpu=cortex_m4','-Oz','-g','-ffreestanding','-fno-builtin','-fno-stack-protector','-nostdlib','-fno-unwind-tables','-Wl,--no-gc-sections','-Wl,-e,display','-Wl,-T,link.ld','-I.',here/'hooks.S',here/'panel.c','-o','app.elf'],cwd=t,check=True)
  sections,syms=contents(t/'app.elf');assert len(sections)==1;blob=sections[B+start];print(m,len(blob),'/',p+end-start);assert start+len(blob)<=p+end
 patch(start,blob,'Multi panel and transport');patch(font+4,struct.pack('<I',syms['decode']+1),'native font read')
 for name,fn in [('input','read_input'),('flush','flush_entry'),('heap','reset_heap'),('send','filter_old'),('gate','gate'),('poll','service'),('full','service')]:
  patch(c[name],branch(c[name],syms[fn]-B,name!='send'),fn)
 assert im[0xb8000:]==d[0xb8000:] and len(im)==len(d)
 dst.mkdir(parents=True,exist_ok=True);(dst/c['name']).write_bytes(im);(dst/(m+'.json')).write_text(json.dumps(dict(output=sha(im),parent=sha(d),symbols=syms,edits=used),indent=2)+'\n');print(c['name'],sha(im))
if __name__=='__main__':
 for m in sys.argv[3:] or cfg:build(m,Path(sys.argv[1]),Path(sys.argv[2]))
