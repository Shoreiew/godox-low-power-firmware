"""Isolate one inactive-to-active edge per iT32 scenario. Never trigger a shot."""

import argparse
import hashlib
import os
from pathlib import Path
import struct
import json

here = Path(__file__).resolve().parent
base = here.parent / "build"
for k, p in [("REPO", here.parents[1]), ("LAB", base / "lab"), ("OUT", base / "baseline/it")]:
    os.environ.setdefault(k, str(p))
from camera import Link
from it32_replay import (
    PC,
    MASK,
    DR,
    MODE,
    VALUE,
    SHA,
    ORIGINAL,
    UC_HOOK_CODE,
    UC_HOOK_MEM_WRITE,
    packet,
)

MODELS = (100, 97, 90, 87)
FLAGS, JOB, TICKS = 0x2000009D, 0x20000AB7, 0x1000FA3E
AGE, IDLE = 0x1000FA60, 0x1000FA6C


def run(code, dark):
    assert SHA == ORIGINAL and __debug__
    link = Link()
    f, s, b = link.f, link.s, link.b
    for _ in range((100, 97, 93, 90, 87).index(code)):
        b.tap(285, 66)
    assert b.get(VALUE) == code and b.get(MODE) & 3 == 1
    b.set(0x20000115, 1)
    b.set(0x20000B3D, 1)
    link.history = []
    trace = bytearray()
    writes = []

    def step(cpu, pc, *_):
        trace.extend(struct.pack("<I", pc))

    def mark(cpu, t, a, n, v, *_):
        if a == DR or 0x40020000 <= a < 0x40021000 or a in (VALUE, JOB, TICKS):
            writes.append((hex(cpu.reg_read(PC)), hex(a), v, n, len(trace) // 4))

    # The alternate X5 foreground branch 0x800b75a calls 0x800878c, then
    # 0x8009fa8. Drive the activity countdown as a proxy, not real Sony data.
    # 0x80087ac permits an active poll only on counter 49. Start at 47
    # so inactivity is sampled at 48 and the single rising edge at 49.
    for p, v in [(0x12A, 1), (0x105, 1), (0x15E, 0), (0x167, 47), (0x186, 32)]:
        s.wr(p, v)
    s.call(0x800878C)
    before = [(q.hex(), a.hex()) for q, a in link.history]
    print("inactive", code, dark, before, "ticks", b.get(TICKS), flush=True)
    assert b.get(TICKS) == 0 and any(
        q[0] == 0xB0 and not q[8] & 64 for q, a in link.history
    )
    f.u.hook_add(UC_HOOK_CODE, step, begin=0x800C000, end=0x80AFFFF)
    for reg in (DR, VALUE, TICKS, JOB):
        f.u.hook_add(UC_HOOK_MEM_WRITE, mark, begin=reg, end=reg)
    f.u.ctl_remove_cache(0x8000000, 0x8120000)
    assert s.read(0x167, 1) == bytes([48])
    b.set(FLAGS, 16 if dark else 0)
    b.set(JOB, 0)
    f.u.mem_write(AGE, struct.pack("<H", 437))
    f.put(IDLE, 34567)
    link.history.clear()
    f.hits.clear()
    f.loads.clear()
    writes.clear()
    trace.clear()
    for p, v in [(0x105, 1), (0x15E, 2), (0x186, 32)]:
        s.wr(p, v)
    s.call(0x800878C)
    s.call(0x8009FA8)
    assert s.read(0x167, 1) == bytes([49]) and link.history
    frame = link.dma()
    assert not s.bits and not link.out and not link.bits
    h = [(q.hex(), a.hex()) for q, a in link.history]
    row = dict(
        code=code,
        dark=dark,
        sha=SHA,
        inactive=before,
        edge=h,
        dma=frame.hex(),
        calls=[hex(x) for x in f.hits],
        loads=f.loads,
        mode=b.get(MODE),
        value=b.get(VALUE),
        flags=b.get(FLAGS),
        job=b.get(JOB),
        ticks=b.get(TICKS),
        age=b.get(AGE, 2),
        idle=b.get(IDLE, 4),
        mask=f.u.reg_read(MASK),
        trace_len=len(trace) // 4,
        trace_sha=hashlib.sha256(trace).hexdigest(),
        writes=writes,
    )
    print("EDGE", json.dumps(row, separators=(",", ":")), flush=True)
    d = link.history[0][1]
    assert (
        link.history[0][0] == b"\xd0"
        and d[14] == 80
        and d[23] == (sum(d[:23]) + 209) & 255
    )
    for q, a in link.history[1:]:
        assert q == packet(q[:-1]) and a == q[:1] and q[0] in (0xBA, 0xBB, 0xB0)
    assert any(q[0] == 0xB0 and q[8] & 64 for q, a in link.history)
    assert b.get(TICKS) == 100 and not f.loads and not row["mask"]
    assert (
        not row["age"]
        and not row["idle"]
        and b.get(VALUE) == code
        and b.get(MODE) & 3 == 1
    )
    assert bool(row["flags"] & 32) == dark and (row["job"] == 167) == dark
    print(
        "PASS",
        code,
        "dark" if dark else "lit",
        "D0",
        d[14],
        "DMA",
        frame[65:67].hex(),
        "B0",
        row["trace_len"],
        row["trace_sha"][:12],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("code", choices=MODELS, type=int)
    p.add_argument("--dark", action="store_true")
    a = p.parse_args()
    run(a.code, a.dark)
