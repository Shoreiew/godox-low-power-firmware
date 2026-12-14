from cross import *
assert im==build(Path('base.bin').read_bytes())
for b in (1,2,3,4,5,7):
 for h in (0,1):
  v={1:142,2:8 if h else 120}.get(b,48)
  x,y=[gr(b,t,h,v) for t in (0,1)]
  ref=test(b,x)
  assert test(b,y)==test(b,y,0)==ref,(b,h)
  for local in (8,-8):
   assert test(b,y,1,local,178)==ref,(b,h,local)
  if b in (3,4,5,7):
   for omit in (224,229):
    assert test(b,[p for p in y if p[2]!=omit])==ref
   approx=test(b,[p for p in y if p[2]!=185])
   assert approx[0]==b and abs(approx[1]-v)<=1
   print('missing B9',b,h,v,approx[1])
   bad=[p if p[2]!=229 else p[:3]+bytes([255]) for p in y]
   assert test(b,bad)==ref
  print('PASS brand HSS index timer/PWM',b,h,*ref[2:4])
for b,tx,vals in [(3,sony,[20,48,76]),(2,send,[0,32,60])]:
 for h in (0,1):
  for v in vals:
   x,y=[tx(t,h,v) for t in (0,1)]
   a,c=test(b,x),test(b,y)
   print('X5',b,h,v,a,c)
   assert a==c
print('PASS')
