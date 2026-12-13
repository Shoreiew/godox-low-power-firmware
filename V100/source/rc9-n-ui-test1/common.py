from pathlib import Path
import re,struct,json,sys
B=0x8008000
orig=Path('../../outputs/V100-RC9-Menu-Fix').resolve()
import os,hashlib
orig=Path(os.environ.get('RC9_BASE',str(orig))).resolve()
pins={n:h for h,n in (l.split() for l in Path(__file__).with_name("inputs.txt").read_text().splitlines() if l)}
def get(m,base=orig):
 name=next(n for n in pins if n.startswith("V100"+m+"_"))
 data=(base/name).read_bytes()
 if base==orig and hashlib.sha256(data).hexdigest()!=pins[name]:
  raise ValueError("Unexpected input: "+name)
 return data
def word(b,i):return struct.unpack_from('<I',b,i)[0]
