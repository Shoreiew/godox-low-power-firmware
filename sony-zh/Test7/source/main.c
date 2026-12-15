#include "it32_zoom_step.c"
#include "digits.h"
#include "wheel.h"
#include "slots.h"
static int menu6(Area *a){
 void *o=PTR(0x1000ff88);
 if(!M10||MEM8(0x20000be3)!=1||!MEM8(0x20000db4)||!o||PTR(0x1000fa78)||STATE->page||!stock_lv_obj_is_valid(o))return 0;
 *a=*(Area*)((U*)o+20);return 1;
}
void *boot6(void *p,unsigned n){
 for(unsigned i=0;i<96;i++)MEM8(0x1000f6c0+i)=0;
 return NATIVE(void*(*)(void*,unsigned),0x808e008)(p,n-0x348);
}
int draw6(void *obj,unsigned event,void *ctx){
 int rc=NATIVE(int(*)(void*,unsigned,void*),0x808c826)(obj,event,ctx);
 Area a;
 if(rc==1 && ctx && obj==top_layer() && menu6(&a)){
  fill(ctx,a,0x0841,8);Area t=a;t.y1+=15;
  label_font(ctx,t,MEM8(0x1000ff84)==165?"All-Shoot ON":"All-Shoot OFF",0x73ae,0x806ffd0);
  a.x1+=155;a.x2+=155;fill(ctx,a,0x18c3,8);a.y1+=15;label_font(ctx,a,"Step",65535,0x806ffd0);
 }
 if(rc==1 && ctx && obj==top_layer() && wheel_live())wheel_draw(ctx);
 return rc;
}
void touch6(void *d){
 uint8_t *level=(uint8_t*)d+14;
 Area a;int x=((int16_t*)d)[0],y=((int16_t*)d)[1];
 U *held=(U*)0x1000f71f;
 if(*held && (!*level||!menu6(&a)||x<165||y<a.y1||y>a.y2)){
  int open=!*level&&menu6(&a)&&x>=165&&y>=a.y1&&y<=a.y2;
  *held=0;
  if(open){
   NATIVE(void(*)(void*),0x8091000)(d);
   STATE->page=STEP;STATE->screen=active_screen();invalidate(top_layer());*level=0;return;
  }
 }
 if(*level&&menu6(&a)&&y>=a.y1&&y<=a.y2&&x>=165&&!STATE->pressed)*held=1;
 if(wheel_touch(((int16_t*)d)[0],((int16_t*)d)[1],!!*level)){*level=0;return;}
 NATIVE(void(*)(void*),0x8091000)(d);
}
void enc6(void *driver,void *data){
 if(wheel_live()&&!MEM16(0x1000fdd8)&&(*(volatile unsigned*)0x40020010&512)){
 int d=*(volatile int*)0x20000094;read_encoder_sample(driver,data,1);
 uint8_t *key=(uint8_t*)data+14;wheel_key(d,!!*key);*key=0;return;}
 W->panel=W->key=W->focus=0;
 NATIVE(void(*)(void*,void*),0x809647e)(driver,data);
}
