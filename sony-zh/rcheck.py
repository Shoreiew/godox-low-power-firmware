from pathlib import Path
import sys,os,shutil,tempfile,subprocess
from build import paths
out=Path(os.environ['OUT']);base=Path(os.environ['D7'])/'source';here=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as folder:
 w=Path(folder);shutil.copy(here/'receive.py',w);shutil.copy(out/paths[1],w)
 for n in ('focus','layout','verify','drag'):
  (w/(n+'.py')).write_text((base/(n+'.py')).read_text().replace('raw=True','raw=False').replace('iT32_V1.18.bin','iT32R_V1.02.bin'))
 (w/'start.py').write_text('''from lab import *
from struct import pack
from unicorn import *
import lcd
lcd.fn=fn;lcd.ram=ram;lcd.old=Path('iT32R_V1.02.bin');lcd.OUT=Path('.')
b=lcd.LCD(True,1 if 'canon' in sys.argv else 3);u=b.u;b.dir=Path('.')
b.scene(0);b.set(0x20000af9,2);b.set(0x20000828,3);b.scene(1);b.touch(0,0,2)
'''+(base/'start.py').read_text().split('b.touch(0,0,2)')[1]);(w/'receive.py').write_text((w/'receive.py').read_text().replace("0x1000ff34 if it or 'v13' in ver else 0x20000b13",'0x1000ff34'))
 env=os.environ.copy();env['PYTHONPATH']=str(here)+os.pathsep+env['PYTHONPATH'];failed=[]
 for n in ('focus','layout','verify','verify canon','drag'):
  sc,*arg=n.split();res=subprocess.run([sys.executable,sc+'.py',*arg],cwd=w,env=env);print(n,res.returncode,flush=True)
  if res.returncode:failed.append(n)
 assert not failed,failed
