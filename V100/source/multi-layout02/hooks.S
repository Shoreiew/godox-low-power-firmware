.syntax unified
.cpu cortex-m4
.thumb
.text
.global flush_entry,reset_heap,tx_native
.thumb_func
flush_entry:
 mov r1,sp
 b.w display
.thumb_func
reset_heap:
 push {r4,lr}
 bl legacy_init
 bl zero_pulses
 movw r1,#0xfbc0
 pop {r4,pc}
.thumb_func
tx_native:
 ldr r3,=0x20000035
 ldrb r3,[r3]
 b.w tx_tail
.ltorg
