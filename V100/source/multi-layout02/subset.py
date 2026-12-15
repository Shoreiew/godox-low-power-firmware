"""Rasterize the 22px labels from Noto Sans SC (OFL), retaining four levels per pixel."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import sys
out=Path(__file__).with_name('sc.h')
from packfont import optimal
from build import decode
packed=bytearray();offset=[]
with out.open('w') as f:
 for size,chars in [(22,'频闪联调返回功率次数焦距自动关组清空选组复位全部应用'),(32,'关')]:
  face=ImageFont.truetype(sys.argv[1],size-1);face.set_variation_by_axes([520])
  for ch in chars:
   img=Image.new('L',(size,size));draw=ImageDraw.Draw(img);x,y,X,Y=draw.textbbox((0,0),ch,font=face);draw.text(((size-X-x)//2,(size-Y-y)//2),ch,font=face,fill=255);p=img.tobytes()
   raw=bytes(sum(((p[i+j]+42)//85)<<(6-2*j) for j in range(4)) for i in range(0,len(p),4))
   z=optimal(raw);assert decode(z)==raw;offset.append(len(packed));packed+=z
 f.write('static const unsigned short sc_idx[]={'+','.join(map(str,offset))+'};\n')
 f.write('static const unsigned char sc_data[]={'+','.join(map(str,packed))+'};\n')
