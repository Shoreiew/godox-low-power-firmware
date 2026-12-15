#include "native.h"
#define TINT 0xfea0
#define DIM 0x73ae
static void invalidate(void *p){if(p)NATIVE(void(*)(void*),0x804e398)(p);}
static void refresh(void){invalidate(top_layer());}
// Wheel reserve bytes 80..84. Radio state starts at 85, touch hold at 95.
#define DIAL_TIME (*(volatile uint32_t *)0x1000f710)
#define DIAL_TAG MEM8(0x1000f714)
// Only consecutive single detents in the same numeric editor can accelerate.
// A batched hardware sample already represents multiple detents.
static int dial_delta(int d, unsigned field, unsigned linked){
 if(field<1 || field>3 || (d!=1 && d!=-1)){
  DIAL_TAG=0;
  return d;
 }
 unsigned now=lv_tick_get(), dt=now-DIAL_TIME;
 unsigned tag=field|(linked<<3)|((d<0)<<4), previous=DIAL_TAG;
 unsigned rate=0;
 if((previous&31)==tag && dt && dt<=70)rate=dt<=35?2:1;
 DIAL_TIME=now;
 DIAL_TAG=tag|(rate<<5);
 unsigned prior=previous>>5;
 return d*(1+(rate<prior?rate:prior));
}
#if IS_R
#include "digits.h"
static Area zoom_back_bounds(void){return (Area){177,1,223,28};}
static void draw_u_arrow(void *c,Area a,int unused){a.y1+=(a.y2-a.y1-20)/2;label_font(c,a,"\xee\x9a\x92",65535,0x8087910);}
#include "wheel.h"
#include "rslots.h"
void *startR(void *p,unsigned n){
 for(unsigned i=0;i<96;i++)MEM8(0x1000f6c0+i)=0;
 return NATIVE(void*(*)(void*,unsigned),0x80a8140)(p,n-96);
}
#else
#include "wheel_layout.h"
#define change10 NATIVE(void(*)(int,int),0x806f514)
#define start10 NATIVE(void(*)(void),0x807b6ac)
#define groups11 ((const char*)0x8088b42)
// The pinned Test7 encoder already limits samples to three detents.
void dialSingle(int d){change10(dial_delta(d,W->focus,0),0);}
#endif
// Bytes 73..79 are between the wheel and Test7's radio state. No new heap allocations.
_Static_assert(offsetof(Wheel,origin_cap)==72,"Wheel ABI");
#define FIELD MEM8(0x1000f709)
#define ARM MEM8(0x1000f70a)
#define SEL (*(volatile unsigned*)0x1000f70c)
#define DRAWER MEM8(0x20000db4)
static int here(void){return M10 && B10<=1 && DRAWER && MEM8(0x20000be3)==1 && MEM8(0x20000828)==3 && !STATE->page && !PTR(0x1000fa78) && !PTR(0x1000ffbc) && !MEM8(0x20000bde);}
static unsigned enabled(void){unsigned m=0; for(int i=1-B10;i<17;i++)if(!(W->p[i].power&128))m|=1u<<i;return m;}
static int tile(int x,int y){
 void *d=PTR(0x20000c88);if(!d || x<(IS_R?10:165) || x>309)return 0;
 uint8_t*o=NATIVE(void*(*)(void*,int),0x804cbc0)(d,0);if(!o)return 0;
 int top=((Area*)(o+20))->y1+162;if(IS_R&&x<155)return y>=top+81&&y<=top+151?3:0;return x>=165&&y>=top&&y<=top+70;
}
static char *decimal(char*t,unsigned n){if(n>=10)t=decimal(t,n/10);*t++='0'+n%10;*t=0;return t;}
#define LINK_ROWS 17
#define E ((LinkEdits*)0x1000f670)
#define MEMBERS SEL
#define EDIT_FIELD FIELD
#define ELIGIBLE enabled()
#define ZOOM_MASK 0x1fffeu
#define HAS_ZOOM(i) (i)
#define THIRDS MEM8(0x20000115)
#define CAP active_cap()
#define BOUND bound
static int ceiling(int p,int h){
 static const uint8_t steps[]={1,2,3,4,5,7,9,10,11,14,19,59};
 unsigned k=0;while(k<12&&steps[k]<h)k++;
 return MEM8(0x8061ff6+13*(bound(p/10,2,7)-2)+k);
}
#define LIMIT_N ceiling
#define store_row(i,a) write_row(i,(a).power,(a).count,(a).hz,(a).zoom)
static void write_row(int i,int p,int n,int h,int z){
 Pulse *r=W->p+i;
 if(r->power==p&&r->count==n&&r->hz==h&&(!i||STATE->zoom[i-1]==z))return;
 r->power=p;r->count=n;r->hz=h;
 if(i){
  if(STATE->zoom[i-1]!=z){STATE->zoom[i-1]=z;STATE->managed|=1u<<(i-1);}
  W->dirty|=1u<<(i-1);
 }
}
#define read_row(i) ((LinkRow){W->p[i].power,W->p[i].count,W->p[i].hz,(i)?STATE->zoom[(i)-1]:0})
#include "edit.h"
_Static_assert(sizeof(LinkEdits)<=80,"edit reserve");
void *start_edit(void*p,unsigned n){
#if IS_R
 return startR(p,n-80);
#else
 return NATIVE(void*(*)(void*,unsigned),0x806f6c4)(p,n-80);
#endif
}
static void sync_edit(void){
#if IS_R
 mirror10();
#else
 Pulse *p=W->p+1-B10;MEM8(0x1000ff34)=p->power&127;MEM8(0x20000ae0)=p->count;MEM8(0x20000ae2)=p->hz;
#endif
 refresh();
}
static void open_link(void){
 start10();W->press=W->key=W->panel=0;FIELD=1;SEL=0;zero_edits();
 for(int i=0;i<17;i++)E->base[i]=read_row(i);
 E->cursor=W->sel;refresh();
}
static void closeLink(void){
 if(B10<=1){undo_edits();if(M10&&MEM8(0x20000be3)==1)sync_edit();}
 DIAL_TAG=0; FIELD=ARM=W->press=W->key=0; SEL=0;refresh();
}
#define SHADE 0x18c3
#define LIT 0xfd20
#define BACK "\xee\x9a\x92"
static void keybox(void*c,int x,int y,int w,int h,const char*t,int on,uint32_t font){
 Area a={x,y,x+w-1,y+h-1};
 if(on==1 || on==2){fill(c,a,on==1?LIT:0x39e8,8);a.x1++;a.x2--;a.y1++;a.y2--;}
 fill(c,a,SHADE,7);a.y1=y+(h-*(const uint16_t*)(font+8))/2;
 label_font(c,a,t,on<0?0x94b2:on==1?LIT:65535,font);
}
static const char *const fields[]={"Power","Count","Freq","焦距"};
static void button(void*c,int x,int y,int w,int h,const char*t,int on){keybox(c,x,y,w,h,t,on,0x806ffd0);}
static void paint(void*c){
 char buf[12];unsigned m=enabled();fill(c,(Area){0,0,319,171},0,0);
 if(E->pane==PICK){
  for(int i=0;i<18;i++){
   int x=2+i%6*52,y=4+i/6*42;char n[2]={groups11[i],0};int live=(m>>i)&1,on=SEL>>i&1;
   if(i==17)keybox(c,x,y,50,40,BACK,0,0x8087910);
   else button(c,x,y,50,40,n,!live?-1:on);
   if(live)fill(c,(Area){x+41,y+5,x+45,y+9},on?LIT:0xb597,2);
   if(i==E->cursor)fill(c,(Area){x+12,y+36,x+37,y+37},65535,0);
  }
  button(c,8,134,217,33,fields[FIELD-1],0);button(c,232,134,80,33,"Clear",SEL?0:-1);
  for(int k=0;k<5;k++)for(int d=-1;d<=1;d+=2){int x=148+(4-k)*d;fill(c,(Area){x,148+k,x+1,149+k},65535,0);}
 }else if(E->pane==PARAM){
  for(int i=0;i<4;i++)button(c,6+158*(i%2),5+84*(i/2),150,78,fields[i],i+1==FIELD);
 }else{
  int any=pending(0)||pending(1),scope=E->scope,ok=enabled_field();
  button(c,5,3,66,31,"Reset",any?0:-1);button(c,76,3,174,31,"Groups",0);
  for(int k=0;k<5;k++)for(int d=-1;d<=1;d+=2){int x=194+(4-k)*d;fill(c,(Area){x,20-k,x+1,21-k},65535,0);}
  keybox(c,256,3,58,31,BACK,0,0x8087910);
  for(int j=0;j<2;j++){
   button(c,10+j*156,42,144,32,j?"Select":"All",scope==j?1:2);
   keybox(c,10+j*156,132,144,32,j?"+":"-",ok?0:-1,0x8078024);
  }
  button(c,5,83,84,40,fields[FIELD-1],0);
  button(c,228,83,87,40,"Apply",pending(scope)?2:-1);
  label_font(c,(Area){90,88,227,128},ok?edit_text(buf):"--",ok?65535:DIM,0x8078024);
 }
}
int liveDraw(void*o,unsigned event,void*c){
 int rc=NATIVE(int(*)(void*,unsigned,void*),IS_R?0x8097d14:0x8064820)(o,event,c);
 if(rc==1 && c && o==top_layer()){
  if(FIELD && here())paint(c);
#if IS_R
  else if(wheel_live())wheel_draw(c);
#endif
 }
 return rc;
}
static void item(int x,int y){
 if(E->pane==PICK){
  if(y>=130){if(x<228)E->pane=VALUE;else select_members(0);}
  else {unsigned i=bound((y-3)/42,0,2)*6+bound((x-1)/52,0,5);
   if(i==17){closeLink();return;}
   if(enabled()>>i&1){E->cursor=i;select_members(SEL^(1u<<i));}
  }
 }else if(E->pane==PARAM){FIELD=1+(x>=160)+2*(y>=86);E->pane=VALUE;}
 else if(y<38){if(x<74)undo_edits();else if(x<254)E->pane=PICK;else {closeLink();return;}}
 else if(y<79)E->scope=x>=160;
 else if(y>=128)offset_edit(x<160?-1:1);
 else if(x<90)E->pane=PARAM;
 else if(x>=228)commit_scope();
 sync_edit();
}
static void dial_link(int d,int click){
 if(E->pane==VALUE){if(d)offset_edit(dial_delta(d,FIELD,1));if(click){closeLink();return;}}
 else if(E->pane==PARAM){FIELD=1+(FIELD-1+d+4)%4;if(click)E->pane=VALUE;}
 else if(click){int i=E->cursor;if(i<17)select_members(SEL^(1u<<i));else if(i==17){closeLink();return;}else E->pane=VALUE;}
 else if(d){int i=E->cursor;do i=(i+(d<0?18:1))%19;while(i<17&&!(enabled()>>i&1));E->cursor=i;}
 sync_edit();
}
void liveTouch(void *data){
 uint8_t *level=(uint8_t*)data+14;int x=bound(((int16_t*)data)[0],0,319),y=bound(((int16_t*)data)[1],0,171),down=!!*level;
 if(down)DIAL_TAG=0;
 if(!here()){if(FIELD)closeLink();ARM=0;}
 else if(FIELD){
  if(down&&!W->press){W->press=1;W->x=x;W->y=y;W->moved=0;}
  else if(W->press){
   int dx=x-W->x,dy=y-W->y;
   if(W->moved!=2&&magnitude(dy)>=32&&magnitude(dy)>magnitude(dx))W->moved=3;
   if(down){
    if(W->moved!=3&&E->pane==VALUE&&W->y>=79&&W->y<128&&W->x>=90&&W->x<228&&magnitude(dx)>=16){offset_edit(bound(dx/16,-5,5));W->x=x;W->moved=2;sync_edit();}
    else if(!W->moved&&(magnitude(dx)>14||magnitude(dy)>14))W->moved=1;
   }else{
    W->press=0;
    if(W->moved==3){if(E->pane==PICK&&dy<=-32)E->pane=VALUE;else if(E->pane==VALUE&&dy>=32)E->pane=PICK;refresh();}
    else if(!W->moved&&magnitude(dx)<15&&magnitude(dy)<15)item(W->x,W->y);
   }
  }
  *level=0;return;
 }else if(down){
  if(!ARM){int hit=tile(x,y);ARM=hit?hit:2;W->x=x;W->y=y;}
  else if(magnitude(W->y-y)>12 ||magnitude(W->x-x)>12)ARM=2;
 }else if(ARM){int open=ARM==tile(x,y)?ARM:0;ARM=0;
#if IS_R
  if(open==3){NATIVE(void(*)(unsigned),0x80a6d6c)(5);*level=0;return;}
#endif
  if(open==1)open_link();
 }
#if IS_R
 if(wheel_touch(x,y,down)){*level=0;return;}
#endif
 NATIVE(void(*)(void*),IS_R?0x808abd8:0x806ef3e)(data);
}
void liveEncoder(void*d,void*data){
 if(FIELD&&!here())closeLink();
 if(W->key || !M10 || (!FIELD && DRAWER))DIAL_TAG=0;
 if(FIELD
#if IS_R
 ||(wheel_live()&&!MEM16(0x1000fdd8)&&(*(volatile unsigned*)0x40020010&512))
#endif
 ){
  int v=*(volatile int*)0x20000094;*(volatile int*)0x20000094=0;
  NATIVE(void(*)(void*,void*),IS_R?0x80979d8:0x806a1e0)(d,data);((int16_t*)data)[6]=0;
  uint8_t*k=(uint8_t*)data+14;
  if(*k)DIAL_TAG=0;
  if(FIELD){int click=!*k&&W->key;W->key=!!*k;if(click||v)dial_link(-bound(v,-3,3),click);}
#if IS_R
  else wheel_key(v,!!*k);
#endif
  *k=0;return;
 }
#if IS_R
 W->panel=W->key=W->focus=0;
#endif
 NATIVE(void(*)(void*,void*),IS_R?0x809f868:0x8086820)(d,data);
}
// Oversized glyphs remain raw, with a zero marker. Others use the existing
// 480-byte decompression scratch. Neither path allocates a drawing buffer.
const uint8_t *large_glyph(const void *font,unsigned cp){
 typedef const uint8_t *(*Reader)(const void*,unsigned);
 const uint8_t*p=NATIVE(Reader,IS_R?0x8047920:0x8047998)(font,cp);
 if(!p||!*p)return p?p+1:0;
#if IS_R
 extern const uint8_t *glyph_read(const void*,uint32_t);
 return glyph_read(font,cp);
#else
 return NATIVE(Reader,0x8086a84)(font,cp);
#endif
}
