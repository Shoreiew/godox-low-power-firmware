"""One linked iT32R STOP session or timed LED call. Sensor and SPI inputs are simulated."""

import argparse
import hashlib
import json
import sys
import os
from pathlib import Path
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.arm_const import (
    UC_ARM_REG_LR as LR,
    UC_ARM_REG_PC as PC,
    UC_ARM_REG_R0 as R0,
    UC_ARM_REG_R10 as SL,
    UC_ARM_REG_R11 as FP,
    UC_ARM_REG_SP as SP,
    UC_ARM_REG_PRIMASK as MASK,
    UC_ARM_REG_C1_C0_2,
    UC_ARM_REG_FPEXC,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
os.environ["REPO"] = str(ROOT)
os.environ.setdefault("LAB", str(ROOT / "build/lcd"))
from lab import board  # noqa: E402
from it32r_standby import OUTPUT, PARENT, SONY, TEST1, BRANDS  # noqa: E402

P = 0x1000F900
FLAGS, JOB, REQUEST, ROLE = 0x2000009D, 0x20000AB9, 0x20000B72, 0x20000828
PORT_B, KEYS, PR, PWM, SR, DR = (
    0x40020410,
    0x40020810,
    0x40013C14,
    0x40010434,
    0x40013008,
    0x4001300C,
)
ENTRY, WAIT, END, STACK = 0x802EE18, 0x801A400, 0x811F000, 0x2001FBC0


def run(path, scenario, mount="S"):
    data = path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    brand = BRANDS[mount]
    fixed = sha == OUTPUT or (sha == TEST1 and mount == "S")
    if sha not in (PARENT, TEST1, OUTPUT):
        raise ValueError("Require pinned linked iT32R")
    if not __debug__:
        raise ValueError("Assertions required")
    assert hashlib.md5(data[:0xE1000]).digest() == data[0xE1000:0xE1010]
    assert hashlib.sha256(data[0xC1000:0xCB000]).hexdigest() == SONY
    assert int.from_bytes(data[4 * (16 + 23) : 4 * (16 + 24)], "little") == 0x8016A99
    role = 3 if scenario in ("master", "pulse-master") else 0
    b = board(1, scene=int(role == 3), mount=brand, v=97, path=path)
    u = b.u
    get = b.read
    u.mem_map(0xE000E000, 0x2000)
    u.reg_write(UC_ARM_REG_C1_C0_2, 0xF << 20)
    u.reg_write(UC_ARM_REG_FPEXC, 1 << 30)

    def put(addr, v, n=1):
        u.mem_write(addr, v.to_bytes(n, "little"))

    def hook(pc, cb, t=UC_HOOK_CODE):
        u.hook_add(t, cb, begin=pc, end=pc)

    def ret(cpu, *args):
        cpu.reg_write(PC, cpu.reg_read(LR))

    def step(start, end=END, reset=True):
        if reset:
            u.reg_write(SP, STACK)
            u.reg_write(LR, END | 1)
        try:
            u.emu_start(start | 1, end, count=2000000)
        finally:
            if u.reg_read(PC) != end:
                print(
                    "interrupted",
                    hex(start),
                    hex(u.reg_read(PC)),
                    hex(u.reg_read(LR)),
                    flush=True,
                )
        assert u.reg_read(PC) == end
        if end == END:
            assert u.reg_read(SP) == (
                STACK - 0x200 if start == 0x8016A98 else STACK
            ) and not u.reg_read(MASK)

    def emit(label):
        print(
            label,
            dict(
                role=get(ROLE),
                brand=get(0x200000BC),
                request=get(REQUEST),
                probe=get(P),
                dark=get(P + 1),
                carry=get(P + 2),
                grant=get(P + 5),
                active=get(P + 10),
                age=get(P + 16, 2),
                flags=hex(get(FLAGS)),
                job=hex(get(JOB)),
                enabled=get(0x200000A5) & 2,
                pwm=get(PWM, 4),
                lcd=list(map(hex, commands)),
                duty=duty,
                led=led,
                fire=fire,
            ),
            flush=True,
        )

    # Stop at the panel and power HAL boundaries. The decision, callback, SPI
    # parser, standby worker, display-on/off, PWM update and GPIO writes are ROM.
    for a in (
        0x8018864,
        0x803B98C,
        0x803B980,
        0x803EDE4,
        0x8036B70,
        0x801F180,
        0x8022E10,
        0x805780C,
        0x801B1C0,
        0x8031E38,
        0x80198A0,
        0x8020D08,
        0x801B73C,
        0x803DA28,
        0x803DA82,
        0x801F8F4,
        0x8059E10,
        0x8059D64,
        0x80579E4,
        0x803FE70,
        0x801A704,
        0x802F7C4,
        0x803D92C,
        0x803683C,
        0x8036C98,
        0x8034198,
        0x8030460,
        0x80304F4,
        0x803062C,
        0x80306E0,
        0x80307D4,
        0x8030584,
        0x801D790,
        0x8014F14,
        0x803197C,
        0x801E5B0,
        0x800D3D4,
        0x8030B10,
        0x803E570,
        0x803E678,
        0x8042EDC,
        0x8042F6C,
        0x804E320,
        0x801F198,
        0x80579A4,
        0x801AE54,
        0x8018200,
        0x80185E4,
        0x8014170,
        0x803E468,
        0x803E4EC,
        0x801F9EC,
        0x803B9A4,
    ):
        hook(a, ret)

    def zero(cpu, *args):
        cpu.reg_write(R0, 0)
        ret(cpu)

    hook(0x804E43C, zero)
    fire = []
    led = []
    commands = []
    duty = []
    tx = []
    history = []
    pending = 0

    def command(cpu, *args):
        commands.append(cpu.reg_read(R0))
        ret(cpu)

    def sync(cpu, pc, *args):
        fire.append(hex(pc))
        cpu.emu_stop()

    def ack(cpu, t, a, n, v, *_):
        nonlocal pending
        pending &= ~v

    def lamp(cpu, t, a, n, v, *_):
        if v & 0x800080:
            led.append((hex(cpu.reg_read(PC)), int(bool(v & 0x80))))

    hook(0x80318F8, command)
    hook(PWM, lambda cpu, t, a, n, v, *_: duty.append(v), UC_HOOK_MEM_WRITE)
    hook(0x40020418, lamp, UC_HOOK_MEM_WRITE)
    hook(PR, lambda *_: put(PR, pending, 4), UC_HOOK_MEM_READ)
    hook(PR, ack, UC_HOOK_MEM_WRITE)
    hook(DR, lambda cpu, t, a, n, v, *_: tx.append(v & 255), UC_HOOK_MEM_WRITE)
    for a in (0x8017D88, 0x8013944, 0x8018058, 0x801081C, 0x800ED10, 0x8012384):
        hook(a, sync)
    for a in (
        0x8028E4C,
        0x801CCC8,
        0x80A8294,
        0x802F004,
        0x802EFFE,
        0x8015604,
        0x80155D4,
    ):
        hook(a, lambda cpu, pc, *_: history.append(hex(pc)))
    u.ctl_remove_cache(0x8000000, 0x8120000)
    for a, v in [
        (0x20001650, 0x40003000),
        (0x2000167C, 0x40013000),
        (0x2000183C, 0x40000C00),
        (0x2000171C, 0x40000800),
        (0x200017AC, 0x40001000),
        (0x40021C10, 3),
        (KEYS, 0xFFFF),
        (PORT_B, 0x60),
        (SR, 2),
    ]:
        put(a, v, 4)
    for a, v in [
        (0x200000BC, brand),
        (0x200009F6, brand),
        (0x200000BD, role),
        (ROLE, role),
        (0x20000A23, 1),
        (0x20000A24, 3),
        (0x20000AFB, 1),
        (0x20000B85, 0),
        (0x20000B46, 1),
        (0x20000112, 0),
        (0x200000A1, 0),
        (0x200000A4, 12),
        (0x200000A5, 0),
        (0x200000A6, 0),
        (0x200000D4, 3),
        (0x200000D5, 7),
        (0x200000D6, 9),
        (0x200000D7, 10),
        (0x20001573, 0),
        (0x20001577, 1),
        (0x20001579, 0),
        (0x2000157A, 1),
        (FLAGS, 16),
        (JOB, 0),
        (REQUEST, 0),
        (0x20000B75, 0),
    ]:
        put(a, v)
    u.mem_write(P, bytes(20))
    put(P + 16, 4749, 2)
    put(P + 12, 9200, 4)
    put(P + 11, 1)

    def irq(bits, pins):
        nonlocal pending
        saved = u.context_save()
        pending = bits
        put(PORT_B, pins, 4)
        u.reg_write(SP, STACK - 0x200)
        u.reg_write(LR, END | 1)
        u.reg_write(MASK, 0)
        step(0x8016A98, reset=False)
        assert not pending
        u.context_restore(saved)

    def spi(packet):
        assert (
            len(packet) == 25
            and packet[0] == 0xB0
            and (sum(packet[:-1]) + 1) & 255 == packet[-1]
        )
        tx.clear()
        irq(64, 0x20)
        for byte in packet:
            put(SR, 3, 4)
            put(DR, byte, 4)
            step(0x8028304)
            put(SR, 2, 4)
        irq(64, 0x60)
        print("SPI", packet.hex(), bytes(tx).hex(), flush=True)
        assert tx == [0xB0] and not get(0x20000A05)

    def enter():
        step(ENTRY, WAIT)
        assert get(REQUEST) == 1 and not get(PWM, 4)
        print(
            "STOP",
            hex(u.reg_read(PC)),
            "age",
            get(P + 16, 2),
            "off",
            commands.count(40),
            "led",
            led,
            flush=True,
        )
        commands.clear()
        duty.clear()
        led.clear()

    def resume():
        # Return from the WFI stub. A saved RTC can mask the CPU at WFI.
        step(u.reg_read(LR) & ~1, reset=False)
        assert not get(REQUEST)

    def ready():
        put(0x20000B46, 1)
        put(0x20000ACC, 0)
        step(0x80186D0)
        step(0x801E850)

    def tick():
        step(0x803CB8A, 0x803CB8E)

    print("scenario", scenario, sha, mount, flush=True)
    if scenario.startswith("pulse"):
        # Isolate the RTC output call from the sampling loop and charging.
        put(0x20000A23, int(scenario != "pulse-detached"))
        if scenario == "pulse-receiver":
            put(ROLE, 4)
        u.reg_write(SL, 0x200000A4)
        u.reg_write(FP, 0x40020400)
        step(0x802EFA4, 0x802EFAC)
        suppress = sha == OUTPUT and scenario in ("pulse", "pulse-master")
        assert [v for _, v in led] == [int(not suppress)] and not fire
        step(0x802EFF6, 0x802EFFE)
        assert [v for _, v in led] == [int(not suppress), 0] and not fire
        print("PASS", scenario, mount, led)
        return
    enter()
    if scenario == "key":
        put(KEYS, 0xFFFD, 4)
        resume()
        put(KEYS, 0xFFFF, 4)
        ready()
        emit("key")
        assert (
            commands.count(41) == 2
            and get(PWM, 4) > 0
            and get(JOB) == 0xA7
            and not get(P + 16, 2)
            and led[-1][1] == 1
        )
    else:
        # In master mode also model a latched sync interrupt while still
        # asleep. The sync pin has returned high, and only select is low.
        bits = 0x60 if scenario == "master" else 0x40
        print("pending before wake", hex(bits), "request", get(REQUEST), flush=True)
        irq(bits, 0x20)
        assert get(P + 4) == 1 and get(0x20000AB8) == 1
        put(PORT_B, 0x60, 4)
        resume()
        ready()
        emit("probe")
        assert (
            get(P) == 30 and get(P + 1) == 1 and get(FLAGS) & 48 == 16 and get(JOB) == 0
        )
        assert get(0x200000BC) == brand and not fire
        assert (commands.count(41), get(PWM, 4), get(0x200000A5) & 2) == (
            (0, 0, 0) if fixed else (2, 28, 2)
        )
        assert led and led[-1][1] == int(not fixed)
        if fixed:
            assert not any(duty) and not any(level for _, level in led)
        frames = json.loads((HERE / "it32r_standby_frames.json").read_text())
        records = frames[mount]["frames"][f"{mount}-97"]
        spi(bytes.fromhex(records["idle"]))
        emit("inactive B0")
        assert get(P) == 4 and get(P + 10) == 0 and not get(JOB)
        if fixed:
            assert (
                not any(duty)
                and not commands.count(41)
                and not any(level for _, level in led)
            )
        if scenario == "idle":
            for _ in range(4):
                tick()
            ready()
            emit("last tick")
            if fixed:
                assert not any(duty) and not commands.count(41) and led[-1][1] == 0
            assert not get(P)
            enter()
            print("idle returned to STOP")
        else:
            commands.clear()
            duty.clear()
            led.clear()
            spi(bytes.fromhex(records["meter"]))
            emit("active B0")
            assert (
                get(P + 10) == 100
                and not get(P, 2)
                and get(JOB) == 0xA7
                and get(FLAGS) & 48 == 48
            )
            for _ in range(15):
                step(0x802F180)
            ready()
            emit("meter wake")
            assert (
                commands.count(41) == 2
                and get(PWM, 4) > 0
                and not get(FLAGS) & 48
                and led[-1][1] == 1
            )
    print("history", history)
    assert not fire
    print("PASS", scenario, "linked iT32R", mount)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("scenario", choices=[
        "idle", "meter", "master", "key", "pulse", "pulse-master",
        "pulse-detached", "pulse-receiver",
    ])
    parser.add_argument("--mount", choices=BRANDS, default="S")
    args = parser.parse_args()
    run(args.image, args.scenario, args.mount)
