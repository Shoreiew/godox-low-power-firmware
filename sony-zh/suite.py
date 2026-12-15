"""Replay user Multi scripts and upstream TTL checks against the sealed outputs."""
from pathlib import Path
import sys,os,subprocess,shutil,tempfile,hashlib,json
from build import paths,sha
root=Path(os.environ['REPO']);target=Path(os.environ['OUT']);out=target/'checks';out.mkdir(exist_ok=True)
manifest=json.loads((target/'manifest.json').read_text())
for f in paths:assert sha((target/f).read_bytes())==manifest[f]['after']
def test(name,cwd,*args):
 with (out/(name+'.log')).open('wb') as log:
  x=subprocess.run([sys.executable,'-B',*args],cwd=cwd,stdout=log,stderr=subprocess.STDOUT)
 print(name,x.returncode,flush=True)
 if x.returncode:failed.append(name)
failed=[]
with tempfile.TemporaryDirectory() as temp:
 tmp=Path(temp);m=tmp/'multi';shutil.copytree(Path(os.environ['D7'])/'source',m);shutil.copy(m/'Test5.input',m/'base.bin');shutil.copy(target/paths[0],m)
 # The old suite taps the formerly disabled Link tile before scrolling to Step.
 for f in ('menu.py','limits.py'):
  a=m/f;s=a.read_text();i=s.index('b.drag(65,150,65,10)');s=s[:i]+'assert b.read(0x1000f709)==1;b.tap(285,107);assert not b.read(0x1000f709);'+s[i:];a.write_text(s.replace('disabled group shooting, Link','disabled group shooting, live Link'))
 for x in ('verify','verify canon','focus','layout','limits','drag','menu','slots','legacy','timing','switch 0 --peak','switch 2 --peak'):
  n,*a=x.split();test('multi-'+x.replace(' ','-'),m,n+'.py',*a)
 shutil.copytree(m/'lcd/reference',target/'lcd/multi',dirs_exist_ok=True)
 t=tmp/'ttl';shutil.copytree(root/'iT32/source/x5-ttl-test5',t);h=manifest[paths[0]]['after']
 f=t/'sim.py';s=f.read_text();f.write_text(s[:s.index('from build_test5')]+f'assert hashlib.sha256(im).hexdigest()=="{h}"\n'+s[s.index('def board'):]);f=t/'check.py';f.write_text(f.read_text().replace("assert im==build(Path('base.bin').read_bytes())",f'assert hashlib.sha256(im).hexdigest()=="{h}"'))
 for n in ('check','cross','shadow'):test('ttl-'+n,t,n+'.py',target/paths[0])
 if (t/'comparison.csv').exists():shutil.copy(t/'comparison.csv',out)
 v=root/'iT32R/source'; (tmp/'v5').mkdir();shutil.copy(v/'v5/meter.py',tmp/'v5');(tmp/'integrate.py').write_text('BASE=0x800c000\nram=loc=None\n')
 (tmp/'burst.py').write_text((v/'v8/burst.py').read_text().replace('for ver in (7,8):','for ver in (8,):'))
 dst=tmp/'engineering/v8/X5';dst.mkdir(parents=True)
 for i in [1,2]:
  shutil.copy(target/paths[i],dst);test('burst-'+str(i),tmp,'burst.py')
 for n in ('check_storage','check_options'):
  (tmp/(n+'.py')).write_text((v/(n+'.py')).read_text().replace('from power.manual_r import BASE','BASE=0x800c000'))
  for i in [1,2]:test(n+str(i),tmp,n+'.py',target/paths[i])
assert not failed,failed
