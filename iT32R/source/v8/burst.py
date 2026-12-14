from v5.meter import *
def burst(ver,m,seq,local=8):
 u=board('engineering/v%d/X5/iT32R_V1.02.bin'%ver)
 for a in (0x36be0,0x3e3b0,0x187c4,0x18814,0x2a180,0x3d926,0x3e4ec,0x3e468,0x3e3e4,0x1c194):u.mem_write(0x8000000+a,b'\x70\x47')
 u.hook_add(UC_HOOK_MEM_READ,lambda *_:w(u,0xe000e010,0x10005,4),begin=0xe000e010,end=0xe000e010)
 q=[]
 u.hook_add(UC_HOOK_CODE,lambda u,*_:u.reg_write(R,q.pop(0)),begin=0x803e3e4,end=0x803e3e4)
 for a,v in [(0x828,4),(0x82a,10),(0xb3d,0),(0xbc,m),(0xa23,1),(0xb89,m),(0xa4,4),(0xb2e,local%256)]:w(u,0x20000000+a,v)
 w(u,0x20000b44,495,2)
 def feed(*p):
    q[:]=p;run(u,0x8022f58);assert not q
 out=[]
 for idx,(flag,b,e) in enumerate(seq):
    w(u,0x20000843,flag);w(u,0x20000b46,1);w(u,0x20000b96,0)
    packets=[(80,192,m),(10,177,0)]+([(10,180,1)] if m==2 else [])+[(80,179,0),(80,224,33 if m==3 else 48),(10,185,b),(10,229,e),(80,180,2)]
    for g,k,v in packets:
        if v!=None:feed(169,g,k,v)
    feed(213,25,0,0)
    assert r(u,0x20000b2e)==local%256
    out.append((r(u,0x1000ff48),r(u,0x20000b5e,2)))
 print(ver,m,out)
 return out
if __name__=='__main__':
 for ver in (7,8):
    s=burst(ver,3,[(1,48,137),(0,48,137),(1,48,137),(1,76,159),(1,None,137),(1,48,None),(1,76,159),(1,None,None),(1,48,137)])
    if ver==8:assert s[0]==s[1]==s[2]==s[4]==s[5]==s[8]
    n=burst(ver,2,[(1,120,153),(0,120,153),(1,120,153)])
    if ver==8:assert len(set(n))==1
