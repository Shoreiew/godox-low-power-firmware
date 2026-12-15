/* Ordinary iT32 uses 25 main bytes and a checked 21-byte continuation.
   17 x 21 bits in 45 bytes. Byte 24 is invalid in a Gr modes word. */
typedef uint8_t U;
#define CALL(a) NATIVE(unsigned(*)(),a)
#define R32(a) (*(volatile unsigned*)(a))
static U* root6(unsigned i){return (U*)(0x1000fde0+40*i);}
int aux_multi(unsigned i,U*r,U*dst){
 if(!r[34]||r[34]>31)return 0;
 U *p=(U*)(0x800b010+48*(r[34]-1));
 unsigned h=CALL(0x80a84dc)(p,44);
 if(h==~0u)h--;
 if(R32(p)!=(0x53540200|i)||p[43]!=0x5c||R32(p+44)!=h)return 0;
 for(int j=0;j<4;j++)if(p[44+j]!=r[35+j])return 0;for(int j=0;j<21;j++)dst[j]=p[j+4];
 return 1;
}
static int is6(unsigned i){
 if(i>=8)return 0;
 U*r=root6(i);
 return (MEM8(0x1000fdc6)>>i&1)&&r[39]==165&&r[24]==0xba&&(r[33]&253)==0xd5;
}
static int decode6(unsigned i,int apply){
 U*r=root6(i),x[46];Pulse t[17];
 if(!aux_multi(i,r,x+24))return 0;
 for(int j=0;j<24;j++)x[j]=r[j];
 x[45]=0;
 for(int j=0;j<17;j++){
  unsigned k=j*21,off=k>>3,v=0;
  for(int l=0;l<4;l++)if(off+l<45)v|=(unsigned)x[off+l]<<(8*l);
  v=v>>(k&7)&2097151;
  t[j].hz=v%100+1;v/=100;t[j].count=v%100+1;v/=100;
  if(v>=162)return 0;
  t[j].power=20+v%81+(v>=81?128:0);limit10(t+j);
 }
 for(int j=0;j<16;j++){
  unsigned z=r[25+j/2]>>(4*(j&1))&15;
  if(z>9&&z!=15)return 0;
 }
 if(apply){
  for(int j=0;j<17;j++)W->p[j]=t[j];
  if(r[33]&2){
   STATE->managed=0;
   for(int j=0;j<16;j++){
    unsigned z=r[25+j/2]>>(4*(j&1))&15;
    STATE->zoom[j]=z==15?0:z;STATE->sent[j]=0;
    if(z!=15)STATE->managed|=1u<<j;
   }
  }
  W->sel=W->ready=1;W->dirty=65535;W->panel=W->focus=0;
  MEM8(0x20000af9)=(MEM8(0x20000af9)&~3)|2;mirror10();EX10(7)=0;invalidate(top_layer());
 }
 return r[33]&3;
}
unsigned fields6(unsigned i){
 if(!MEM8(0x1000fdc3))CALL(0x80a8332)();
 if(is6(i))return decode6(i,0);
 return CALL(0x8094436)(i);
}
unsigned apply6(unsigned i){
 if(!fields6(i))return 1;
 if(is6(i))return !decode6(i,1);
 U prev=MEM8(0x20000af9);
 if(M10)MEM8(0x20000af9)&=~3;
 unsigned result=CALL(0x80948bc)(i);
 if(result)MEM8(0x20000af9)=prev;
 return result;
}
unsigned save6(unsigned i,unsigned mask){
 if(!M10)return CALL(0x8094630)(i,mask);
 if(i>=8||(mask!=1&&mask!=3)||!CALL(0x809479a)())return 1;
 start10();
 U x[46],r[40];for(int j=0;j<46;j++)x[j]=0;
 for(int j=0;j<17;j++){
  Pulse p=W->p[j];limit10(&p);
  unsigned v=((p.power&127)-20+(p.power&128?81:0))*10000+(p.count-1)*100+p.hz-1;
  unsigned k=j*21;v<<=k&7;
  for(int l=0;l<4;l++)if((k>>3)+l<45)x[(k>>3)+l]|=v>>(8*l);
 }
 for(int j=0;j<40;j++)r[j]=j<24?x[j]:0;
 r[24]=0xba;r[33]=0xd4|mask;r[39]=165;
 if(mask&2)for(int j=0;j<16;j++)r[25+j/2]|=((STATE->managed>>j&1)?zoom_choice(j):15)<<(4*(j&1));
 if(MEM8(0x1000fdc4)>29&&CALL(0x8094246)(R32(0x1000fd3c)>>21&7,1))return 1;
 return CALL(0x8094832)(i,r,x+24);
}
