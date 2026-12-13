from pathlib import Path
import sys,subprocess,hashlib
D=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve()
dst=Path(sys.argv[2]).resolve()
if not __debug__:raise SystemExit('Run without -O')
for folder,tool,args in [('Standby-Gap','build','FCNOS'),('Sender-Select','patch14',''),('Home-Key','patch15',''),('Wake-Swipe','patch16',''),('RTC-Standby','patch18','')]:
 stage=D/folder
 target=dst/('V100-RC9-'+folder+'-Test1')
 target.mkdir(parents=True,exist_ok=False)
 subprocess.run([sys.executable,'-B',stage/(tool+'.py'),src,target]+([args] if args else []),check=True)
 sums=(stage/'expected.txt').read_text()
 for row in sums.splitlines():
  h,name=row.split()
  if hashlib.sha256((target/name).read_bytes()).hexdigest()!=h:raise ValueError(name)
 (target/'SHA256SUMS.txt').write_text(sums)
 src=target
subprocess.run([sys.executable,'-B',D/'RTC-Standby/verify18.py',src,'new'],check=True)
for test in ['check_sony_wake.py','repeat_sony.py']:
 subprocess.run([sys.executable,'-B',D/test],cwd=dst,check=True)
print('PASS: five stages, five mounts, standby regression and Sony wake tests')
