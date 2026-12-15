"""iT32 V1.18 + its own embedded Sony adapter. Use only the pinned release or its diagnostic overlay."""

import hashlib
import os
import struct
import sys
from collections import Counter, deque
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab import board
from pins_diagnostic import IT as CANDIDATE
from unicorn import (
    UC_ARCH_ARM,
    UC_HOOK_CODE,
    UC_HOOK_MEM_READ,
    UC_HOOK_MEM_WRITE,
    UC_MODE_MCLASS,
    UC_MODE_THUMB,
    Uc,
)
from unicorn.arm_const import UC_ARM_REG_LR as LR
from unicorn.arm_const import UC_ARM_REG_PC as PC
from unicorn.arm_const import UC_ARM_REG_PRIMASK as MASK
from unicorn.arm_const import UC_ARM_REG_R0 as R0
from unicorn.arm_const import UC_ARM_REG_SP as SP

PATH = Path(os.environ["OUT"]) / "iT32/iT32_V1.18.bin"
ORIGINAL = "3a1f360d00064bb645ec6fee0e6b09741e436c1cc6f065c816b680e39d41673a"
ROM = PATH.read_bytes()

SHA = hashlib.sha256(ROM).hexdigest()
if not __debug__ or SHA not in (ORIGINAL, CANDIDATE):
    raise ValueError("Check iT32 image and disable Python optimization")
assert hashlib.md5(ROM[:0xE1000]).digest() == ROM[0xE1000:0xE1010]
RX, EXTI = 0x8028348, 0x801686C
SR, DR, PR, PINS = 0x40003808, 0x4000380C, 0x40013C14, 0x40020810
VALUE, MODE, READY = 0x1000FF20, 0x20000AF9, 0x20000B44
SYSTICK, LOAD = 0xE000E010, 0xE000E014
M, TTL, SAMPLE, CLOSE, B0 = 0x8010888, 0x800ED1C, 0x8018A80, 0x801C1EC, 0x801CD24
STEPS = (100, 97, 93, 90, 87, 83, 80, 77, 73)


def packet(msg):
    return msg + bytes([(sum(msg) + 1) & 255])


def hook(u, kind, a, f):
    u.hook_add(kind, f, begin=a, end=a)


def bypass(cpu, *_):
    cpu.reg_write(PC, cpu.reg_read(LR))


class Adapter:
    def __init__(self, bitbang=False, adapter=ROM[0xC1000:0xCB000]):
        self.cpu = x = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        for p, n in (
            (0x8000000, 0x20000),
            (0x20000000, 65536),
            (0x40000000, 0x30000),
            (0x48000000, 0x10000),
            (0xE000E000, 4096),
        ):
            x.mem_map(p, n)
        x.mem_write(0x8002000, adapter)
        # Physical bus select, command write, delays, deselect. Clock in each
        # returned bit via PB5 using the original Thumb bit-reading loop.
        for a in (0x80089D2, 0x8008A10):
            hook(x, UC_HOOK_CODE, a, bypass)
        if not bitbang:
            for a in (0x800827E, 0x8008258, 0x8008198):
                hook(x, UC_HOOK_CODE, a, bypass)
        self.bits = deque()

        def gpio(cpu, t, a, *_):
            bit = (
                self.bits.popleft()
                if cpu.reg_read(PC) == 0x8004348 and cpu.reg_read(R0 + 1) == 32
                else 0
            )
            cpu.mem_write(a, struct.pack("<I", bit << 5))

        hook(x, UC_HOOK_MEM_READ, 0x48000410, gpio)
        self.wr(0x15E, 1)
        self.wr(0x16D, 16)

    def wr(self, p, v):
        self.cpu.mem_write(0x20000000 + p, bytes([v]))

    def read(self, p, n):
        return bytes(self.cpu.mem_read(0x20000000 + p, n))

    def call(self, a):
        x = self.cpu
        x.reg_write(SP, 0x2000F000)
        x.reg_write(LR, 0x8001001)
        x.emu_start(a | 1, 0x8001000, count=450000)
        assert (
            x.reg_read(PC) == 0x8001000
            and x.reg_read(SP) == 0x2000F000
            and not x.reg_read(MASK)
        ), (hex(a), hex(x.reg_read(PC)), hex(x.reg_read(LR)))
        return x.reg_read(R0)

    def receive(self, reply):
        self.bits = deque((v >> n) & 1 for v in reply for n in range(7, -1, -1))
        status = self.call(0x80085EC)
        assert not self.bits and self.read(0x379, 23) == reply[:23]
        return status

    def exchange(self, reply):
        assert self.receive(reply) == 0
        self.wr(0x15E, 2)
        self.wr(0x186, 32)
        self.call(0x8009FA8)
        self.call(0x8009C6C)
        return self.read(0x400, 80), self.read(0x3A8, 24)


class Flash:
    def __init__(self, bitbang=False, path=PATH, adapter=ROM[0xC1000:0xCB000]):
        self.s = Adapter(bitbang, adapter)
        self.b = b = board(0, v=100, path=path)
        self.u = u = b.u
        b.native_delay = True
        self.tx = bytearray()
        self.hits = []
        self.loads = []
        self.pending = 0
        self.spins = self.delay = 0
        for p, v in [
            (0x200000C9, 0),
            (0x20000115, 1),
            (0x20000AFA, 1),
            (0x20000AF6, 100),
            (0x1000FDA2, 100),
            (0x200000A4, 12),
            (0x200000A5, 2),
        ]:
            b.set(p, v)
        for p, v in [
            (0x200016D8, 0x40000C00),
            (0x20001638, 0x40003800),
            (PINS, 0x3000),
            (0x40020410, 0),
            (0x2000160C, 0x40003000),
            (0x20001564, 0x40012000),
            (0x2000159C, 0x20002000),
        ]:
            self.put(p, v)
        u.mem_write(0x1000FA38, b"\xff" * 6 + b"\x00\x00")
        u.mem_map(0xE000E000, 0x1000)

        def ack(cpu, t, a, n, v, d):
            self.pending &= ~v

        def new_reload(cpu, t, a, n, v, d):
            self.loads.append(v)
            self.spins = self.delay

        def clock(*_):
            ready = b.read(LOAD, 4) and self.spins == 0
            self.put(SYSTICK, 0x10005 if ready else 5)
            if self.spins:
                self.spins -= 1

        hook(
            u, UC_HOOK_MEM_WRITE, DR, lambda cpu, t, a, n, v, d: self.tx.append(v & 255)
        )
        hook(u, UC_HOOK_MEM_READ, SYSTICK, clock)
        hook(u, UC_HOOK_MEM_WRITE, LOAD, new_reload)
        hook(u, UC_HOOK_MEM_READ, PR, lambda *_: self.put(PR, self.pending))
        hook(u, UC_HOOK_MEM_WRITE, PR, ack)
        for a in (0x801963C, 0x80194C0):
            hook(u, UC_HOOK_CODE, a, bypass)  # ADC stop / restart HAL
        for a in (
            0x80139DC,
            M,
            0x8013E14,
            TTL,
            0x8017F24,
            0x8028528,
            B0,
            SAMPLE,
            CLOSE,
        ):
            hook(u, UC_HOOK_CODE, a, lambda cpu, pc, *_: self.hits.append(pc))
        u.ctl_remove_cache(0x8000000, 0x8120000)
        self.adc(495)

    def put(self, p, v):
        self.u.mem_write(p, struct.pack("<I", v))

    def adc(self, v):
        self.u.mem_write(
            0x200014CC, struct.pack("<6I", 1600, 1500, v * 4, 1600, 1650, 1550) * 4
        )
        self.u.mem_write(0x20000B42, struct.pack("<H", v))

    def feed(self, msg, sr=3):
        self.tx.clear()
        for v in msg:
            self.put(SR, sr)
            self.put(DR, v)
            self.b.call(RX)
            self.put(SR, 2)
        assert not self.u.reg_read(MASK) and self.u.reg_read(SP) == 0x2001FBC0
        return bytes(self.tx)

    def sync(self, pr=0x8000, pins=0x3000):
        self.pending = pr
        self.put(PINS, pins)
        self.b.call(EXTI)
        assert (
            not self.pending
            and not self.u.reg_read(MASK)
            and self.u.reg_read(SP) == 0x2001FBC0
        )

    def report(self):
        self.hits.clear()
        self.loads.clear()
        code = self.b.get(VALUE)
        d = self.feed(b"\xd0")
        assert (
            len(d) == 24
            and d[-1] == (sum(d[:-1]) + 0xD1) & 255
            and d[14] == min(code, 80)
        ), (code, d.hex())
        c, p = self.s.exchange(d)
        assert len(c) == 80 and p[0] == 0xB0 and p[8] & 64
        assert self.feed(packet(p)) == b"\xb0" and self.hits == [0x8028528, B0], (
            self.hits
        )
        assert self.b.get(VALUE) == code and self.b.get(MODE) & 3 == 1
        return d, c, p

    def arm(self, hss):
        msg = packet(bytes([0xB6, hss, 0, 32, 33, 34, 35, 0]))
        assert self.feed(msg) == b"\xb6" and self.b.get(0x20000B4A) == 10 + 16 * hss, (
            hss,
            self.b.get(0x20000B4A),
        )

    def shoot(self, hss):
        self.hits.clear()
        self.loads.clear()
        self.arm(hss)
        self.sync()
        assert self.hits == [0x8017F24, 0x80139DC, M, SAMPLE, CLOSE], list(
            map(hex, self.hits)
        )
        assert self.loads and all(0 < val < 1 << 24 for val in self.loads)
        return tuple(self.loads)


def matrix(f):
    # Select each value from the screen, including controls outside the clamp.
    b = f.b
    count = Counter()
    frames = {}
    timing = {}
    skipped = 0
    for code in STEPS:
        if code != STEPS[0]:
            b.tap(285, 66)
        assert b.get(VALUE) == code, (code, b.get(VALUE))
        for row, slow, hss, adc in product(
            (0, 1), (0, 1), (0, 1), (495, 0, 1, 350, 450, 500, 550)
        ):
            b.set(READY, 1)
            f.adc(adc)
            b.set(0x20000B7F, row)
            b.set(0x200000BB, slow)
            d, c, p = f.report()
            assert b.get(0x200000BB) == slow and b.get(0x20000B7F) == row
            f.delay = (0, 1, 4)[count[code] % 3]
            t = f.shoot(hss)
            assert b.get(VALUE) == code and b.get(0x20000B42, 2) == adc
            scale = 56 if slow else 168
            if adc == 495 and not row and not slow and not hss:
                frames[code] = (d, c, p)
                timing[code] = t[1] // scale
                print(
                    "M",
                    code,
                    "D0",
                    d.hex(),
                    "Sony",
                    c.hex(),
                    "B0",
                    p.hex(),
                    "LOAD",
                    t,
                    flush=True,
                )
            if hss:
                assert len(t) == 82 and t[0] == 9300 * scale, (
                    code,
                    row,
                    slow,
                    adc,
                    len(t),
                    t[:3],
                )
            else:
                assert t[0] == 100 * scale
                if adc == 495:
                    goal = b.read(0x809C274 + 224 * row + 2 * (100 - code), 2)
                    assert t == (100 * scale, goal * scale), (code, row, slow, t, goal)
                if adc == 0:
                    assert len(t) == 1
                if len(t) == 1:
                    skipped += 1
            count[code] += 1
        b.set(0x200000BB, 0)
        b.set(READY, 1)
        f.adc(495)
    for i in range(3):
        assert len({frames[k][i] for k in STEPS[:7]}) == 1
    assert frames[77][0] != frames[80][0] and frames[77][1] != frames[80][1]
    assert [timing[k] for k in STEPS[:6]] == [14, 16, 17, 18, 20, 21]
    print(
        "PASS matrix",
        sum(count.values()),
        "events",
        dict(count),
        "no second reload",
        skipped,
        "normal timing",
        timing,
    )


def menu(f):
    from uiscan import drawer

    b = f.b
    n = switches = 0
    for route in [STEPS[1:] + STEPS[-2::-1]] * 2:
        for code in route:
            b.tap(285 if b.get(VALUE) > code else 35, 66)
            assert b.get(VALUE) == code, (code, b.get(VALUE))
            if code in (97, 87):
                for mode in (2, 0, 1):
                    drawer(b, 0)
                    b.call(0x8053D5A, 0)
                    b.settle(3)
                    b.tap(232, 121)
                    b.call(0x8053D5A, 0)
                    b.settle(3)
                    for _ in range(4):
                        if not b.get(0x20000DB4):
                            break
                        b.drag(155, 150, 155, 2)
                        b.settle(5)
                    b.call(0x8053D5A, 0)
                    b.settle(5)
                    assert not b.get(0x20000DB4) and not b.get(0x20000BE3)
                    d = f.feed(b"\xd0")
                    c, p = f.s.exchange(d)
                    assert d[2] & 3 == mode and f.feed(packet(p)) == b"\xb0"
                    assert b.get(MODE) & 3 == mode and b.get(VALUE) == code
                    switches += 1
            for hss in (0, 1):
                b.set(READY, 1)
                f.report()
                f.shoot(hss)
                n += 1
            b.set(READY, 1)
            assert b.get(VALUE) == code
        b.heap("back to 100")
    print("PASS menu", switches, "mode switches", n // 2, "touch changes", n, "events")


def faults(f):
    b = f.b
    for code in (100, 97, 93, 90, 87, 83):
        if code != 100:
            b.tap(285, 66)
        assert b.get(VALUE) == code
        d, c, p = f.report()
        for sr in (1, 131, 129, 3):
            # Captured writes only. SR forces the actual TXE / BSY polling paths.
            assert f.feed(b"\xd0", sr) == d
        old = f.s.read(0x390, 24)
        assert f.s.receive(d[:-1] + bytes([d[-1] ^ 1])) == 1 and old == f.s.read(
            0x390, 24
        )
        f.s.wr(0x15F, 1)
        f.s.call(0x80085EC)
        f.s.wr(0x15F, 0)
        assert f.s.receive(d) == 0
        for msg in [p, bytes.fromhex("b600002021222300")]:
            f.hits.clear()
            assert not f.feed(msg + bytes([(sum(msg) + 2) & 255])) and not f.hits
            assert f.feed(packet(msg)) == msg[:1]
        for k in (
            "single",
            "repeat",
            "disabled",
            "high",
            "selected",
            "pc13",
            "noB6",
            "final",
        ):
            for a in (READY, 0x20000B3C, 0x20000B3D):
                b.set(a, int(k != "disabled"))
            f.put(0x40020410, 0x8000 if k == "high" else 0)
            f.hits.clear()
            f.loads.clear()
            if k not in ("repeat", "noB6"):
                f.arm(0)
            f.sync(
                0xA000 if k == "pc13" else 0x8000, 0x1000 if k == "selected" else 0x3000
            )
            if k in ("repeat", "disabled", "high", "noB6"):
                assert not f.loads
            else:
                assert len(f.loads) == 2 and f.loads[-1] > 0 and CLOSE in f.hits
        assert b.get(VALUE) == code
        print("PASS SPI recovery, bad checksums, aborted read, EXTI variants", code)


if __name__ == "__main__":
    print("iT32", SHA, "X5 S", hashlib.sha256(ROM[0xC1000:0xCB000]).hexdigest())
    tests = {"matrix": matrix, "menu": menu, "faults": faults}
    for name in sys.argv[1:] or tests:
        tests[name](Flash())
