/* Native R V1.02 register/stack contracts. All return addresses here are R. */
.syntax unified
.cpu cortex-m4
.thumb
.equ state,0x1000f900
.macro entry name
.section .text.\name,"ax",%progbits
.global \name
.type \name,%function
.thumb_func
\name:
.endm
entry e4_period
    push {r4,lr}
    bl energy_tick
    pop.w {r4,lr}
    ldr pc,=0x0802f22d
.ltorg
entry e4_due
    bl energy_foreground
    cmp r0,#1
    ldr pc,=0x0802f1fd
.ltorg
entry e4_packet
    push {r0-r3,r12,lr}
    add r0,sp,#24
    bl energy_packet
    pop.w {r0-r3,r12,lr}
    ldrb.w r0,[sp,#2]
    ldr pc,=0x080308d1
.ltorg
entry e4_accept_touch
    ldr r0,=state
    ldrb r1,[r0,#8]
    movs r2,#0
    strb r2,[r0,#8]
    cbz r1,1f
    ldr pc,=0x080169e3
1:  ldr pc,=0x08016a17
.ltorg
entry e4_touch_read
    ldr r0,=state
    movs r1,#0
    strb r1,[r0,#8]
    ldr pc,=0x08030895
.ltorg
entry e4_touch_irq
    ldr r2,=state
    it eq
    strbeq r0,[r2,#7]
    ldr r2,=0x20000b75
    ldrb r2,[r2]
    ldr pc,=0x080169b7
.ltorg
entry e4_b0
    push {r0-r3,r12,lr}
    mov r0,r4
    bl energy_camera
    pop.w {r0-r3,r12,lr}
    strb r7,[r6,#30]
    movs r2,#23
    ldr pc,=0x08028e51
.ltorg
entry e4_frame
    ldr r2,=0x200009ec
    ldr r3,=0x20000120
    ldrb r1,[r2]
    cmp r1,#2
    it ne
    ldrne r1,=0x20000b75
    mov.w r0,#0
    bx lr
.ltorg
.macro firing name,addr
entry \name
    push {r0,r1}
    ldr r0,=0x20000b46
    ldrb r1,[r0]
    eor.w r1,r1,#1
    cbnz r1,1f
    ldr r0,=state
    mov.w r1,#1
    strb r1,[r0,#3]
1:  pop {r0,r1}
    ldr pc,=\addr
.ltorg
.endm
firing e4_brand,0x08013945
firing e4_single,0x08018059
entry e4_fired
    ldr r0,=0x200009ed
    strb r5,[r0]
    bl energy_shutter
    ldr pc,=0x08016ac7
.ltorg
entry e4_mark_alarm
    strh r1,[r2,#16]
    ldr r0,[r0]
    ldr r1,[r0,#12]
    ldr pc,=0x0802386d
.ltorg
entry e4_account
    bl energy_alarm
    ldr pc,=0x0802ef63
.ltorg
entry e4_select
    push {r4,lr}
    bl 1f
    ldr r1,=state
    adds r2,r0,#1
    strb r2,[r1,#4]
    pop {r4,pc}
1:  ldr pc,=0x0801a199
.ltorg
entry e4_debounce
    ldr r1,=0x20000b75
    ldrb r1,[r1]
    cbnz r1,1f
    ldr r1,=0x20000828
    ldrb r1,[r1]
    cbz r1,2f
    cmp r1,#3
    beq 2f
1:  ldr pc,=0x08036be1
2:  bx lr
.ltorg
entry e4_decide
    bl energy_stop
    cmp r0,#1
    beq 1f
    cmp r0,#2
    beq 2f
    cmp r0,#3
    beq 3f
    ldrb r0,[r6]
    cmp r0,#1
    ldr pc,=0x0802ef29
1:  ldr pc,=0x0802f005
2:  ldr pc,=0x0802ef4d
3:  ldr pc,=0x0802ef07
.ltorg
entry e4_sampled
    cmp r4,#2
    blo 1f
    ldrb.w r0,[r9]
    cbnz r0,2f
    ldr r0,=0x20000828
    ldrb r0,[r0]
    cbz r0,3f
    cmp r0,#3
    bne 2f
3:  ldr r0,=state
    movs r1,#30
    strb r1,[r0]
    movs r1,#1
    strb r1,[r0,#1]
2:  ldr pc,=0x0802f005
1:  ldr pc,=0x0802eec3
.ltorg
entry e4_finish
    bl energy_restored
    ldr r0,=0x20000be1
    strb r5,[r0]
    ldr pc,=0x0802f0e3
.ltorg
entry e4_rtc_on
    ldr r1,=state
    ldrb r1,[r1,#2]
    cbz r1,1f
    movs r0,#41
    ldr pc,=0x0801a35b
1:  ldr pc,=0x08059e11
.ltorg
entry e4_rtc_off
    ldr r1,=state
    ldrb r1,[r1,#2]
    cbz r1,1f
    movs r0,#41
    ldr pc,=0x0801a335
1:  ldr pc,=0x0801ae55
.ltorg
entry e4_arm
    ldr r1,=state
    ldrb r1,[r1,#2]
    cbz r1,1f
    bx lr
1:  ldr pc,=0x08059d65
.ltorg
entry e4_wait
    ldr r2,=state
    ldrb r2,[r2,#2]
    cbz r2,1f
    push {r4,lr}
    mrs r4,primask
    cpsid i
    ldrh r2,[r6,#16]
    cbnz r2,2f
    bl 1f
2:  msr primask,r4
    pop {r4,pc}
1:  ldr pc,=0x0801a401
.ltorg
