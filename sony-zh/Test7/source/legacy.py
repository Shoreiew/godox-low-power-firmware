from lcd import *
import lcd
from pathlib import Path
exec(Path('slots.py').read_text().split('def flash(b):')[1].split('writes=flash(b)')[0].join(['def flash(b):','']))
lcd.old='base.bin'
b=LCD(True,3);b.init();flash(b)
b.set(0x1000ff21,53);b.set(0x1000fd80,4);b.set(0x1000fda0,1)
for i,mask in enumerate([1,3,7]):
 rc=b.call(0x8094004,i,mask);print('Test5 save',i,mask,rc);assert rc==0 and b.call(0x8094000,i)==mask
sector=bytes(b.u.mem_read(0x8008000,0x4000))
lcd.old='iT32_V1.18.bin'
b=LCD(True,3,sector);b.init();flash(b)
for i,mask in enumerate([1,3,7]):
 assert b.call(0x8094000,i)==mask
 assert b.call(0x8094008,i)==0
 assert b.read(0x1000ff21)==53
print('PASS old power, zoom and lamp slots')
b.set(0x20000af9,2)
b.capture('legacy')
W=0x1000f6c0
for j in range(17):b.u.mem_write(W+j*3,bytes([70+j+(j%2)*128,j+1,17-j]))
expected=bytes(b.u.mem_read(W,51))
assert b.call(0x8094004,3,1)==0
assert b.call(0x8094004,4,3)==0
b=LCD(True,3,bytes(b.u.mem_read(0x8008000,0x4000)));b.init()
for i,mask in enumerate([1,3,7,1,3]):assert b.call(0x8094000,i)==mask
assert b.call(0x8094008,3)==0
assert b.u.mem_read(W,51)==expected
a=0x800b010+48*(b.read(0x1000fde0+4*40+34)-1)+4
b.set(a,b.read(a)^1)
assert b.call(0x8094000,4)==0 and b.call(0x8094008,4)!=0 and b.u.mem_read(W,51)==expected
print('PASS M + 16 different records cold, bad continuation rejected')
