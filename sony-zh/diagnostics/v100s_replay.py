"""V100 LVGL foreground, hotshoe parser, RF and heap replay on a sealed image."""

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R5

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / "V100/source/multi-layout02"))
from vsim import BASE, Board  # noqa: E402

ROLE = 0x2000038C
CTRL = 0x20000513
PANEL = 0x1000FBC0
CAM = 0x2000041C
REQ = 0x200003E8
OOM = 0x8039CCA


# B0 parser, camera state, input buffer, connection, page request, key scan, menu.
# Offsets refer to the five pinned Layout02 binaries. C has one fewer state byte.
MOUNTS = {
    "S": (0x8538, 0x41C, 0x128D, 0x4FE, 0x3E8, 0x8F90, 0xA914),
    "C": (0x7A2C, 0x420, 0x1289, 0x4FD, 0x3EB, 0x842C, 0x9DA0),
    "F": (0x8574, 0x3CC, 0x123D, 0x4AE, 0x398, 0x8F98, 0xAB84),
    "O": (0x7AD4, 0x41C, 0x1289, 0x4F8, 0x3E8, 0x8344, 0x9C80),
    "N": (0x7924, 0x3DC, 0x124D, 0x4BE, 0x3A8, 0x819C, 0x9D2C),
}


class Station(Board):
    def __init__(self, image, mount="S", *, native_touch=False):
        super().__init__(mount, image, start_multi=False, native_touch=native_touch)
        self.parser, camera, buf, conn, req, self.scanner, self.menu = MOUNTS[mount]
        self.rx = 0x20000000 + buf
        self.pending = 0x20000000 + camera + 30 - int(mount == "C")
        self.conn = 0x20000000 + conn
        self.req = 0x20000000 + req
        self.ctrl, self.role = self.cfg["ctrl"], self.cfg["role"]
        self.oom = BASE + self.cfg["heap"] - 0x58
        assert self.u.mem_read(self.oom, 2) == b"\xfe\xe7"
        if mount == "S":
            assert (self.req, self.ctrl, self.role, self.oom, self.pending) == (
                REQ,
                CTRL,
                ROLE,
                OOM,
                CAM + 30,
            )
        self.now = self.packets = self.lcd_updates = self.a9 = self.shots = 0
        self.trap = None
        self.u.mem_write(self.role, b"\x03\x01\x00\x07")
        self.w(self.ctrl, 0)
        self.call(self.cfg["nav"], 5, 0)
        self.settle()
        self.u.mem_write(0x40020010, b"\xff" * 4)
        self.u.mem_write(0x40020810, b"\xff" * 4)
        self.w(0x20000034, self.r(0x20000034) | 2)
        self.u.mem_write(self.ctrl + 2, bytes([1, 1, 2, 2, 2]))
        self.w(self.ctrl + 14, 42)
        self.w(self.ctrl + 16, 48)
        self.touch = bytes(16)

        def before_read(cpu, *args):
            self.sample = (
                self.touch
                if cpu.reg_read(UC_ARM_REG_R0) == self.devices["touch"][1]
                else bytes(16)
            )

        def stop(cpu, addr, *args):
            self.trap = (
                hex(addr),
                cpu.reg_read(UC_ARM_REG_R5),
                self.heap(),
                self.state(),
            )
            print("LVGL allocation failure", self.trap, flush=True)
            cpu.emu_stop()

        pc = self.devices["touch"][0]
        self.u.hook_add(UC_HOOK_CODE, before_read, begin=pc, end=pc)
        self.u.hook_add(UC_HOOK_CODE, stop, begin=self.oom, end=self.oom)
        self.u.ctl_remove_cache(BASE, BASE + 0x100000)
        self.wait(950)
        self.call(self.cfg["nav"], 1, 0)
        self.wait(950)
        self.check(1, 3)
        self.call(self.cfg["nav"], 0, 5)
        self.wait(1000)
        self.frame(1, 0)
        self.wait(340)
        self.check(0, 0)

    def r(self, p):
        return self.u.mem_read(p, 1)[0]

    def w(self, p, v):
        self.u.mem_write(p, bytes([v]))

    def heap(self):
        data = bytes(self.u.mem_read(0x10000000, 65536))
        end = 0xFBBC
        i = 0x53C
        blocks = used = largest = prev = 0
        while True:
            tag = struct.unpack_from("<I", data, i)[0]
            size = tag & ~3
            assert bool(tag & 2) == bool(prev), (hex(i), tag)
            if i == end:
                assert not size and not tag & 1
                return (blocks, used, largest)
            assert size >= 12 and i + 4 + size <= end, (i, size)
            if tag & 1:
                assert (
                    not prev
                    and struct.unpack_from("<I", data, i + size)[0]
                    == 0x10000000 + i - 4
                )
                largest = max(largest, size)
            else:
                blocks += 1
                used += size
            prev = tag & 1
            i += 4 + size

    def state(self):
        return (
            self.now,
            self.r(self.ui + 7),
            self.r(self.role),
            self.r(self.ui + 1),
            self.r(self.ui + 2),
            self.r(self.req),
            self.r(self.ctrl) & 3,
        )

    def check(self, page, role):
        print("state", self.state(), "heap", self.heap(), flush=True)
        assert self.state()[1:6] == (page, role, 0, 0, page), self.state()

    def tick_ui(self, dt):
        start = self.now
        self.now += dt
        for t in range((start // 20 + 1) * 20, self.now + 1, 20):
            self.call(self.cfg["tick"], t - start)
            start = t
            self.call(self.scanner)
        if self.now > start:
            self.call(self.cfg["tick"], self.now - start)
        self.call(self.cfg["tick"] + 0x78)
        self.call(self.cfg["tick"] + 0x964)
        for f in self.frames:
            assert any(f), self.state()
        self.lcd_updates += len(self.frames)
        self.frames.clear()

    def wait(self, dt):
        for n in range(0, dt, 20):
            self.tick_ui(min(20, dt - n))

    def frame(self, flags, mode, connected=1):
        # Inject the 23-byte body before the OEM B0 parser, not decoded mode bytes.
        data = bytearray(23)
        data[0:3] = bytes([flags, mode, 1])
        data[4] = 0x83
        data[7] = connected << 6
        data[9:12] = bytes([70, 3, 10])
        data[13:23] = bytes([1, 60]) * 5
        self.u.mem_write(self.rx, bytes(data))
        self.w(self.pending, 1)
        self.call(self.parser)
        self.packets += 1
        assert not self.r(self.pending) and self.r(self.conn) == connected

    def pointer(self, x, y, down):
        self.touch = struct.pack("<hhIIhBB", x, y, 10, 0, 0, down, 0)
        self.feed("touch", down, x, y)

    def edge(self):
        for i in range(8):
            self.pointer(12 + 185 * i // 7, 60, 1)
            self.tick_ui(12)
        self.pointer(197, 60, 0)

    def tap(self, x, y):
        self.pointer(x, y, 1)
        self.tick_ui(20)
        self.pointer(x, y, 0)

    def select_role(self, idx):
        assert self.r(self.ui + 7) == 5
        obj = self.call(self.cfg["child"], self.rd(self.ui + 0x8C), idx)
        x, y, X, Y = struct.unpack("<4h", self.u.mem_read(obj + 20, 8))
        assert 0 <= x < X < 480 and 0 <= y < Y < 360
        self.tap((x + X) // 2, (y + Y) // 2)

    def enter(self):
        self.call(self.menu)
        self.wait(1000)
        self.check(5, 0)
        self.select_role(0)
        self.wait(1050)
        self.check(5, 3)
        self.edge()
        self.wait(1050)
        self.check(1, 3)

    def leave(self):
        self.frame(1, 0)
        self.wait(340)
        self.edge()
        self.wait(1050)
        self.check(5, 3)
        self.select_role(1)
        self.wait(1050)
        self.check(5, 0)
        self.edge()

    def race(self):
        self.enter()
        self.leave()
        for i in range(10):
            self.frame([1, 5, 1, 9][i % 4], (i // 2) % 3)
            self.wait(80)
        self.wait(260)
        self.check(0, 0)
        # A fresh wireless command after unlocking must still take effect.
        self.frame(5, 1)
        self.wait(1060)
        self.check(1, 3)
        self.leave()
        self.wait(1060)
        self.check(0, 0)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("folder", type=Path)
    a.add_argument("--baseline", action="store_true")
    opt = a.parse_args()
    img = (opt.folder / "V100S_V1.06.bin").read_bytes()
    sha = hashlib.sha256(img).hexdigest()
    print("S", sha, flush=True)
    assert sha == json.loads((opt.folder / "S.json").read_text())["output"]
    station = Station(img)
    try:
        station.race()
    except AssertionError:
        if not opt.baseline or not station.trap:
            raise
        assert station.trap[0] == hex(OOM) and station.trap[2][2] < station.trap[1]
        print("REPRODUCED", station.trap)
        return
    assert not opt.baseline
    print("PASS", station.packets, "reports", station.lcd_updates, "LCD refreshes")


if __name__ == "__main__":
    main()
