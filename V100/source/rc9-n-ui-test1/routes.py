from bank import *
def routes(bank,p,state,stop,open_preset,picker):
 m=bank.m;b=bank.b
 f=get('F')
 ui=p['ui_busy']-2
 nav=p['navigate']&~1
 child=p['child']&~1
 # N parks Step directly, without building the drawer in between.
 a=only(b,f[0x96a0a:0x96a18])
 read_step=only(b,f[0x77abc:0x77ace])
 assert word(b,read_step+48)==ui
 mover=bank.at
 bank.store(asm(mover,f"""
 cmp r2,#48
 ble test_left
 cmp r1,#32
 bhs stay
 b.w {B+a+14:#x}
 test_left:
 cmn r2,#48
 bge stay
 cmp r1,#456
 blo stay
 ldrb r1,[r4,#12]
 cmp r1,#5
 bne stay
 ldr r1,={p['role']:#x}
 ldrb r1,[r1]
 cmp r1,#3
 bne stay
 strb r0,[r4,#14]
 movs r0,#1
 movs r1,#126
 bl {nav:#x}
 ldr r0,={ui:#x}
 ldrb r0,[r0,#7]
 cmp r0,#1
 bne done
 bl {state+B:#x}
 cbz r0,done
 movs r1,#5
 str r1,[r0,#8]
 done:
 pop.w {{r4-r8,pc}}
 stay:
 b.w {B+a-32:#x}
 """))
 hook(b,a,mover)
 # The four ports use a different Gr event owner. Reuse that single
 # entry and consume the parked route before asking LVGL to load a page.
 a=only(b,f[0x7c648:0x7c658])+16
 from refs import branch
 previous=branch(a,b)
 assert b[previous:previous+20]==f[0x95458:0x9546c]
 restore=bank.at
 bank.store(asm(restore,f"""
 push {{r4-r6,lr}}
 ldr r4,={ui:#x}
 ldrb r2,[r4,#7]
 cmp r2,#1
 bne done
 ldrb r2,[r4,#1]
 cbnz r2,done
 ldr r5,=0x1000fe84
 ldr r5,[r5]
 cbz r5,normal
 ldr r6,[r5,#108]
 cmp r6,#2
 beq resume
 cmp r6,#4
 beq resume
 cmp r6,#5
 bne normal
 resume:
 bl {B+stop:#x}
 movs r0,#0
 str r0,[r5,#108]
 str r0,[r5,#112]
 str r0,[r5,#124]
 cmp r6,#5
 bne preset
 movs r0,#6
 movs r1,#5
 bl {nav:#x}
 bl {B+read_step:#x}
 cbz r0,done
 movs r1,#5
 strb r1,[r0,#12]
 b done
 preset:
 movs r0,#5
 movs r1,#0
 bl {nav:#x}
 ldrb r0,[r4,#7]
 cmp r0,#5
 bne done
 ldr r0,[r4,#100]
 cbz r0,done
 mov.w r1,#-1
 bl {child:#x}
 cbz r0,done
 ldr r1,[r4,#140]
 cmp r0,r1
 bne done
 cmp r6,#4
 bne open_slot
 movs r1,#10
 bl {child:#x}
 cbz r0,done
 bl {B+picker:#x}
 b done
 open_slot:
 movs r1,#0
 bl {B+open_preset:#x}
 done:
 pop {{r4-r6,pc}}
 normal:
 movs r0,#5
 movs r1,#6
 pop.w {{r4-r6,lr}}
 b.w {B+previous:#x}
 """))
 hook(b,a,restore,'bl')
