.syntax unified
.cpu cortex-m4
.thumb
.section .text.sony,"ax",%progbits
.global request
.thumb_func
request:
 // The RC9 request filter has already saved r1/r2 and excluded the menu
 // and an active sender. A transition spans both LVGL animation and input
 // lock. Never start a second home screen while either flag is set.
 ldr r1, =ROLE_SCREEN
 ldrb r1, [r1,#1]
 cbnz r1, done
 ldr r1, =ROLE_SCREEN
 ldrb r1, [r1,#2]
 cbnz r1, done
 cmp r0, #2
 it ne
 strbne r0, [r2]
done:
 b.w resume
.ltorg

// This site is reached with input disabled and the old focus group cleared.
// Only retire children of the verified outgoing on-camera screen, leaving
// its root to RC9's usual auto-delete. Use RC9's fast transition (1 ms).
.global sender_load
.thumb_func
sender_load:
 cmp.w r10,#6
 bne legacy
 ldrb r1,[r5,#6]
 cbnz r1,legacy
 push {r4,r6,r7,lr}
 movs r0,#0
 bl active
 cbz r0,restore
 ldr r4,[r5,#0x40]
 cmp r0,r4
 bne restore
 mov.w r10,#0x7f
 movs r6,#128
clear:
 mov r0,r4
 mov.w r1,#-1
 bl child
 cbz r0,restore
 bl remove_obj
 subs r6,#1
 bne clear
restore:
 pop.w {r4,r6,r7,lr}
legacy:
 b.w build_gr
