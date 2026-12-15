"""Regenerate the packed UI subset from Noto Sans SC variable font (OFL)."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
from words import baseline_labels as labels

def glyph(c,size):
    face=ImageFont.truetype(sys.argv[1],size)
    face.set_variation_by_axes([680])
    pic=Image.new('L',(size,size))
    pen=ImageDraw.Draw(pic)
    x,y,x1,y1=pen.textbbox((0,0),c,font=face)
    pen.text(((size-x-x1)//2,(size-y-y1)//2),c,font=face,fill=255)
    mask=''.join('1' if v>=116 else '0' for v in pic.tobytes())
    return int(mask.ljust((len(mask)+7)//8*8,'0'),2).to_bytes((len(mask)+7)//8,'big').hex()

if __name__=='__main__':
    large='群拍预设联调步长'
    medium='功率次数频焦距全部选组应用复位清空保存删除返回取消确认造型灯开关自动已'
    chars=set(''.join(labels.values()))
    ordered=large+medium+''.join(sorted(chars-set(large+medium)))
    assert len(ordered)==len(chars)
    with Path(__file__).with_name('subset.hex').open('w') as f:
        for c in ordered:
            size=24 if c in large else 20 if c in medium else 18
            f.write(f'{ord(c):04X}:{glyph(c,size)}\n')
