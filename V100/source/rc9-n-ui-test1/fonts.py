from refs import *
from runpy import run_path
ft=run_path('replay/checkout/ui/rc7/preset-font-n/overlay.py')
manifest=json.load(open('replay/checkout/groups/ui/candidate/manifest.json'))
def faces(m):
 img=get(m)
 cb=struct.unpack_from('<II',img,manifest[m]['primitives']['font']-B)
 ft['inventory'].__globals__['CALLBACKS']=cb
 for match in re.finditer(re.escape(struct.pack('<II',*cb)),img):
  a=match.start()
  try:d,c,o=ft['inventory'](img,a+B)
  except:continue
  yield a,d,c,ft['font'](img,a+B)
