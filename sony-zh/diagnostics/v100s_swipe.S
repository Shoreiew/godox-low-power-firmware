.syntax unified
.cpu cortex-m4
.thumb
.section .text.swipe,"ax",%progbits

// Default bindings reproduce V100S Test1. The N router already has its own continuation.
#ifndef TOUCH_PTR
#define TOUCH_PTR 0x20000a2c
#define UNLOCK_FN 0x0801d14d
#define UI_BASE 0x200005e8
#define ROLE_PTR 0x2000038c
#endif
#ifndef CONTACT_ONLY
// Post-navigation continuation of the parked panel handler.
// r4 = UI, r6 = 2 (preset) or 4 (picker), stack = {r4-r6,lr}.
// The two modal trees cannot safely coexist with the outgoing Gr tree.
.global defer_panel
.thumb_func
defer_panel:
    ldrb r0, [r4,#7]
    cmp r0, #5
    bne return_to_caller
    ldrb r0, [r4,#1]
    cbz r0, return_to_caller
    ldrb r0, [r4,#12]
    cbz r0, return_to_caller
    ldr r0, [r4,#0x78]
    cbz r0, return_to_caller
    ldr r1, [r0,#8]
    ldr r2, =UNLOCK_FN
    cmp r1, r2
    bne return_to_caller
    ldr r1, [r0,#12]
    cbnz r1, return_to_caller
    // This one-shot is created with NULL user data. Never retain a UI pointer.
    str r6, [r0,#12]
    ldr r1, =on_unlock
    str r1, [r0,#8]
return_to_caller:
    pop {r4-r6,pc}

.global on_unlock
.thumb_func
on_unlock:
    push {r4-r6,lr}
    ldr r6, [r0,#12]
    movs r1, #0
    str r1, [r0,#12]
    ldr r1, =UNLOCK_FN
    str r1, [r0,#8]
    bl native_unlock
    // A long foreground stall can put the timer ahead of the animation.
    // In that case leave the drawer visible and let the next tap open a tile.
    cmp r6, #2
    beq verify_drawer
    cmp r6, #4
    bne return_to_caller
verify_drawer:
    ldr r4, =UI_BASE
    ldrb r0, [r4,#7]
    cmp r0, #5
    bne return_to_caller
    ldr r0, =ROLE_PTR
    ldrb r0, [r0]
    cmp r0, #3
    bne return_to_caller
    bl default_display
    cmp r0, #0
    beq return_to_caller
    ldr r1, [r0,#20]
    ldr r2, [r0,#24]
    orrs r1,r2
    bne return_to_caller
    ldr r0, [r0,#16]
    ldr r1, [r4,#0x64]
    cmp r0,r1
    bne return_to_caller
    // Resume the existing root, top child and tile checks. Same saved registers.
    b.w panel_checks
.ltorg

#endif

// The original two loads produce the touch driver for the scroll-throw store.
// LVGL has requested a reset by this point. Multi can have consumed a down
// sample before LVGL saw it. Cancel that contact too, preserving edit values.
.global end_contact
.thumb_func
end_contact:
    ldr r0, [r0]
    ldrb r2, [r0,#4]
    ldr r3, =0x1000fc14          // Panel.down, followed by mode, rev, owner
    cbnz r2, wait_up
    ldrb r2, [r3]
    cbnz r2, wait_up
    ldrb r2, [r3,#3]
    cmp r2,#3                   // Multi drawer tile press or drag
    blo resume_driver
wait_up:
    movs r2, #0
    strb r2, [r3]
    strb r2, [r3,#3]
    ldrb r2, [r0,#5]
    orr r2,r2,#10               // reset old object references and wait for release
    strb r2, [r0,#5]
resume_driver:
    ldr r0, [r0]
    bx lr
.ltorg

// During LVGL wait-for-release, continue polling the same touch driver.
// The held sample must reach LVGL without the Multi or Step preprocessor
// claiming it as a new contact on the destination page. Keep wheel unchanged.
.global input_gate
.thumb_func
input_gate:
    ldr r2, =TOUCH_PTR
    ldr r2, [r2]
    cmp r0, r2
    bne normal
    ldrb r2, [r0,#5]
    tst r2,#8
    bne.w native_read
normal:
    b.w input_chain
.ltorg
