"""One V100S session per invocation, using the firmware touch reader and GPIO scanner."""

import argparse
import hashlib
import struct
from pathlib import Path

from PIL import Image
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R1
from v100s_replay import BASE, PANEL, Station
from v100s_swipe import PARENT, CANDIDATE

# Reader, sensor RAM, style failure, picker, preset, return from restore.
PORT = {
    "S": (0x080509A0, 0x200011C0, 0x0802BD9C, 0x080924F0, 0x08082FD0, 0x08092A42),
    "C": (0x080507DC, 0x200011BC, 0x0802BBD0, 0x08092574, 0x08083054, 0x08092AC6),
    "F": (0x080509F0, 0x20001170, 0x0802BD34, 0x08092560, 0x08083040, 0x08092AB2),
    "O": (0x0804FCAC, 0x200011BC, 0x0802B238, 0x0809181C, 0x080822FC, 0x08091D6E),
    "N": (0x0804FF1C, 0x20001180, 0x0802B400, 0x08085604, 0x0808254C, None),
}
GPIO = 0x40020810


class SensorBoard(Station):
    def __init__(self, image, out, mount="S"):
        self.out = out
        self.last = None
        self.reads = []
        super().__init__(image, mount, native_touch=True)
        reader, self.sensor, style, self.picker, self.preset, self.resume = PORT[mount]
        self.dev = self.rd(self.cfg["group"] - 12)
        assert self.rd(self.rd(self.dev) + 4) == reader + 1
        assert self.rd(reader + 0xA4) == self.sensor
        assert self.u.mem_read(style, 2) == b"\xfe\xe7"
        display_slot = self.rd(BASE + self.cfg["ready"] + 22) + 12
        assert self.rd(display_slot) == self.call(self.cfg["ready"] + 14)

        def sample(cpu, pc, *_):
            target = cpu.reg_read(UC_ARM_REG_R1)
            self.reads.append((self.now, self.r(self.sensor + 48), self.r(target + 14)))

        def navigate(cpu, pc, *_):
            print(
                "change",
                self.now,
                hex(cpu.reg_read(UC_ARM_REG_LR)),
                "touch",
                list(self.u.mem_read(self.dev + 4, 2)),
                "raw",
                self.r(self.sensor + 48),
                "mode",
                self.r(self.ctrl) & 3,
                "panel_down",
                self.r(PANEL + 84),
                "heap",
                self.heap(),
                flush=True,
            )

        self.events = []

        def panel(cpu, pc, *_):
            display = self.rd(display_slot)
            roots = tuple(self.rd(display + k) for k in (16, 20, 24))
            self.events.append((pc, roots))
            print(
                "panel",
                self.now,
                hex(pc),
                "current/old/next",
                list(map(hex, roots)),
                "heap",
                self.heap(),
                flush=True,
            )

        def stop(cpu, pc, *_):
            self.trap = (hex(pc), self.heap(), self.state())
            print("LVGL style allocation failure", self.trap, flush=True)
            cpu.emu_stop()

        for address, callback in [
            (style, stop),
            (self.picker, panel),
            (self.preset, panel),
            (reader + 0x96, sample),
            (BASE + self.cfg["nav"] + 0x3A, navigate),
        ]:
            self.u.hook_add(UC_HOOK_CODE, callback, begin=address, end=address)
        self.u.ctl_remove_cache(BASE, BASE + 0x100000)
        self.frame(5, 1)
        self.wait(960)
        self.check(1, 3)
        assert self.reads

    def tick_ui(self, dt):
        if not hasattr(self, "capture"):
            self.capture = True
            board = self

            class Frames(list):
                def append(self, buf):
                    board.last = buf
                    super().append(buf)

            self.frames = Frames()
        super().tick_ui(dt)

    def mark(self, tag, page=None):
        assert self.last and self.trap is None
        print(
            tag,
            self.state(),
            "heap",
            self.heap(),
            "frames",
            self.lcd_updates,
            "touch",
            list(self.u.mem_read(self.dev + 4, 2)),
            "samples",
            len(self.reads),
            "panel",
            list(self.u.mem_read(PANEL + 84, 4)),
            flush=True,
        )
        Image.frombytes("RGB", (480, 360), self.last, "raw", "BGR;16").save(
            self.out / (tag + ".png")
        )
        if page is not None:
            self.check(page, 3)
            assert self.r(self.dev + 4) == 0 and not self.r(self.dev + 5) & 10

    def pointer(self, x, y, down):
        self.u.mem_write(self.sensor, struct.pack("<hh", x, y))
        self.w(self.sensor + 48, 1 if down else 2)

    def tap(self, x, y):
        self.pointer(x, y, 1)
        self.wait(80)
        self.pointer(x, y, 0)
        self.wait(80)

    def glide(self, x, y, end_x, end_y, gap=80, *, n=7, dt=33, held=False, action=None):
        for i in range(n):
            self.pointer(
                x + (end_x - x) * i // (n - 1), y + (end_y - y) * i // (n - 1), 1
            )
            if action:
                action(i)
            self.tick_ui(dt)
        if not held:
            self.pointer(end_x, end_y, 0)
        self.wait(gap)

    def edge(self, gap=130):
        self.glide(12, 65, 215, 65, gap)

    def key(self):
        self.u.mem_write(GPIO, b"\xdf\xff\xff\xff")
        self.wait(140)
        self.u.mem_write(GPIO, b"\xff" * 4)
        self.wait(300)


def timing(s):
    s.edge(320)
    s.select_role(10)
    s.wait(870)
    s.glide(204, 274, 216, 44, 0)
    s.key()
    s.wait(740)
    s.mark("home", 1)
    start = len(s.reads)
    s.glide(210, 280, 209, 59, 15)
    print("release window", s.now - 15, s.now, flush=True)
    s.edge(320)
    print("touch samples (ms, sensor, pressed)", s.reads[start:], flush=True)
    s.mark("short_gap")
    if s.r(s.ui + 7) == 1:
        s.edge(320)
    s.mark("fresh_swipe", 5)
    s.edge(500)
    s.mark("back", 1)


def pressure(s):
    # Hold six independent allocations, using the native ROM allocator.
    held = []
    for i in range(6):
        addr = s.call(s.cfg["heap"] - 0x1D2, 192)
        assert 0x10000540 <= addr < 0x1000FBBC - 192 and addr not in held
        held.append(addr)
        s.u.mem_write(addr, bytes([0xA0 + i]) * 192)
    print("additional payload", len(held) * 192, list(map(hex, held)), flush=True)
    for tile, route, y, page in [(10, 4, 130, 5), (6, 2, 285, 5), (9, 5, 130, 6)]:
        s.glide(12, 120, 201, 120, 250)
        s.check(5, 3)
        s.select_role(tile)
        s.wait(910)
        s.mark("open_" + str(tile), page)
        s.glide(466, y, 275, y, 740)
        s.check(1, 3)
        state = s.rd(0x1000FE84)
        assert state and s.rd(state + 108) == route
        s.glide(217, 264, 210, 58, 46)
        checkpoint = len(s.events)
        s.glide(12, 140, 201, 140, 680)
        s.mark("restore_" + str(tile), page)
        assert not s.rd(s.rd(0x1000FE84) + 108)
        if page == 5:
            target = s.picker if tile == 10 else s.preset
            assert s.events[checkpoint:] == [(target, (s.rd(s.ui + 0x64), 0, 0))], (
                s.events[checkpoint:]
            )
            assert s.call(s.cfg["child"], s.rd(s.ui + 0x64), -1) != s.rd(s.ui + 0x8C)
        s.key()
        s.wait(1030)
        s.mark("home_" + str(tile), 1)
        for i, addr in enumerate(held):
            assert s.u.mem_read(addr, 192) == bytes([0xA0 + i]) * 192


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("scenario", choices=SCENARIOS)
    opt = parser.parse_args()
    if not __debug__:
        raise ValueError("Run without -O")
    image = opt.image.read_bytes()
    sha = hashlib.sha256(image).hexdigest()
    if sha not in (PARENT, CANDIDATE):
        raise ValueError("Select the pinned V100S RoleGuard or Swipe Test1 image")
    print(opt.scenario, sha, flush=True)
    opt.out.mkdir(exist_ok=True, parents=True)
    s = SensorBoard(image, opt.out)
    try:
        SCENARIOS[opt.scenario](s)
        print(
            "DONE",
            s.state(),
            "LCD",
            s.lcd_updates,
            "packets",
            s.packets,
            "trap",
            s.trap,
        )
    finally:
        (opt.out / "samples.csv").write_text(
            "ms,sensor,pressed\n" + "".join(f"{a},{b},{c}\n" for a, b, c in s.reads)
        )


def combined(s):
    timing(s)
    pressure(s)


def contact(s):
    s.mark("gr", 1)
    s.glide(110, 265, 89, 80, 0, n=9, dt=30, held=True)
    s.key()
    s.mark("held")
    s.pointer(89, 80, 0)
    s.wait(900)
    s.mark("released", 5)
    s.tap(89, 80)
    s.wait(990)
    s.mark("fresh_settings", 3)
    n = s.lcd_updates
    s.glide(212, 282, 209, 59, 180, action=lambda i: s.frame(5, 1) if i == 4 else None)
    s.glide(207, 69, 219, 273, 250)
    s.mark("settings_scroll", 3)
    assert s.lcd_updates > n
    s.key()
    s.wait(970)
    s.mark("key_home", 1)
    multi(s)


def multi(s):
    s.frame(5, 2)
    s.wait(600)
    s.mark("multi", 1)
    assert s.r(s.ctrl) & 3 == 2
    for i in range(2):
        if not (s.rd(PANEL + 64) >> 16) & (1 << i):
            if s.r(PANEL + 72) != i or s.r(PANEL + 74):
                s.tap(24, 78 + 86 * i)
            s.tap(24, 78 + 86 * i)
    assert s.rd(PANEL + 64) >> 16 & 3 == 3
    s.tap(334, 23)
    s.tap(151, 303)
    assert s.r(PANEL + 75) == 3 and s.r(PANEL + 173) == 1
    initial = bytes(s.u.mem_read(PANEL, 64))
    s.tap(108, 115)
    s.tap(340 if initial[0] > 20 else 107, 301)
    moved = bytes(s.u.mem_read(PANEL, 64))
    print("linked change", list(initial[:8]), list(moved[:8]), flush=True)
    assert moved[:8] != initial[:8]
    s.tap(392, 42)
    assert bytes(s.u.mem_read(PANEL, 64)) == initial
    s.tap(203, 44)
    s.tap(123, 55)
    s.tap(151, 303)
    assert s.rd(PANEL + 64) & 65535 == 1
    s.tap(340 if initial[0] > 20 else 107, 301)
    s.tap(399, 203)
    s.tap(48, 43)
    assert s.r(PANEL + 75) == 0 and s.r(PANEL) != initial[0]
    assert bytes(s.u.mem_read(PANEL + 4, 60)) == initial[4:]
    print("applied A only", list(s.u.mem_read(PANEL, 8)), flush=True)
    s.mark("multi_applied", 1)
    s.glide(110, 265, 89, 80, 0, n=9, dt=30, held=True)
    s.key()
    s.mark("multi_held")
    s.pointer(89, 80, 0)
    s.wait(900)
    s.mark("multi_released", 5)
    s.edge(700)
    s.mark("multi_return", 1)
    s.glide(215, 271, 214, 56, 200, action=lambda i: s.frame(5, 1) if i == 4 else None)
    s.mark("normal_again", 1)
    assert s.r(s.ctrl) & 3 == 1
    s.edge(520)
    s.mark("final_menu", 5)
    s.edge(810)
    s.mark("end", 1)


def ordinary(s):
    # No held allocations or writes to group memory. Use the same input timings
    # as combined, then change the visible groups via the on-screen controls.
    timing(s)

    def exit_panel(cpu, pc, *_):
        print("after panel constructor", s.now, "heap", s.heap(), flush=True)

    if s.resume:
        s.u.hook_add(UC_HOOK_CODE, exit_panel, begin=s.resume, end=s.resume)
    s.u.ctl_remove_cache(BASE, BASE + 0x100000)
    s.glide(12, 120, 201, 120, 250)
    s.select_role(10)
    s.wait(910)
    s.mark("picker", 5)
    s.glide(466, 130, 275, 130, 740)
    s.check(1, 3)
    s.glide(217, 264, 210, 58, 46)
    s.glide(12, 140, 201, 140, 680)
    s.mark("restore_picker", 5)
    s.tap(279, 319)
    s.wait(210)
    s.mark("all_groups", 5)
    s.tap(439, 22)
    s.wait(255)
    s.key()
    s.wait(750)
    s.mark("more_groups", 1)
    for i, (y, z) in enumerate([(279, 50), (66, 276), (256, 60)]):
        s.glide(188, y, 177, z, 65)
        s.edge(160)
        s.check(5, 3)
        s.edge(180)
        s.mark("flick_" + str(i), 1)
    s.edge(220)
    s.select_role(4)
    s.wait(920)
    s.glide(210, 282, 215, 58, 280, action=lambda i: s.frame(5, 1) if i == 4 else None)
    s.mark("wireless", 4)
    s.key()
    s.wait(870)
    s.mark("wireless_return", 1)
    s.edge(200)
    s.select_role(10)
    s.wait(550)
    s.mark("second_picker", 5)
    s.glide(466, 130, 275, 130, 200)
    s.check(1, 3)
    s.glide(201, 262, 200, 58, 45)
    s.glide(12, 140, 201, 140, 630)
    s.mark("second_restore", 5)
    s.key()
    s.wait(810)
    s.mark("end", 1)


SCENARIOS = {
    "ordinary": ordinary,
    "contact": contact,
    "multi": multi,
    "combined": combined,
    "pressure": pressure,
    "timing": timing,
}
if __name__ == "__main__":
    main()
