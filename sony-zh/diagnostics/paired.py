"""Relay frames from V100S after hotshoe requests into three live iT32 FIFO parsers."""

import argparse
import sys
from pathlib import Path

# Standalone entry points also work with an empty PYTHONPATH.
base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base), str(base.parent / "V100/source/multi-layout02")]
import link_steps_v as link
import receive as arm

from it32_replay import (
    MASK,
    MODE,
    PATH,
    R0,
    READY,
    SHA,
    UC_HOOK_CODE,
    UC_HOOK_MEM_READ,
    bypass,
    hook,
)
from v100s_guard import digest
from v100s_replay import CTRL, PANEL, ROLE, Station

MULTI = 0x8031650
MANUAL = 0x803121C


class Remote:
    def __init__(self, group):
        self.u = u = arm.board(PATH)
        self.fifo = []
        self.trigger = []
        for a in (0x803E508, 0x803E484, 0x803D982, 0x8036C28, 0x802A1D4):
            hook(u, UC_HOOK_CODE, a, bypass)

        def input_byte(cpu, *_):
            cpu.reg_write(R0, self.fifo.pop(0))
            bypass(cpu)

        def driver(cpu, pc, *_):
            self.trigger.append(pc)
            bypass(cpu)

        hook(u, UC_HOOK_CODE, 0x803E3F8, input_byte)
        hook(u, UC_HOOK_CODE, MULTI, driver)
        hook(u, UC_HOOK_CODE, MANUAL, driver)
        hook(
            u, UC_HOOK_MEM_READ, 0xE000E010, lambda *_: arm.w(u, 0xE000E010, 0x10005, 4)
        )
        for a, v in [
            (0x828, 4),
            (0x82A, group),
            (0xB3B, 0),
            (0xBC, 3),
            (0xA23, 1),
            (0xB87, 3),
            (0xA4, 4),
            (0xB2C, 8),
        ]:
            arm.w(u, 0x20000000 + a, v)
        arm.w(u, 0x20000B42, 495, 2)
        arm.w(u, READY, 1)

    def feed(self, payload):
        self.fifo.extend(payload)
        arm.run(self.u, 0x8022E94)
        assert not self.fifo and not self.u.reg_read(MASK)

    def value(self):
        return tuple(
            arm.r(self.u, a) for a in (0x1000FF34, 0x20000AE0, 0x20000AE2, 0x20000B00)
        )


def exercise(s, count):
    units = [Remote(g) for g in (10, 11, 12)]

    def click(x, y):
        s.tap(x, y)
        s.wait(60)

    def send(k):
        s.wire.clear()
        s.call(s.cfg["sync"])
        s.call(s.cfg["fire"], k)
        data = bytes(s.wire)
        assert data.endswith(bytes([127, 213, k, 53, 59]))
        for unit in units:
            unit.trigger.clear()
        while data:
            assert data[0] == 127 and data[1] in (169, 213), data.hex()
            n = 7 if data[1] == 169 else 5
            assert data[n - 2 : n] == b"\x35\x3b"
            # V100 UART envelope -> 4-byte radio payload. D5 has two pad bytes.
            p = data[1 : n - 2].ljust(4, b"\0")
            data = data[n:]
            for unit in units:
                unit.feed(p)
            if p[0] == 169:
                s.a9 += 1
        for i, unit in enumerate(units):
            assert arm.r(unit.u, MODE) & 3 == 2
            assert unit.trigger == ([MULTI] if i < 2 else []), (
                i,
                unit.value(),
                unit.trigger,
            )
            if i < 2:
                assert unit.value()[:3] == tuple(s.u.mem_read(PANEL + i * 4, 3)), (
                    unit.value()
                )
            else:
                assert unit.value()[0] == 255
        s.shots += 1

    for rnd in range(count):
        s.frame(5, 2)
        s.wait(1050)
        s.check(1, 3)
        if not rnd:
            click(24, 78)
            click(24, 159)
            click(24, 159)
        assert s.rd(PANEL + 64) >> 16 == 3
        # Include selection and edits with both A/B enabled and C disabled.
        click(334, 23)
        link.pick(click, [rnd % 2])
        link.field(click, 3)
        click(356, 300)
        assert (
            s.r(PANEL + 2 + 4 * (rnd % 2)) == 2
            and s.r(PANEL + 2 + 4 * (1 - rnd % 2)) == 1
        )
        send(25)
        click(392, 43)
        send(9)
        link.leave(click)
        assert s.r(PANEL + 2) == s.r(PANEL + 6) == 1
        for i in range(30):
            mode = i % 3
            s.frame([1, 5, 9, 5][i % 4], mode)
            s.wait([20, 40, 80, 120][i % 4])
            s.call(s.cfg["periodic"])
            assert s.r(ROLE) == 3 and s.r(CTRL) & 3 == mode and s.r(s.ui + 7) == 1
            if mode == 2:
                send(25)
        s.leave()
        s.wait(1030)
        s.check(0, 0)
        print("pair round", rnd + 1, "shots", s.shots, "A9", s.a9, flush=True)
    print(
        "PASS",
        s.shots,
        "D5",
        s.a9,
        "A9, A+B Multi dispatch and C OFF,",
        30 * count,
        "mode changes",
        s.lcd_updates,
        "refreshes",
    )


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("folder", type=Path)
    a.add_argument("count", type=int)
    opt = a.parse_args()
    image = (opt.folder / "V100S_V1.06.bin").read_bytes()
    assert (
        digest(image)
        == "6e9e80e9555e4fc8c49239ceb4ec34eccf7f36cc63b85f32947d0258c57f5014"
    )
    print("V100S", digest(image), "iT32", SHA, flush=True)
    exercise(Station(image), opt.count)
