"""Inject the auxiliary state after B6 so it cannot be overwritten by B0."""

from itertools import product

from it32_replay import (
    CLOSE,
    EXTI,
    LR,
    MASK,
    ORIGINAL,
    PC,
    PINS,
    READY,
    SAMPLE,
    SHA,
    SP,
    STEPS,
    UC_HOOK_MEM_WRITE,
    VALUE,
    Flash,
    M,
    hook,
)


def run():
    f = Flash()
    b = f.b
    u = f.u
    gate = []
    hook(u, UC_HOOK_MEM_WRITE, 0x40020018, lambda cpu, t, a, n, v, d: gate.append(v))
    u.ctl_remove_cache(0x8000000, 0x8120000)
    good = stalled = skipped = 0
    for code in STEPS[:7]:
        if code != 100:
            b.tap(285, 66)
        for dual, slow, adc in product((0, 1), (0, 1), (495, 0, 495)):
            b.set(0x200000BB, slow)
            b.set(READY, 1)
            f.adc(adc)
            f.report()
            f.arm(0)
            for addr, v in [
                (0x20000ACA, 1),
                (0x20000ACB, 1),
                (0x20000AF7, dual),
                (0x20000B7E, dual),
            ]:
                b.set(addr, v)
            gate.clear()
            f.hits.clear()
            f.loads.clear()
            expect_stall = SHA == ORIGINAL and adc == 0
            if expect_stall:
                ctx = u.context_save()
                mem = [
                    (a, bytes(u.mem_read(a, n)))
                    for a, n in [
                        (0x20000000, 0x40000),
                        (0x10000000, 0x10000),
                        (0x40000000, 0x40000),
                        (0xE000E000, 0x1000),
                    ]
                ]
            f.pending = 0x8000
            f.put(PINS, 0x3000)
            u.reg_write(SP, 0x2001FBC0)
            u.reg_write(LR, 0x8001001)
            u.emu_start(EXTI | 1, 0x8001000, count=450000)
            pc = u.reg_read(PC)
            mask = u.reg_read(MASK)
            scale = 56 if slow else 168
            print(
                "normal" if adc else "zero",
                code,
                dual,
                slow,
                hex(pc),
                mask,
                f.loads,
                hex(f.pending),
                gate,
            )
            assert b.get(VALUE) == code and f.loads[0] == 100 * scale
            if expect_stall:
                start = 0x803C614 if dual else 0x803C574
                assert (
                    pc in range(start, start + 8)
                    and mask
                    and f.pending == 0x8000
                    and f.loads[1:] == [0]
                    and any(v & 1 for v in gate)
                )
                stalled += 1
                u.context_restore(ctx)
                for a, v in mem:
                    u.mem_write(a, v)
                f.pending = 0
            else:
                assert (
                    pc == 0x8001000
                    and u.reg_read(SP) == 0x2001FBC0
                    and not mask
                    and not f.pending
                )
                assert f.hits == [0x8017F24, 0x80139DC, M, SAMPLE, CLOSE] and all(
                    f.loads
                )
                if not adc:
                    assert (
                        len(f.loads) == 1
                        and not any(v & 1 for v in gate)
                        and 65536 in gate
                    )
                    skipped += 1
                else:
                    assert (
                        len(f.loads) >= 2 and any(v & 1 for v in gate) and 65536 in gate
                    )
                    good += 1
        b.set(0x200000BB, 0)
        b.set(READY, 1)
    print(
        "PASS", SHA, "valid", good, "expected stalls", stalled, "skipped zero", skipped
    )


if __name__ == "__main__":
    run()
