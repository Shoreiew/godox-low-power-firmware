.syntax unified
.cpu cortex-m4
.thumb
.section .text.slide_native,"ax",%progbits
.global slide_native
.thumb_func
// r0 new position, r2 previous, r1 current value. Keep single detents.
slide_native:
 subs r0,r0,r2
 cmp r0,#0
 ite lt
 rsblt r4,r0,#0
 movge r4,r0
 cmp r4,#3
 it hi
 lslhi r0,r0,#1
 adds r0,r1,r0
 cmp r0,#0
 it lt
 movlt r0,#0
 bx lr

// Gr: r1 is the current grid position, r2 the new input position. Return
// through the native conversion and cap, keeping small deltas one-to-one.
.section .text.gr_travel,"ax",%progbits
.global gr_thirds, gr_tenths
.thumb_func
gr_thirds:
 movs r4,#30
 b 1f
.thumb_func
gr_tenths:
 movs r4,#100
1:
 ldrb.w ip,[r5,r0]
 subs.w r2,r2,ip
 cmp r2,#0
 ite lt
 rsblt ip,r2,#0
 movge ip,r2
 cmp ip,#3
 it hi
 lslhi r2,r2,#1
 add r1,r2
 cmp r1,#0
 it lt
 movlt r1,#0
 // The Gr widget can still have its previous 30/100 range after a step
 // switch. Honor accelerated endpoints before the native power cap.
 ldr ip,=0x1000fbc0
 ldrb r2,[ip,#87]
 cmp r2,#8
 bne 2f
 ldrb r2,[ip,#81]
 cmp r2,#1
 it eq
 moveq r1,#0
 cmp r2,#2
 it eq
 moveq r1,r4
2:
 cmp r1,r4
 it gt
 movgt r1,r4
 cmp r4,#30
 beq.w grid_thirds
 b.w grid_tenths
