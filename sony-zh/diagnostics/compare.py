"""Compare the X5 polling scheduler across historical ordinary iT32 builds."""

import hashlib
import os
from pathlib import Path

from camera import Link
from it32_replay import (
    DR,
    ORIGINAL,
    PATH,
    ROM,
    SHA,
    UC_HOOK_CODE,
    UC_HOOK_MEM_WRITE,
    VALUE,
    hook,
    packet,
)


def trial(name, path, adapter):
    link = Link(path=path, adapter=adapter)
    s = link.s
    b = link.b
    link.history = []
    print(
        name,
        hashlib.sha256(path.read_bytes()).hexdigest(),
        hashlib.sha256(adapter).hexdigest(),
    )
    traces = []
    stable = {}
    calls = []
    active = False

    def count(cpu, pc, *_):
        if active:
            calls.append(pc)

    def stop(cpu, *_):
        nonlocal active
        active = False

    def start(cpu, *_):
        nonlocal active
        calls.clear()
        active = True

    hook(b.u, UC_HOOK_CODE, 0x8028528, start)
    b.u.hook_add(UC_HOOK_CODE, count, begin=0x800C000, end=0x80AFFFF)
    hook(b.u, UC_HOOK_MEM_WRITE, DR, stop)
    b.u.ctl_remove_cache(0x8000000, 0x8120000)
    for code in (100, 97, 93, 90, 87, 83, 80, 77, 73, 80, 87, 97, 90, 100):
        b.set(VALUE, code)
        for n in range(3):
            for p, v in [(0x105, 1), (0x11E, 1), (0x12A, 1), (0x15E, 1), (0x186, 32)]:
                s.wr(p, v)
            link.history.clear()
            s.call(0x8008728)
            assert not s.bits and not link.out and not link.bits
            s.wr(0x15E, 2)
            s.call(0x8009FA8)
            frame = link.dma()
            # While the DMA state is active the foreground encoder must not
            # mutate its source bytes, even on another invocation.
            s.wr(0x15E, 2)
            s.call(0x8009FA8)
            assert frame == s.read(0x400, 81)
            assert link.history[0][0] == b"\xd0" and link.history[0][1][14] == min(
                code, 80
            )
            assert not active and calls and b.get(VALUE) == code
            for msg, ack in link.history[1:]:
                assert (
                    msg[0] in (0xBA, 0xBB, 0xB0)
                    and msg == packet(msg[:-1])
                    and ack == msg[:1]
                )
            if n == 2 and code >= 80:
                assert (
                    stable.setdefault("dma", frame) == frame
                    and stable.setdefault("d0", link.history[0][1])
                    == link.history[0][1]
                )
                if code > 80:
                    assert stable.setdefault("path", tuple(calls)) == tuple(calls)
            print(
                code,
                n,
                [(a.hex(), r.hex()) for a, r in link.history],
                frame.hex(),
                len(calls),
            )
            traces.append((tuple(link.history), frame))
    assert [m[0] for m, _ in traces[0][0]] == [0xD0, 0xBA, 0xBB]
    assert [m[0] for m, _ in traces[2][0]] == [0xD0, 0xB0]
    print(name, "D0 instruction callbacks to first write", len(stable["path"]))
    return traces


def main():
    src = Path(os.environ["SRC"])
    out = Path(os.environ["OUT"])
    test5 = src / "Test7/source/Test5.input"
    test7 = src / "inputs/iT32/iT32_V1.18.input"
    stock = out / "iT32R-stock/iT32R_V1.02.bin"
    release = src / "build/baseline/it/iT32/iT32_V1.18.bin"
    ref = None
    for name, path, expected in [
        (
            "Test5",
            test5,
            "61f33733caf01e46c1c7ee20a8820a485fff694ddbaa5720cd4c6308ffa7d6f6",
        ),
        (
            "Test7",
            test7,
            "4bbf87322a668f0ac6e6cd0eb5d7c2cb6a9bb6a80765697ed44b07480f0c5a21",
        ),
        ("release", release, ORIGINAL),
        ("candidate", PATH, SHA),
        ("stock-adapter-simulation", PATH, SHA),
    ]:
        image = path.read_bytes()
        assert hashlib.sha256(image).hexdigest() == expected
        adapter = image[0xC1000:0xCB000]
        assert adapter == ROM[0xC1000:0xCB000]
        if name == "stock-adapter-simulation":
            adapter = stock.read_bytes()[0xC1000:0xCB000]
            assert (
                hashlib.sha256(adapter).hexdigest()
                == "8bb4223397994a387b56a1ed34a32f8b6ea2fb893d285ac1c0928228a93fd858"
            )
        result = trial(name, path, adapter)
        if ref is None:
            ref = result
        assert ref == result, name
    print(
        "PASS 5 configurations x 42 poll sequences, including BA, BB, B0, D0 and X5 S status DMA"
    )


if __name__ == "__main__":
    main()
