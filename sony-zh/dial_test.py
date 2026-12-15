import link_steps as link
"""Drive the real encoder timer at controlled intervals, independently of LCD refresh."""
import os
import struct
import sys
from pathlib import Path
from unicorn import UC_HOOK_MEM_WRITE
from build import paths
from uiscan import board, drawer

W = 0x1000f6c0
index = int(sys.argv[1])
b = board(int(index != 0), scene=1, mode=2, path=Path(os.environ['OUT']) / paths[index])
timer = b.read(b.read(b.encoder, 4) + 20, 4)
frames = []

def packet(cpu, access, addr, size, value, _):
    frames.append(tuple(cpu.mem_read(addr-3, 3)) + (value,))

b.u.hook_add(UC_HOOK_MEM_WRITE, packet, begin=0x20000866, end=0x20000866)
b.u.ctl_remove_cache(0x08000000, 0x08120000)

def move(d, dt=25):
    b.u.mem_write(0x20000094, struct.pack('<i', -d))
    b.call(0x8053410, dt)
    b.call(0x8049588, timer)
    assert b.read(0x20000094, 4) == 0

def values(group=1):
    return list(b.u.mem_read(W + 3*group, 3))

def press():
    for key in (0x2002, 0x7002):
        b.u.mem_write(0x40020810, struct.pack('<I', key))
        move(0)

b.set(0x20000115, 0)
b.tap(31, 98)
b.drag(300, 150, 76, 150)
assert values() == [100, 1, 1] and b.read(W+53) == 1
for delta, delay, steps in [
    (1, 100, 1), (1, 71, 1), (1, 70, 1), (1, 70, 2),
    (1, 36, 2), (1, 35, 2), (1, 35, 3), (0, 9, 0), (1, 20, 3),
    (-1, 20, -1), (-1, 20, -1), (-1, 20, -3), (-1, 71, -1),
    (1, 0, 1), (1, 0, 1), (1, 0, 1), (1, 20, 1), (1, 20, 3),
    (2, 20, 2), (1, 20, 1), (8, 20, 3), (-8, 20, -3),
]:
    before = values()[0]
    move(delta, delay)
    assert before - values()[0] == steps, (delta, delay, steps, before, values())
print('PASS slow, fast, reversal, stop, idle, simultaneous and batched samples')
# Touching the current field breaks the streak even with less than 35 ms elapsed.
for _ in range(3): move(1)
b.touch(179, 105, 1)
assert not b.read(W+84)
b.touch(179, 105, 2)
before = values()[0]
move(1, 10)
assert values()[0] == before-1
for field, x in [(1, 118), (2, 188)]:
    b.tap(x, 48 if field == 1 else 109)
    assert b.read(W+53) == field+1
    for expected in [2, 3, 6, 9]:
        move(1)
        assert values()[field] == expected, values()
press()
b.tap(268, 50)
assert b.read(W+53) == 4
for n in range(1, 10):
    move(1)
    assert b.read(0x1000fd80) == n
press()
for expected in [2, 3, 4, 5]:
    move(1)
    assert b.read(W+52) == expected
print('PASS touch reset, count, Hz, unaccelerated zoom and group selection')
# Begin a separate A/B edit in thirds. The native per-group delta must remain intact.
b = board(int(index != 0), scene=1, mode=2, path=Path(os.environ['OUT']) / paths[index])
timer = b.read(b.read(b.encoder, 4) + 20, 4)
b.u.hook_add(UC_HOOK_MEM_WRITE, packet, begin=0x20000866, end=0x20000866)
b.u.ctl_remove_cache(0x08000000, 0x08120000)
b.set(0x20000115, 1)
b.tap(31, 98); b.drag(300, 150, 76, 150)
b.tap(31, 144); b.tap(31, 98); b.drag(300, 150, 76, 150); b.poll(-3)
drawer(b, 162); b.tap(226, 40); link.pick(b,[1,2])
assert [values(i)[0] for i in [1,2]] == [100,90]
for expected in ([97,87], [93,83], [83,73], [73,63]):
    move(1)
    assert [values(i)[0] for i in [1,2]] == expected
for field in (1,2,3):
    link.field(b,field+1)
    for expected in ([2,3,6] if field != 3 else [1,2,3]):
        move(1)
        for g in (1,2):
            value = values(g)[field] if field != 3 else b.read(0x1000fd80+g-1)
            assert value == expected, (field, g, expected, value)
frames.clear(); b.call(0x8027230)
for g, power in [(10,73), (11,63)]:
    for k, val in [(189,power), (190,6), (191,6), (178,35)]:
        assert (169,g,k,val) in frames, (g,k,val,frames[:10])
link.field(b,1)
for _ in range(15): move(1)
assert values(1)[0] == values(2)[0] == 20
move(-1)
assert values(1)[0] == values(2)[0] == 23
link.apply(b);press()
assert not b.read(W+73) and not b.read(W+84)
print('PASS linked A/B thirds, count, Hz, zoom, RF fields, endpoint reversal and exit')
