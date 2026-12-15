/* Linked iT32R V1.02, all X5 mounts. The policy sets dark only in shoe
 * roles (single or master). A brand can be re-detected during resume.
 * Neither the LCD nor the charge indicator should depend on that byte.
 * All three entries preserve LR and use only caller-saved scratch registers. */
.syntax unified
.cpu cortex-m4
.thumb
.text
.equ policy,0x1000f900
.equ flags,0x2000009d
.equ sleep_base,0x200000a4  // r10 in the STOP loop, loaded at 0x0802ee3e
.equ attached,0x20000a23
.equ role,0x20000828
// Word-align the literal pool. Build omits these two linker padding bytes.
.space 2
.global resume_lcd
.thumb_func
resume_lcd:
    ldr r2, =policy
    ldrb r3, [r2,#5]        // A physical key or valid touch takes priority.
    cbnz r3, .Llight
    // STOP restores with interrupts masked. The policy writes dark as
    // 0/1 and probe as 0..30. Require both, even after an earlier probe.
    ldrb r3, [r2,#1]
    cbz r3, .Llight
    ldrb r2, [r2]
    cbz r2, .Llight
    b.w lcd_off
.Llight:
    b.w lcd_on

.global ready_led
.thumb_func
ready_led:
    ldr r2, =policy
    ldrb r2, [r2,#1]        // Include the final tick before returning to STOP.
    cbz r2, .Lready
    ldr r2, =flags
    ldrb r3, [r2]
    lsls r3, r3, #27        // Software display-off bit (bit 4).
    bmi .Lclear
    b .Lready

.global standby_led
.thumb_func
standby_led:
    // Only suppress the RTC pulse with an attached X5 in shoe roles.
    // Keep the OEM sampling loop, delay and final PB7 clear unchanged.
    ldrb.w r2, [r10,#(attached-sleep_base)]
    cmp r2, #1
    bne .Lready
    ldrb.w r2, [r10,#(role-sleep_base)]
    cbz r2, .Lclear
    cmp r2, #3
    bne .Lready
.Lclear:
    lsls r1, r1, #16        // Same mask transformation as native gpio_clear.
.Lready:
    b.w gpio_set            // Write BSRR once, bit 7 sets PB7, bit 23 clears it.
.ltorg
