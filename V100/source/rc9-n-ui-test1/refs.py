from tools import *
b=get('N')
def branch(i,b=b):
 if b[i+1]&248==240 and b[i+3]&0x80:
  for x in md.disasm(b[i:i+4],i):
   if x.mnemonic.startswith('b') and x.op_str.startswith('#0x'):return int(x.op_str[1:],0)
