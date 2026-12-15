"""Repeated local and camera role changes on one virtual V100S, with RF traffic."""

import argparse
import sys
import hashlib
import json
from pathlib import Path

# Standalone entry points also work with an empty PYTHONPATH.
base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base), str(base.parent / "V100/source/multi-layout02")]
import link_steps_v as link

from v100s_replay import CTRL, PANEL, ROLE, Station

BUSY = 0x20000035


def run(s, offset, count):
    def click(x, y):
        s.tap(x, y)
        s.wait(60)

    def send(what, val=0):
        s.wire.clear()
        s.call(s.cfg[what], val)
        data = bytes(s.wire)
        seq = [
            tuple(data[i + 2 : i + 5])
            for i in range(len(data) - 6)
            if data[i : i + 2] == b"\x7f\xa9" and data[i + 5 : i + 7] == b"\x35\x3b"
        ]
        return data, seq

    for j in range(count):
        # Use the drawer on alternating cycles and the camera's request on others.
        if j % 2:
            s.frame(5, 1)
            s.wait(1070)
            s.check(1, 3)
        else:
            s.enter()
        s.frame(5, 2)
        s.wait(500)
        s.check(1, 3)
        assert s.r(CTRL) & 3 == 2
        if not j:
            click(24, 78)
            click(24, 159)
            click(24, 159)
        assert s.rd(PANEL + 64) >> 16 == 3
        click(334, 23)
        link.pick(click)
        assert s.r(PANEL + 75) == 3
        original = bytes(s.u.mem_read(PANEL, 64))
        click(121, 300)
        assert s.r(PANEL) != original[0] and s.r(PANEL + 4) != original[4]
        # Leave an uncommitted adjustment open across a camera change.
        s.w(ROLE + 1, 1 + j % 8)
        s.w(BUSY, s.r(BUSY) | 128)
        data, _ = send("fire", 9)
        assert b"\x7f\xd5\x09" not in data
        s.w(BUSY, s.r(BUSY) & 127)
        data, seq = send("fire", 9)
        assert data.endswith(b"\x7f\xd5\x09\x35\x3b") and (80, 177, 2) in seq, (
            data.hex()
        )
        for g in (10, 11):
            for n, k in enumerate((189, 190, 191)):
                assert (g, k, s.r(PANEL + (g - 10) * 4 + n)) in seq, seq
        s.shots += 1
        s.a9 += len(seq)
        s.frame(1, 0)
        s.wait(400)
        assert s.r(CTRL) & 3 == 0 and s.r(PANEL + 75) == 0
        assert bytes(s.u.mem_read(PANEL, 64)) == original
        for k in range(24):
            _, gr = send("periodic")
            assert all(cmd not in (189, 190, 191) for _, cmd, _ in gr)
        s.leave()
        # Inject at shifts around the animation ending. Track both lock bytes.
        s.wait(offset)
        saw_busy = False
        for i in range(6):
            if not any(s.state()[3:5]):
                break
            saw_busy = True
            s.frame([5, 9, 1][i % 3], (j + i) % 3)
            s.wait(40)
        assert saw_busy
        s.wait(1120)
        s.check(0, 0)
        s.frame(1, 0, 0)
        s.wait(190)
        s.frame(1, 0)
        s.wait(190)
        s.check(0, 0)
        print("cycle", j + 1, "shift", offset, "heap", s.heap(), "A9", s.a9, flush=True)
    assert s.u.mem_read(0x81FD000, 8192) == b"\xff" * 8192
    print(
        "PASS",
        count,
        "cycles",
        offset,
        "ms shift",
        s.packets,
        "B0",
        s.lcd_updates,
        "LCD",
        s.shots,
        "D5 after busy",
        s.a9,
        "A9",
    )


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("folder", type=Path)
    a.add_argument("offset", type=int)
    a.add_argument("count", type=int)
    opt = a.parse_args()
    image = (opt.folder / "V100S_V1.06.bin").read_bytes()
    sha = hashlib.sha256(image).hexdigest()
    print(sha, flush=True)
    assert sha == json.loads((opt.folder / "S.json").read_text())["output"]
    run(Station(image), opt.offset, opt.count)
