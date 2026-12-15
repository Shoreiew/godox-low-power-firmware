# Same literal/backreference format as v4.fonts, choose shortest token sequence.
def optimal(s):
 n=len(s)
 cost=[0]*(n+1);tokens=[None]*n
 for i in range(n-1,-1,-1):
  size,k=min((j+1+cost[i+j],j) for j in range(1,min(127,n-i)+1))
  token=(k,0)
  if i+3<=n:
   pos=s.rfind(s[i:i+3],max(0,i-255),i+2)
   best=2
   while pos>=0:
    length=3
    while length<130 and i+length<n and s[pos+length]==s[i+length]:length+=1
    for j in range(best+1,length+1):
     if 2+cost[i+j]<size:size,token=2+cost[i+j],(j,i-pos)
    best=max(best,length)
    if best>=min(n-i,130):break
    pos=s.rfind(s[i:i+3],max(0,i-255),pos+2)
  cost[i]=size;tokens[i]=token
 out=bytearray();i=0
 while i<n:
  k,gap=tokens[i]
  if gap:out.extend((k+125,gap))
  else:out.append(k);out.extend(s[i:i+k])
  i+=k
 out.append(0)
 return out
