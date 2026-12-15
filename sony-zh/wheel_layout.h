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
