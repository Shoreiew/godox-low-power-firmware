.syntax unified
.cpu cortex-m4
.thumb
.text
.global aux_guard
.thumb_func
aux_guard:
 // Sony M, on-camera auxiliary path only. R11 addresses the compensated
 // reload. The ordinary guard does not cover this BL. Its LR points to
 // the original post-pulse code. A zero reload must never assert PA0.
 ldrh.w r0,[r11]
 cbz r0,zero
 b.w original_aux
zero:
 b.w cleanup
