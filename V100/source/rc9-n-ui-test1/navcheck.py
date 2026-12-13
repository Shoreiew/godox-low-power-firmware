from common import *
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
def run(m):
 f=Path(m+'-routes.log').resolve()
 import paths
 with f.open('w') as dest,redirect_stdout(dest):
  paths.test(m)
 text=f.read_text()
 assert 'restore Preset' in text and 'arrow Drawer [] []' in text and 'restore-step Step' in text
 assert all(row.count("'0x64',")<=1 and row.count("'0x68',")<=1 for row in text.splitlines())
 return m
if __name__=='__main__':
 with ProcessPoolExecutor(4) as ex:
  print(list(ex.map(run,'FCSO')))
