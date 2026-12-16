"""Replay timer-driven refreshes without forcing a redraw between touches."""

from testv import Board, cfg, S, H


def run(m, c):
    b = Board(m, (H / "output/v100" / c["name"]).read_bytes())
    n = 0

    def feed(x, y, down=1):
        nonlocal n
        b.call(c["tick"], 16)
        b.feed("touch", down, x, y)
        b.call(c["anim"], 0)
        b.frames.clear()
        b.call(b.refresh, b.timer)
        for frame in b.frames:
            n += 1
            px = memoryview(frame).cast("H")
            if b.u.mem_read(S + 75, 1)[0] == 1:
                for line in range(130, 212):
                    for l, r in [(2, 238), (242, 478)]:
                        assert 0 not in px[line * 480 + l : line * 480 + r], (
                            m,
                            n,
                            line,
                        )
            else:
                offset = b.u.mem_read(S + 80, 1)[0]
                for line in range(42, 296):
                    if 2 <= (line - 42 + offset) % 86 < 80:
                        for l, r in [(46, 368), (372, 480)]:
                            assert 0 not in px[line * 480 + l : line * 480 + r], (
                                m,
                                n,
                                line,
                                offset,
                            )

    def tap(x, y):
        feed(x, y)
        feed(x, y, 0)

    feed(0, 0, 0)
    tap(24, 82 + 86 * c["shift"])
    if not b.rd(S + 64) & 0x10000:
        tap(24, 82 + 86 * c["shift"])
    for _ in range(2):
        tap(427, 82 + 86 * c["shift"])
        assert b.u.mem_read(S + 75, 1)[0] == 1
        for x in (360, 120):
            for y in (240, 235, 218, 204, 172, 143, 130, 155, 179, 198, 228, 240):
                feed(x, y)
            feed(x, 240, 0)
        tap(240, 330)
        assert not b.u.mem_read(S + 75, 1)[0]
    for y in (253, 233, 216, 190, 179, 162, 145, 126, 113, 86, 120, 161, 195, 232):
        feed(233, y)
    feed(233, 232, 0)
    assert n >= 25, n
    print("PASS", m, n, "frames", flush=True)


if __name__ == "__main__":
    for m, c in cfg.items():
        run(m, c)
