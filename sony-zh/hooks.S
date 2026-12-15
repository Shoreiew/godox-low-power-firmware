.syntax unified
.cpu cortex-m4
.thumb
.macro start name
.global \name
.thumb_func
\name:
.endm
.section .text.hooks,"ax",%progbits
start original
 push.w {r0-r11,lr}
 b.w draw_resume
.section .guard,"ax",%progbits
// The native code has already masked interrupts. Exit via its regular cleanup
// before asserting the gate when the compensated reload would be zero.
start guard
 ldrh.w r0,[r11]
 cbnz r0,1f
 b.w cleanup
1:
#if IS_R
 str.w r10,[r6,#24]
#else
 str.w r9,[r6,#24]
#endif
 b.w gate_resume
// All 101 populated entries are preserved. Reject wrapped indices including OFF.
start normal
 cmp r3,#100
 bhi 2f
#if IS_R
 strb r3,[r4]
 ldrh.w r0,[r1,r3,lsl #1]
#else
 strb r3,[r6]
 ldrh.w r0,[r2,r3,lsl #1]
#endif
 b.w post
2: movs r0,#0
 b.w post
start multi
 cmp r0,#100
 bhi 2b
 rsb.w r0,r0,#100
 b.w multi_resume
#if !IS_R
.macro clamp name,reg,limit,resume
start \name
 rsb.w \reg,\reg,#\limit
 bic.w \reg,\reg,\reg,asr #31
 b.w \resume
.endm
clamp aux1,r0,80,return1
clamp aux2,r0,80,return2
clamp hss,r0,100,return3
#else
.section .sony,"ax",%progbits
// R Test8 single-head B0. Skip only mismatched power and FEC fields.
start fields
 ldrb r0,[r6,#7]
 cmp r0,#1
 bhi 3f
 ldr r12,=0x20000828
 ldrb.w r12,[r12]
 cmp r12,#0
 bne 3f
 ldr r12,=0x20000a23
 ldrb.w r12,[r12]
 cmp r12,#1
 bne 3f
 ldr r12,=0x20000afb
 ldrb.w r12,[r12]
 and r12,r12,#3
 cmp r12,#1
 bhi 3f
 cmp r12,r0
 beq 3f
 b.w skip_data
3: cbz r0,4f
 b.w nonzero
4: b.w zero
.ltorg
.section .mode,"ax",%progbits
start mode
 ldrb.w r11,[r5,#7]
 cmp r8,#3
 bne 5f
 cmp r11,#1
 bhi 5f
 ldrb.w lr,[r5,#0x22]
 tst lr,#12
 bne 5f
 ldr lr,=0x20000828
 ldrb.w lr,[lr]
 cmp lr,#0
 bne 5f
 ldrb.w lr,[r12]
 and lr,lr,#3
 cmp lr,#1
 bhi 5f
 b.w keep_mode
5: b.w apply_mode
.ltorg
#endif
