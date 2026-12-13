from bank import *
from refs import *
def beq(buf,a,dest,cond):
 n=dest-a-4
 assert -0x100000<=n<0x100000
 n&=0x1fffff
 struct.pack_into('<HH',buf,a,0xf000|((n>>20)<<10)|(cond<<6)|((n>>12)&63),0x8000|(((n>>18)&1)<<13)|(((n>>19)&1)<<11)|((n>>1)&2047))
 assert branch(a,buf)==dest
def install(bank,loc,p,face):
 out=bank.b;m=bank.m;f=get('F')
 old=only(out,f[0x7e0f8:0x7e104])
 shoot=only(out,f[0x782cc:0x782d6])+6
 out[shoot:shoot+4]=b[0x77796:0x7779a]
 ent=only(out,b[0x966dc:0x966f0]);restore=only(out,b[0x7c784:0x7c792])
 loc[0x966dc]=ent;loc[0x7c784]=restore
 loc[0x7785c]=loc[0x753fc]
 loc[0x394bc]=branch(old+0x18e,out);loc[0x394fc]=loc[0x394bc]+64
 loc[0x3189e]=0x3189e+loc[0x3178c]-0x3178c
 assert loc[0x3189e] and loc[0x394bc]
 # Preserve per-port radio, TTL and local-test state; Canon has no M row.
 chunks=[(0x777e8,0x77818),(0x7c3bc,0x7c4dc),(0x7c7bc,0x7c7e4),
 (0x7c850,0x7c888),(0x7c89c,0x7c8c4),(0x7d604,0x7d8e8),
 (0x96848,0x96888),(0x99790,0x99894),(0x7ba80,0x7baac),(0xb4c18,0xb4c28)]
 for a,e in chunks:
  dest=bank.store(b[a:e]);loc.update({i:dest+i-a for i in range(a,e)})
 def putptr(addr,v):put(out,loc[addr],v)
 for i in [0x7d844,0x7d848,0x7d850,0x7d85c,0x7d860,0x7d864,0x9988c,0x99890]:
  putptr(i,B+loc[word(b,i)-B])
 putptr(0x7d84c,B+face)
 putptr(0x7d854,word(out,old+0x1d4));putptr(0x7d858,word(out,old+0x1d8))
 for i in [0x7c490,0x7c494,0x7d8e4,0x7baa8]:putptr(i,p['ui_busy'])
 putptr(0x7c488,p['ui_busy']+0x442)
 putptr(0x7c48c,p['ui_busy']+0x466)
 putptr(0x7c7e0,dict(C=0x2000058b,F=0x2000053c,O=0x20000586,S=0x2000058c)[m])
 putptr(0x9687c,word(out,ent+(0xc8 if m=='C' else 0xc4)))
 putptr(0x96880,p['control']+(m!='C'))
 if m=='C':out[loc[0x96854]:loc[0x96856]]=asm(0,'movs r2,#2')
 # Park picker after native RF restore has finished.
 nav=p['navigate']&~1
 loc[0x769e8]=bank.at
 bank.store(asm(bank.at,f"""
 push {{r4,lr}}
 movs r1,#126
 bl {nav:#x}
 ldr r0,={p['ui_busy']+5:#x}
 ldrb r0,[r0]
 cmp r0,#1
 bne done
 bl {B+loc[0x7744c]:#x}
 cbz r0,done
 movs r1,#4
 str r1,[r0,#8]
 done: pop {{r4,pc}}
 """))
 for a,e in [(0x7c3bc,0x7c486),(0x7c498,0x7c4ae),(0x7c4b0,0x7c4da),(0x7c7bc,0x7c7de),(0x7c850,0x7c888),
             (0x7c89c,0x7c8a8),(0x7c8b4,0x7c8c4),(0x7d604,0x7d844),(0x7d868,0x7d8e4),
             (0x99790,0x9988c),(0x7ba80,0x7baa6),(0xb4c18,0xb4c26)]:
  for x in md.disasm(b[a:e],a):
   end=x.address+x.size
   if x.mnemonic.startswith('b') and x.op_str.startswith('#') and x.size==4:
    t=int(x.op_str[1:],0)
    if a<=t<e:continue
    at=loc[x.address]
    if x.address==0x7c4a6:hook(out,at,loc[t])
    elif x.mnemonic in ('bl','b.w'):hook(out,at,loc[t],x.mnemonic)
    else:beq(out,at,loc[t],(word(b,x.address)>>6)&15)
    assert branch(at,out)==loc[t]
  assert end==e,(hex(end),hex(e))
 hook(out,old,loc[0x7d604])
 return old
