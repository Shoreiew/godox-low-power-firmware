from fonts import *
from bank import *
delta={'C':0x7d4,'F':0x8b0,'O':-0x24c,'S':0x920,'N':0}
def changefont(bank,src,fallback):
 # Repack unmodified N glyphs with target callbacks and sparse Unicode table.
 info=next(z for z in faces('N') if z[0]==src)
 _,depth,chars,h=info
 start=bank.at
 codes=sorted(map(ord,chars))
 cnt=len(codes)
 idx=start+68
 metrics=(idx+cnt*2+3)&~3
 pixels=metrics+8*(cnt+1)
 image=bank.b
 callback=image[manifest[bank.m]['primitives']['font']-B:][:8]
 header=callback+b[src+8:src+16]+struct.pack('<II',B+start+24,B+fallback if fallback else 0)
 desc=struct.pack('<IIIIHHI',B+pixels,B+metrics,B+start+48,0,0,1+512*depth,0)
 cmap=struct.pack('<IHHIIHBB',codes[0],codes[-1]-codes[0]+1,1,B+idx,0,cnt,3,0)
 table=bytearray(8);bits=bytearray()
 for code in codes:
  p,x,y=chars[chr(code)]
  table+=struct.pack('<I',(word(b,p)&0xfff00000)|len(bits))+b[p+4:p+8]
  bits+=b[x:y]
 raw=header+desc+cmap+struct.pack('<'+'H'*cnt,*[i-codes[0] for i in codes])
 return bank.store(raw.ljust(metrics-start,b'\0')+table+bits)
def font_setup(bank):
 m=bank.m; image=bank.b
 f=manifest[m]['primitives']['font']-B
 diff=f-0x5228c
 cn=changefont(bank,0x78398,f)
 marks=changefont(bank,0x784c0,cn)
 latin=changefont(bank,0x78380,marks)
 drawer=changefont(bank,0x7cdb0,0xb631c)
 at=only(image,b[0x7c674:0x7c684])+0x70
 assert word(image,at+4)>B
 put(image,at,drawer+B);put(image,at+4,drawer+B)
 step=only(image,b[0x95d4a:0x95d4a+22])+0xe6
 assert word(image,step)==B+f
 put(image,step,B+0x596a4+diff)
 return latin
def port(bank):
 m=bank.m; out=bank.b
 p=manifest[m]['primitives']; np=manifest['N']['primitives']
 latin=font_setup(bank)
 entry=only(out,b[0x77580:0x77592])+0x12
 old=branch(entry,out)
 assert out[old+4:old+10]==b[0x7a550:0x7a556]
 swipe=only(out,b[0x77084:0x770a8])
 # Preserve native zoom, backend, role gates, and return handling on this port.
 loc={np[k]-B-1:p[k]-B-1 for k in np if np[k]&1 and B<np[k]<B+0xc0000}
 loc.update({x:x+delta[m] for x in (0x31230,0x35f94,0x353b0)})
 loc.update({0x774d4:branch(old+10,out),0x77444:branch(swipe+0x4c,out),
             0x7744c:branch(swipe+0x24,out),0x7723c:branch(swipe+0x42,out),
             0x7753e:branch(swipe+0x6a,out),0x772da:branch(swipe+0x4c,out)})
 # Verify the target branch sites before relocating callbacks.
 assert loc[0x77444] and loc[0x7744c] and loc[0x7723c] and loc[0x7753e],loc
 assert out[loc[0x77444]:loc[0x77444]+4]==b[0x77444:0x77448]
 # Non-overlapping Thumb blocks. All short branches stay within their block.
 spans=[(0x51be0,0x51c28),(0x74ef4,0x75404),(0x76488,0x76634),(0x76bfc,0x76c04),
 (0x77084,0x77100),(0x771c0,0x771d4),(0x773dc,0x77418),(0x7761c,0x7762c),(0x77660,0x77668),
 # Include all three 16-bit slot backgrounds through 0x7b0e9 (P7/P3).
 (0x7a54c,0x7a8c8),(0x7ab28,0x7ab44),(0x7af40,0x7b0ea),(0x7c8c4,0x7c8e8),
 (0x960b0,0x961e0),(0x969dc,0x96a8c),(0x992a4,0x99480)]
 for a,e in spans:
  pos=bank.store(b[a:e])
  loc.update({i:pos+i-a for i in range(a,e)})
 def mov(x):return loc[x]
 # Clear skipped Zoom-only code, pointer tables and unrelated callbacks.
 for a,e in [(0x7a602,0x7a752),(0x7a76e,0x7a820),(0x7a884,0x7a890),(0x7a898,0x7a8c4)]:
  out[mov(a):mov(e)]=bytes(e-a)
 out[mov(0x7a54c):mov(0x7a550)]=b[0x961f6:0x961fa]
 def bind(a,t):
  put(out,mov(a),t)
 for a,e in [(0x752c8,0x7533c),(0x7b068,0x7b070),(0x7b074,0x7b078),(0x7b08c,0x7b0e4),
             (0x7a894,0x7a898),(0x96a80,0x96a8c),(0x99478,0x99480)]:
  for i in range(a,e,4):bind(i,B+mov(word(b,i)-B))
 for a in (0x7b070,0x96a78,0x96a7c):bind(a,B+latin)
 for a in (0x752c4,0x99474):bind(a,p['language'])
 for a in (0x765d0,0x770f4,0x9946c):bind(a,p['ui_busy'])
 for a in (0x7a8c4,0x770fc):bind(a,p['ui_busy']+5)
 bind(0x771d0,json.load(open('replay/checkout/ui/rc9/perf-n/mounts.json'))[m]['ui']+0x444)
 # Native arrow string and face (MOVW/MOVT pair under IT).
 for a,reg,t in [(0x96a24,0,word(out,old+0x35c)),(0x96a30,2,word(out,old+0x360))]:
  code=asm(mov(a),f'movw r{reg},#{t&65535};movt r{reg},#{t>>16}')
  assert len(code)==8 and 0x8040000<t<0x8080000,(hex(t),hex(old))
  out[mov(a):mov(a)+8]=code
 ranges=[(0x51be0,0x51c26),(0x74ef4,0x75244),(0x75248,0x752c4),(0x753fc,0x75402),
 (0x76488,0x765d0),(0x765d8,0x7660c),(0x76610,0x7662e),(0x76bfc,0x76c04),
 (0x77084,0x770f2),(0x773dc,0x77416),(0x7761c,0x7762a),(0x77660,0x77666),
 (0x7a550,0x7a602),(0x7a752,0x7a76e),(0x7a820,0x7a884),(0x7ab2a,0x7ab44),
 (0x7af40,0x7b064),(0x7c8c4,0x7c8e2),(0x969dc,0x96a78),(0x992a4,0x9946a)]
 for a,e in ranges:
  end=a
  for x in md.disasm(b[a:e],a):
   end=x.address+x.size
   if x.mnemonic in ('bl','b.w') and x.op_str.startswith('#'):
    t=int(x.op_str[1:],0)
    dest=mov(t)
    hook(out,mov(x.address),dest,x.mnemonic)
    assert branch(mov(x.address),out)==dest
  assert end==e,(hex(end),hex(e))
 # Keep the donor preset edge policy separate from power and zoom.
 from picker import beq
 a=mov(0x7ab2c)
 dest=mov(0x770ce)
 beq(out,a,dest,0)
 touch=bank.store(b[0x7723c:0x77294])
 route=bank.store(b[0x7672c:0x76816])
 hook(out,mov(0x770c6),touch,'bl')
 hook(out,touch+0x52,route,'bl')
 edge=bank.at
 bank.store(asm(edge,f"""
  ldrh r6,[r0,#16]
  cmp r3,#0
  bmi left
  cmp r6,#32
  bhs ignore
  movs r1,#4
  b.w {B+route+8:#x}
 left:
  cmp r6,#456
  blo ignore
  movs r1,#1
  str r1,[r0,#24]
  b.w {B+route+8:#x}
 ignore:
  movs r1,#0
  b.w {B+route+8:#x}
 """))
 hook(out,route+0x94,edge)
 # Mode 2 always enters the preset path, never enter the Gr capture helper.
 assert branch(route+0x94,out)==edge
 gate=bank.at
 prev=branch(old,out)
 bank.store(asm(gate,f'cmp r1,#0;beq preset;b.w {B+prev:#x};preset: b.w {B+mov(0x7a54c):#x}'))
 hook(out,old,gate)
 from picker import install
 picker=install(bank,loc,p,changefont(bank,0x74860,p["font"]-B))
 from routes import routes
 routes(bank,p,loc[0x7744c],loc[0x771c0],old,picker)
 return loc
def build(m):
 bank=Bank(m,bytearray(get(m)));loc=port(bank)
 return bank,loc
if __name__=='__main__':
 Path('new').mkdir(exist_ok=True)
 for m in sys.argv[1:] or 'FCSO':
  bank,loc=build(m)
  print(m,bank.desc-bank.at)
  Path('new',manifest[m]['file']).write_bytes(bank.b)
