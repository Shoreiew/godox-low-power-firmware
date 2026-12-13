from check_sony_wake import *
for role in (0,3):
 for line in (0x100,0x8000):
  for name,flag in [('Wake-Swipe',1),('RTC-Standby',2)]:
   d=Path('V100-RC9-'+name+'-Test1/V100S_V1.06.bin').read_bytes()
   first=trace(d,role,line,0,0,flag)
   second=trace(d,role,line,0)
   print(role,hex(line),name,'pending then low',first,'next low',second)
   assert first[3]==1 and second[3]==0
