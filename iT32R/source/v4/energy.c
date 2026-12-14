/* R V1.02. Derived from V1.18 policy.c, standby-fix and charge-standby.
 * D5 is the OEM's menu indirection, not a duration. The same elapsed time
 * survives foreground, camera probing and RTC maintenance. */
#include <stdint.h>
#define B(a) (*(volatile uint8_t*)(a))
#define H(a) (*(volatile uint16_t*)(a))
#define W(a) (*(volatile uint32_t*)(a))
#define ROLE B(0x20000828)
#define REQUEST B(0x20000b72)
#define SHUTDOWN B(0x20000b75)
#define FLAGS B(0x2000009d)
#define ALARM H(0x20000ac2)
#define STANDBY B(0x200009ec)
#define STOP_GUARD B(0x20000112)
#define JOB B(0x20000ab9)
#define SETTING(n) B(0x20001570U+(unsigned)B(n))
typedef struct{
    uint8_t probe,dark,carry,shutter,signal,grant,contacts,touch_irq,accepted,owner,active,selector;
    uint32_t elapsed;
    uint16_t ticks;
    uint8_t usb,waiting;
} Policy;
#define P ((volatile Policy*)0x1000f900u)
_Static_assert(sizeof(Policy)<=0x40,"policy window");
extern int idle_usb(void),idle_optical(void);
extern void camera4_note(void);
#define CALL(addr) ((void(*)(void))((addr)|1u))
static unsigned enter(void){
    unsigned mask;
    __asm volatile("mrs %0,primask\n cpsid i":"=r"(mask)::"memory");
    return mask;
}
static void leave(unsigned m){__asm volatile("msr primask,%0"::"r"(m):"memory");}
static int shoe(void){return ROLE==0||ROLE==3;}
static void clear_ages(void){
    P->elapsed=0;P->ticks=0;
    B(0x20000ab3)=0;H(0x20000ac0)=0;B(0x20000ab4)=0;
}
static void stop_carry(void){
    P->probe=P->dark=0;
    if(P->carry){
        P->carry=0;
        ((void(*)(unsigned))0x0801ae55)(0x2000165c);
    }
}
void energy_accept(void){
    unsigned m=enter();
    if(!SHUTDOWN){
        clear_ages();
        stop_carry();
        CALL(0x0802edc8)();
        if(FLAGS&16){JOB=0xa7;FLAGS|=32;}
    }
    leave(m);
}
static void camera_role(void){
    camera4_note();
    if(P->owner!=ROLE+1){
        P->owner=ROLE+1;P->active=0;P->contacts=0;
    }
}
void energy_camera(const uint8_t *packet){
    camera_role();
    if(!shoe()||SHUTDOWN)return;
    if(packet[8]&0x40){
        unsigned first=!P->active;
        P->active=100;
        if(first)energy_accept();
    }else{
        P->active=0;
        if(P->dark && P->probe>4)P->probe=4;
    }
}
void energy_shutter(void){
    if(P->shutter){
        P->shutter=0;
        if(shoe())energy_accept();
    }
}
static unsigned physical(void){
    /* R scan at 0x0801e124. The iT32 pins are different. */
    return ~W(0x40020810)&0x6002u;
}
static unsigned limit(void){
    unsigned screen=SETTING(0x200000d6);
    return (screen==2?120:screen==3?180:90)*50u+249;
}
static unsigned account(unsigned dt){
    unsigned selector=SETTING(0x200000d5);
    if(selector!=P->selector){P->selector=selector;P->elapsed=0;}
    /* Match the lamp system's actual code. No private timeout override. */
    if(!selector || selector>4 || SHUTDOWN || STOP_GUARD || idle_usb()){
        P->elapsed=0;
        return 0;
    }
    unsigned n=selector*30u*60u*50u;
    if(P->elapsed<n)P->elapsed+=dt;
    return P->elapsed>=n;
}
void energy_tick(void){
    unsigned m=enter();
    camera_role();
    if(P->probe)--P->probe;
    else if(P->carry)stop_carry();
    if(P->active)--P->active;
    if(idle_usb()){
        clear_ages();P->usb=1;
    }else{
        if(P->usb){P->usb=0;clear_ages();}
        if(physical() && B(0x20000078))clear_ages();
        account(1);
        if(idle_optical() || SETTING(0x200000d4))P->ticks=0;
        else if(shoe()&&!SHUTDOWN&&!STOP_GUARD && STANDBY!=2 &&
                !(ROLE==3 && (B(0x200000a6)&128)) && P->ticks<limit())P->ticks++;
    }
    /* Keep the native minute/fraction diagnostics coherent. */
    B(0x20000ab3)=P->elapsed/3000;
    H(0x20000ac0)=P->elapsed%3000;
    leave(m);
}
unsigned energy_foreground(void){
    unsigned m=enter();
    int due=account(0);
    if(due)clear_ages();
    leave(m);
    return due;
}
unsigned energy_request(void){
    unsigned m=enter();
    if(!SHUTDOWN){
        if(idle_usb()||idle_optical()){
            if(idle_usb())clear_ages();
            P->ticks=0;REQUEST=0;
        }else if(shoe() && STANDBY!=2){
            if(!SETTING(0x200000d4) && !STOP_GUARD && !P->probe && P->ticks>=limit()){
                STANDBY=0;REQUEST=1;
            }
        }
    }
    if(REQUEST){P->active=P->signal=P->grant=P->touch_irq=0;}
    leave(m);
    return REQUEST;
}
static unsigned contacts(const uint8_t *p){
    unsigned before=P->contacts,n=p[2];
    if(!n){P->contacts=0;return before;}
    if(n>2)return 0;
    unsigned down=0,up=0;
    for(unsigned i=0;i<n;i++){
        const uint8_t *q=p+3+6*i;
        unsigned id=q[2]>>4,event=q[0]>>6;
        if(id>1 || ((q[0]&15)*256u+q[1])>=172 || ((q[2]&15)*256u+q[3])>=320)continue;
        if(event==0||event==2)down|=1u<<id;
        if(event==1)up|=(1u<<id)&before;
    }
    P->contacts=down|(before&~up);
    return down|up;
}
void energy_packet(const uint8_t *p){
    if(contacts(p)){P->accepted=1;energy_accept();}
}
unsigned energy_stop(void){
    if(SHUTDOWN)return 0;
    unsigned key=physical();
    if(key){((void(*)(int))0x08036be1)(10);key&=physical();}
    if(P->touch_irq){
        P->touch_irq=0;
        if(!key){
            uint8_t data[15];
            if(!((int(*)(int,int,void*,int))0x0803ede5)(0,1,data,15))key=contacts(data);
        }
    }
    if(key){
        clear_ages();P->grant=1;P->carry=0;P->contacts=0;
        return 1;
    }
    if(idle_usb()){
        clear_ages();P->usb=1;P->grant=P->carry=0;
        return 1;
    }
    unsigned edge=P->signal;P->signal=0;
    if(ALARM){P->carry=0;return 2;}
    if(!shoe())return 0;
    if(edge==1 && !B(0x20000ab2)){
        P->probe=30;P->dark=P->carry=1;P->grant=0;
        return 1;
    }
    return 3;
}
void energy_alarm(void){
    if(!ALARM)return;
    ALARM=0;
    if(!SHUTDOWN && account(50)){
        clear_ages();CALL(0x080229e8)();
    }
}
void energy_restored(void){
    if(P->grant){P->grant=0;JOB=0xa7;}
    else if(!SHUTDOWN && (P->dark||P->usb)){
        FLAGS=(FLAGS|16)&~32u;JOB=0;
    }
}
