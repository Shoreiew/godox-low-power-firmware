"""Model a pending status request and truncated transactions. No wire-level clock model."""

from itertools import product

from it32_replay import (
    CLOSE,
    DR,
    MASK,
    PINS,
    READY,
    RX,
    SHA,
    SR,
    STEPS,
    UC_HOOK_CODE,
    VALUE,
    Flash,
    hook,
    packet,
)


def run():
    f = Flash()
    b = f.b
    phases = (
        0x8010DC6,
        0x8010E5C,
        0x8010E68,
        0x80113FA,
        0x801140E,
        0x801141A,
        0x8011420,
    )
    seen = []
    phase = None

    def pending(cpu, pc, *_):
        if pc == phase:
            seen.append(cpu.reg_read(MASK))
            f.put(PINS, 0x1000)
            f.pending |= 0x2000
            f.put(DR, 0xD0)
            f.put(SR, 3)

    for a in phases:
        hook(f.u, UC_HOOK_CODE, a, pending)
    f.u.ctl_remove_cache(0x8000000, 0x8120000)
    short = events = masked = drops = 0
    for code in STEPS[:7]:
        if code != 100:
            b.tap(285, 66)
        assert b.get(VALUE) == code
        d, c, p = f.report()
        for body in (
            p,
            bytes.fromhex("b600002021222300"),
            bytes.fromhex("b601002021222300"),
        ):
            pkt = packet(body)
            for k in range(1, len(pkt)):
                f.sync(0x2000, 0x1000)
                f.hits.clear()
                assert not f.feed(pkt[:k])
                assert not f.hits and b.get(0x20000A05) == k
                f.sync(0x2000, 0x3000)
                f.sync(0x2000, 0x1000)
                assert not b.get(0x20000A05) and f.feed(pkt) == pkt[:1]
                f.sync(0x2000, 0x3000)
                short += 1
                assert b.get(VALUE) == code
        # Shift synthetic bytes across D0. A simulated lost prefix is different
        # from a real time trace. Verify invalid repeats do not update accepted data.
        last = f.s.read(0x390, 24)
        for pad, k in product((0, 255), range(1, 25)):
            shifted = bytes([pad]) * k + d[: 24 - k]
            assert (sum(shifted[:23]) + 0xD1) & 255 != shifted[-1], shifted.hex()
            assert f.s.receive(shifted) == 1 and last == f.s.read(0x390, 24)
            f.s.wr(0x15E, 2)
            f.s.wr(0x186, 32)
            f.s.call(0x8009FA8)
            assert f.s.read(0x400, 80) == c
            assert f.s.receive(d) == 0
            drops += 1
        for slow, phase in product((0, 1), phases):
            b.set(0x200000BB, slow)
            b.set(READY, 1)
            f.adc(495)
            f.arm(0)
            f.tx.clear()
            seen.clear()
            f.hits.clear()
            f.loads.clear()
            f.sync()
            assert (
                seen == [int(phase != phases[-1])] and not f.tx and f.hits[-1] == CLOSE
            )
            assert b.get(DR) == 0xD0 and b.get(SR) == 3
            # Service one latched byte as soon as the shared EXTI handler exits.
            b.call(RX)
            assert bytes(f.tx) == d and not f.u.reg_read(MASK) and not f.pending
            f.put(SR, 2)
            f.sync(0x2000, 0x3000)
            events += 1
            masked += seen[0]
            print(
                "pending",
                code,
                slow,
                hex(phase),
                seen[0],
                f.loads,
                "recovered",
                f.tx.hex(),
            )
        phase = None
        b.set(0x200000BB, 0)
        b.set(READY, 1)
    print(
        "PASS",
        SHA,
        short,
        "partial commands",
        drops,
        "shifted D0",
        events,
        "pending D0",
        masked,
        "during masked sections",
    )


if __name__ == "__main__":
    run()
