from pathlib import Path
from hashlib import sha256
import json,sys
delta=json.loads(Path(__file__).with_name('DIFF.json').read_text())
mode,src,dst=sys.argv[1:]
assert mode in ('apply','rollback')
flip=int(mode=='rollback')
Path(dst).mkdir(parents=True,exist_ok=True)
for name,record in delta.items():
 data=bytearray((Path(src)/name).read_bytes())
 assert sha256(data).hexdigest()==record['hashes'][flip]
 for off,*values in record['changes']:
  a,b=map(bytes.fromhex,values[::1-2*flip])
  assert data[off:off+len(a)]==a and len(a)==len(b)
  data[off:off+len(a)]=b
 assert sha256(data).hexdigest()==record['hashes'][1-flip]
 with (Path(dst)/name).open('xb') as f:f.write(data)
 print(name,sha256(data).hexdigest())
