.syntax unified
.cpu cortex-m0
.thumb

/* X5 S, M only. 0x08009FA8 saves LR. On return, the existing branch at
   0x0800A2AA enters the original formatter shared with Multi. */
.section .text.hook,"ax",%progbits
.global manual_read
.type manual_read,%function
.thumb_func
manual_read:
    bl camera_power
.size manual_read, .-manual_read

/* The power code increases as output decreases. Only the camera's local
   copy is bounded. Keep both original byte reads and never store to RAM. */
.section .text.clamp,"ax",%progbits
.type camera_power,%function
.thumb_func
camera_power:
    ldrb r1, [r1]          /* selected index, 0x20000112 */
    ldrb r0, [r0, r1]      /* power table, 0x20000135 */
    cmp  r0, #80           /* 1/256 */
    bls  1f
    movs r0, #80
1:  bx   lr
.size camera_power, .-camera_power
