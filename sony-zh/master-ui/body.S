/* V100C/F. Re-enter the native B0 handler at its clamp for every valid
 * request and all non-local modes. When a connected local Multi packet
 * has no usable power, retain the lamp's setting (including raw 100).
 * Do not suppress valid subsequent changes, even after an invalid frame. */
.syntax unified
.cpu cortex-m4
.thumb
.section .text.body_multi,"ax",%progbits
.global body_multi
.thumb_func
body_multi:
 push {r1,r2}
#ifdef BODY_C
 mov r2,r6
#else
 mov r2,r7
#endif
 ldrb r0,[r2,#10]
 subs r1,r0,#20
 cmp r1,#70
 bls original_clamp
 ldrb r1,[r2,#1]
 and r1,r1,#7
 cmp r1,#2
 bne original_clamp
 ldrb r1,[r2]
 tst r1,#12
 bne original_clamp
 tst r1,#3
 beq original_clamp
 ldr r2,=lamp_power
 ldrb r2,[r2]
 subs r1,r2,#20
 cmp r1,#80
 bhi original_clamp
 mov r0,r2
 pop {r1,r2}
 b.w store_body
original_clamp:
 pop {r1,r2}
 cmp r0,#90
 b.w clamp_body
.ltorg
