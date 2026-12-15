typedef struct {uint8_t power,count,hz;} Pulse;
typedef struct {
 Pulse p[17];
 uint8_t ready,sel,focus,key,press,moved;
 int16_t x,y;uint16_t tick;
 unsigned dirty;uint8_t auto_mm,panel,origin,top,origin_cap;
} Wheel;
#define W ((Wheel*)0x1000f6c0)
_Static_assert(sizeof(Wheel)<=96,"wheel CCM");
#define M10 ((MEM8(0x20000af9)&3)==2)
#define B10 MEM8(0x200000c9)
#define ACC10 0xfd00
static int wheel_live(void){
 return M10 && MEM8(0x20000be3)==1 && MEM8(0x20000828)==3 && B10<=1 && !MEM8(0x20000db4) && !MEM8(0x20000bdd) && !MEM8(0x20000bde) && !MEM8(0x20000b86) && !MEM8(0x20000b70) && !MEM8(0x20000ab7) && !PTR(0x1000ffbc) && !STATE->page && !PTR(0x1000fa78);
}
static void limit10(Pulse *p){
 static const uint8_t bins[]={1,2,3,4,5,7,9,10,11,14,19,59,100};
 unsigned i=0;
 while(i<12 && p->hz>bins[i])i++;
 unsigned raw=bound(p->power&127,20,active_cap());
 p->power=(p->power&128)|raw;
 unsigned max=MEM8(0x8061ff6+13*(bound(raw/10,2,7)-2)+i);
 if(p->count>max)p->count=max;
}
static void clamp12(void);static void start10(void){
 if(W->ready && W->origin_cap!=active_cap())clamp12(); W->origin_cap=active_cap();if(!W->ready){
  for(int i=0;i<=16;i++){
   Pulse *p=W->p+i;
   unsigned v=MEM8(0x1000ff34);
   if(v<20||v>100)v=20;
   p->power=v|((i<1-B10 || i>=5-B10 || MEM8(0x20000b3b+i+B10)!=1)?128:0);
   p->count=bound(MEM8(0x20000ae0),1,100);
   p->hz=bound(MEM8(0x20000ae2),1,100);limit10(p);
  }
  W->sel=1;W->ready=1;W->dirty=0xffff;
 }
 if(!B10 && !W->sel)W->sel=1;
}
static void mirror10(void){
 unsigned mask=0;
 for(unsigned i=0;i<4;i++){
  unsigned on=!(W->p[i+1-B10].power&128);
  MEM8(0x20000b3c +i)=on;mask|=on<<i;
 }
 MEM8(0x200009fa)=mask;
 Pulse *p=W->p+1-B10;
 MEM8(0x1000ff34)=p->power&127;MEM8(0x20000ae0)=p->count;MEM8(0x20000ae2)=p->hz;
}
static int units12(int v){return MEM8(0x20000115)?(v*3+5)/10:v;}
static int raw12(int v){return MEM8(0x20000115)?third_to_deci(v):v;}
static void clamp12(void){
 if(!W->ready)return;
 for(unsigned i=0;i<17;i++)limit10(W->p+i);
 W->dirty=65535;
 if(M10 && MEM8(0x20000828)==3)mirror10();
}
static void change10(int d,int toggle){
 int s=W->sel,f=W->focus;Pulse *p=W->p+s;
 if(toggle)p->power^=128;
 else if(!f){
   int first=1-B10,n=17-first;
   W->sel=first+(s-first+n+bound(d,-16,16))%n;
 }else if(f==1)p->power=(p->power&128)|raw12(bound(units12(p->power&127)-d,units12(20),units12(active_cap())));
 else if(f==2)p->count=bound(p->count+d,1,100);
 else if(f==3)p->hz=bound(p->hz+d,1,100);
 else if(s){STATE->zoom[s-1]=bound(zoom_choice(s-1)+d,0,9);STATE->managed|=1u<<(s-1);}
 if(toggle||f){
  limit10(p);mirror10();
  if(s)W->dirty|=1u<<(s-1);
 }
 invalidate(top_layer());
}
static void close11(void){
 if(W->panel==2)W->sel=W->origin;
 W->panel=W->focus=W->key=W->press=0;
 invalidate(top_layer());
}
static int detail11(int x,int y,int down){
 int zoom=W->panel==2;
 if(!W->press){
  if(!down)return 1;
  W->press=1;W->moved=0;W->x=x;W->y=y;
  if(!zoom && y>=40)W->focus=x<160?2:3;
  invalidate(top_layer());
 }
 if(down){
  int dy=W->y-y,dx=x-W->x;
  if(zoom){
   if(magnitude(dy)>36 && magnitude(dy)>magnitude(dx)){
    W->top=bound(W->top+(dy>0?1:-1),1,15);W->sel=W->top;W->y=y;W->moved=1;invalidate(top_layer());
   }else if(magnitude(dx)>=24 && !W->moved){
    W->sel=W->top+(W->y>=101);W->moved=2;
   }
   if(W->moved==2 && magnitude(dx)>=24){
    change10(dx/24,0);W->x=x;
   }
  }else if(magnitude(dy)>=16 && W->y>=40){
   change10(dy/16,0);W->y=y;W->moved=1;
  }
 }else{
  W->press=0;
  if(!W->moved){
   if(W->y<40){if(zoom?(W->x>161&&W->x<239):W->x>251)close11();return 1;}
   if(zoom){
    int first=W->top;
    W->sel=first+(W->y>=101);
    if(W->x<103||W->x>266)change10(W->x<103?-1:1,0);else invalidate(top_layer());
   }else if(W->y<81||W->y>131)change10(W->y<81?1:-1,0);
  }
 }
 return 1;
}

static int adaptive_drag_power(int,int,int);
static int wheel_touch(int x,int y,int down){
 if(!wheel_live()){W->press=0;return 0;}
 start10();
 if(W->panel)return detail11(x,y,down);
 if(!W->press){
  if(!down||y<30||STATE->pressed)return 0;
  W->press=1;W->x=x;W->y=y;W->moved=0;
  if(x>=64 && y>=132){
   STATE->drag_x=x;
   STATE->drag_tick=lv_tick_get();
   STATE->drag_carry=units12(active_cap()-(W->p[W->sel].power&127));
   W->moved=2;W->focus=1;
  }else if(x<64||y<76)W->focus=0;
  else if((x>=114&&x<269)||!W->focus)W->focus=1;
  invalidate(top_layer());
 }
 if(W->x>=64&&W->y<76){
  if(!down){W->press=0;W->origin=W->sel;if(W->x<230){W->panel=1;W->focus=W->x<150?2:3;}else if(W->sel){W->panel=2;W->top=W->sel==16?15:W->sel;W->focus=4;}invalidate(top_layer());}return 1;
 }
 if(down){
  int d=W->x<64?(W->y-y)/30:(x-W->x)/14;
  if(W->moved==2){
    int dx=x-W->x;
    int old=W->p[W->sel].power;
    if(dx && old<128){
      int cap=active_cap();
      if(2*magnitude(dx)>=(uint16_t)(lv_tick_get()-STATE->drag_tick))STATE->drag_x-=dx;
      W->x=x;
      int next=20+adaptive_drag_power(x,cap-20,(152*(cap-20)+cap/2)/cap);
      if(next!=old)change10(units12(old)-units12(next),0);
    }
    return 1;
  }
  if(d){change10(d,0);W->moved=1;W->y=y;if(W->x>=64)W->x=bound(x,64,319);}
 }else{
  W->press=0;
  /* Release ends the gesture only. The dial stays assigned to power. */
  if(!W->moved){
   if(W->x<64){int d=W->y<75?-1:W->y>126?1:0;change10(d,!d);}
   else if(W->y>=76 && W->y<132 && (W->x<114||W->x>=269))change10(W->x<114?-1:1,0);
  }
 }
 return 1;
}
static void wheel_key(int d,int down){
 start10();unsigned now=lv_tick_get();
 if(d)change10(dial_delta(-bound(d,-3,3),W->focus,0),0);
 if(down){
  if(!W->key){W->key=1;W->tick=now;}
  else if(W->key==1&&(uint16_t)(now-W->tick)>=500){
    W->key=2;if(W->panel==1)W->focus=5-W->focus;else if(W->panel==2)return;else W->focus=W->focus>=3?0:W->focus+1;invalidate(top_layer());
  }
 }else{
  if(W->key==1){if(W->panel){close11();return;}if(W->focus)W->focus=0;else change10(0,1);invalidate(top_layer());}
  W->key=0;
 }
}
static void text10(void*c,int x,int y,int width,const char*t,unsigned color,unsigned font){
 label_font(c,(Area){x,y,x+width-1,y+49},t,color,font);
 if(font!=GRDIGITS && font!=0x8078da4)
  label_font(c,(Area){x+1,y,x+width,y+49},t,color,font);
}
static char *num10(char*b,int v){
 if(v>=1000)*b++='1';
 if(v>=100)*b++='0'+v/100%10;
 if(v>=10)*b++='0'+v/10%10;
 *b++='0'+v%10;*b=0;return b;
}
static const char groups11[]="MABCDEF0123456789";
static const char *mm11(unsigned s,char *buf){
 if(!s)return "--";
 unsigned z=zoom_choice(s-1);
 if(!z||z>9)return "AUTO";
 char*q=num10(buf,focal_steps[z].mm);*q++='m';*q++='m';*q=0;
 return buf;
}
static __attribute__((noinline)) void detail_draw11(void*c){
 char buf[12];
 if(W->panel==1){
  fill(c,(Area){0,0,319,171},0,0);
  fill(c,(Area){0,81,319,131},0x2945,0);
  draw_u_arrow(c,(Area){261,1,309,41},0);
  for(int i=0;i<2;i++){
   int x=50+i*112;
   unsigned color=W->focus==2+i?ACC10:65535;
   int en=MEM8(0x2000152c+MEM8(0x200000d8))==1;
   label_font(c,(Area){x,17,x+107,42},en?(i?"Hz":"Count"):(i?"\u9891\u7387":"\u6b21\u6570"),color,0x80651ac);
   Pulse *p=W->p+W->sel;
   num10(buf,i?p->hz:p->count);
   text10(c,x,90,108,buf,65535,GRDIGITS);
   for(int k=0;k<2;k++)for(int j=0;j<7;j++){
    int y=k?147-j:65+j;fill(c,(Area){x+54-j,y,x+54+j,y},color,0);
   }
  }
 }else{
  fill(c,(Area){0,29,319,171},0,0);draw_u_arrow(c,zoom_back_bounds(),0);
  int first=W->top;
  for(int j=0;j<2;j++){
   int y=30+j*71,g=first+j;
   fill(c,(Area){1,y,318,y+69},g==W->sel?ACC10:0,0);
   fill(c,(Area){3,y+2,316,y+67},0x18c3,0);
   fill(c,(Area){3,y+2,48,y+67},0x39c7,0);
   char name[2]={groups11[g],0};
   text10(c,4,y+18,43,name,0xced9,0x8078024);
   text10(c,51,y+18,43,"-",65535,0x8078024);
   text10(c,96,y+20,164,mm11(g,buf),65535,0x80747a8);
   text10(c,267,y+18,43,"+",65535,0x8078024);
   fill(c,(Area){49,y+62,49+29*zoom_choice(g-1),y+67},ACC10,0);
  }
 }
}

static __attribute__((noinline)) void wheel_draw(void*c){
 start10();
 if(W->panel){detail_draw11(c);return;}
 unsigned s=W->sel,f=W->focus;
 Pulse*p=W->p+s;
 int raw=p->power&127,v=(raw+9)/10;
 fill(c,(Area){0,28,319,171},0,0);
 fill(c,(Area){4,30,60,168},0x10a2,9);
 // Opaque 2px outline. Leave the roller surface visible inside.
 unsigned edge=f?0x8410:ACC10;
 fill(c,(Area){5,75,59,124},edge,0);
 fill(c,(Area){7,77,57,122},0x10a2,0);
 for(int j=-1;j<=1;j++){
   int a=(int)s+j;if(a<1-B10)a=16;if(a>16)a=1-B10;
   char name[2]={groups11[a],0};
   text10(c,4,j?86+45*j:83,57,name,j?0x94b2:65535,j?0x80679f0:a<=5?0x8078da4:0x8078024);
   fill(c,(Area){25,116+j*45,39,118+j*45},W->p[a].power&128?0x4208:ACC10,1);
 }
 char pair[16],mm[10];char*q=num10(pair,p->count);*q++=' ';*q++='-';*q++=' ';q=num10(q,p->hz);*q++=' ';*q++='H';*q++='z';*q=0;
 text10(c,65,41,162,pair,65535,0x806ac48);
 if(f==2||f==3){
  int mid=f==2?116:153;
  if(f==2&&p->hz>=10)mid-=6;
  if(f==3&&p->count>=10)mid+=6;
  fill(c,(Area){mid-10,66,mid+10,68},ACC10,1);
 }
 text10(c,232,42,86,mm11(s,mm),s?65535:0x8c71,0x80679f0);
 char b[8]={'/'};num10(b+1,1<<v);
 unsigned col=p->power&128?0x8c71:65535;
 int extra=v*10-raw;
 int width=23+25*(v==10?4:v>=7?3:v>=4?2:1);
 int left=191-23-(width-23)/2;
 text10(c,left,87,width+2,b,col,GRDIGITS);
 if(extra){char suffix[]={'+','0','.','0'+extra,0};text10(c,left+width+2,102,39,suffix,col,0x80651ac);}
 text10(c,64,89,43,"-",65535,0x8078024);text10(c,275,89,43,"+",65535,0x8078024);
 if(p->power&128){
   text10(c,74,137,232,"OFF",0x94b2,0x806ac48);return;
 }
 fill(c,(Area){76,147,306,154},0x4208,4);
 int x=76+(active_cap()-raw)*230/(active_cap()-20);
 fill(c,(Area){76,147,x+1,154},f==1?ACC10:0x8410,4);
 fill(c,(Area){x-6,141,x+6,160},f==1?65535:0xad55,5);
}
#define SEND10 NATIVE(void (*)(unsigned,unsigned,unsigned),0x8022dbc)
#define WAIT10 NATIVE(void (*)(unsigned),0x8036c28)
#define EX10(i) MEM8(0x1000f710+(i))
static int tx10(void){return MEM8(0x20000828)==3 && !(MEM8(0x200000a5)&128) && B10<=1;}
void multi_rf(unsigned force){
 if(!tx10()||!M10)return;
 start10();
 unsigned live=MEM8(0x200009f7);
 if(live && W->auto_mm!=live){
   W->auto_mm=live;
   for(unsigned i=0;i<16;i++)if((STATE->managed>>i&1)&&!zoom_choice(i)&&!(W->p[i+1].power&128))W->dirty|=1u<<i;
 }
 if(force||!EX10(7)||EX10(5)!=MEM8(0x20000829)||EX10(6)!=MEM8(0x2000082b)||EX10(8)!=B10){
  W->dirty=65535;EX10(5)=MEM8(0x20000829);EX10(6)=MEM8(0x2000082b);EX10(8)=B10;EX10(7)=EX10(9)=1;
 }
 for(unsigned i=0;i<16;i++){
  if(!(W->dirty>>i&1))continue;
  unsigned addr=(i+B10-(i>=6?16:0))&255;
  Pulse p=W->p[i+1];
  unsigned z=zoom_choice(i);
  unsigned mm=z&&z<=9?focal_steps[z].mm:MEM8(0x200009f7);
  unsigned values[]={p.power&128?255:p.power,p.count,p.hz,mm};
  for(int j=0;j<4;j++){
   if(!tx10()||!M10)return;
   if(j&&(p.power&128))break;
   if(j==3){
    if(!(STATE->managed>>i&1)||!mm)break;
    if(mm<24)values[3]=24;
   }
   SEND10(addr,j==3?0xb2:0xbd+j,values[j]);WAIT10(500);
  }
  W->dirty&=~(1u<<i);
 }
}
void multi_restore(void){
 W->panel=W->key=W->press=W->focus=0;
 if(!EX10(9)||!tx10()||M10)return;
 EX10(7)=EX10(9)=0;
 if(EX10(5)!=MEM8(0x20000829)||EX10(6)!=MEM8(0x2000082b)||EX10(8)!=B10)return;
 for(unsigned i=4;i<16;i++){
  unsigned addr=(i+B10-(i>=6?16:0))&255;
  unsigned mode=MEM8(0x1000ffa0+2*(i-4)),power=MEM8(0x1000ffa1+2*(i-4));
  if(!tx10()||M10)return;
  SEND10(addr,0xb1,1);WAIT10(200);
  if(!tx10()||M10)return;
  SEND10(addr,0xbc,mode==1&&power<=100?power:255);WAIT10(200);
 }
}
