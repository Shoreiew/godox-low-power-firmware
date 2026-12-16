.syntax unified
.cpu cortex-m4
.thumb
.text
.global restoreY
.thumb_func
restoreY:
 push {r0-r3,r4,lr}
 mov r0,r5
 mov r1,r4
 mov r2,r6
 bl refreshY
 mov r6,r0
 pop.w {r0-r3,r4,lr}
 ldrh r0,[r4,#20]
 subs r0,r7,r0
 b.w returnY
.section .text.pulseDrag,"ax",%progbits
.global pulseDrag
.thumb_func
pulseDrag:
 add r0,ip,r3
 ldrb r1,[r5,#23]
 bl pulse_slide
 b.w pulseResume
