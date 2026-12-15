from struct import unpack_from,pack
from packfont import optimal as encode
BASE=0x800c000
word=lambda x,i:unpack_from("<I",x,i)[0]
def decode(d):
    a=bytearray()
    i=0
    while d[i]:
        k=d[i];i+=1
        if k<128:a.extend(d[i:i+k]);i+=k
        else:
            for _ in range(k-125):a.append(a[-d[i]])
            i+=1
    assert i==len(d)-1
    return a
def face(img,i,count):
    desc=word(b,i+16)-BASE
    p,g,m=[x-BASE for x in unpack_from('<III',b,desc)]
    assert img.data[p:m]==b[p:m] and word(img.data,i+4)==0x8047999
    assert img.data.count(pack('<I',p+BASE))==1
    data=bytearray()
    end=0
    for j in range(count):
        at=g+16*j
        o,_,w,h=unpack_from('<IIHH',b,at)
        n=(w*h+1)//2
        assert end==o and n<=480
        end=o+n
        if n==0:continue
        raw=b[p+o:p+end]
        chunk=encode(raw)
        assert bytes(decode(chunk))==raw
        if o!=len(data):img.change(at,pack('<I',len(data)),'packed glyph index')
        data+=chunk
    assert 0<=g-p-end<4
    free=(p+len(data)+3)&~3
    img.change(p,bytes(data).ljust(g-p,b'\xff'),'lossless LVGL glyph data')
    print(hex(i),'glyphs',count,'saved',g-free)
    return (BASE+free,BASE+g)
