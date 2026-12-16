"""Drive the packaged V100 firmware with native pointer and encoder samples."""

from pathlib import Path
import sys, json, hashlib, traceback

H = Path(__file__).resolve().parent
V = H.parent.parent / "V100/source/multi-layout02"
sys.path.insert(0, str(V))
from vsim import Board

cfg = json.loads((V / "mounts.json").read_text())
S = 0x1000FBC0


def run(m):
    c = cfg[m]
    out = H / "output/v100"
    path = out / c["name"]
    image = path.read_bytes()
    b = Board(m, image)
    u = b.u
    digest = hashlib.sha256(image).hexdigest()
    assert digest == json.loads(path.with_suffix(".json").read_text())["output"]
    folder = out / "screens" / m
    folder.mkdir(parents=True, exist_ok=True)
    root = b.rd(b.ui + 0x68)
    nav = json.loads((H / "zoom_mounts.json").read_text())[m]
    listing = b.rd(nav["gr_list"])
    count = b.rd(b.rd(listing + 8) + 4)
    assert count in (16, 17)
    print(m, digest, "rows", count)

    def feed(x, y, down=1, dt=16):
        b.call(c["tick"], dt)
        b.feed("touch", down, x, y)

    def tap(x, y):
        feed(x, y)
        feed(x, y, 0)

    def drag(points):
        for x, y in points:
            feed(x, y)
        feed(x, y, 0)

    def row(i):
        return list(u.mem_read(S + 4 * i, 4))

    def byte(k):
        return u.mem_read(S + k, 1)[0]

    def shot(tag):
        print(
            m,
            tag,
            "root",
            hex(b.rd(root + 16)),
            "sel top field page",
            list(u.mem_read(S + 72, 4)),
            "A",
            row(0),
            "B",
            row(1),
            flush=True,
        )
        b.call(c["layout"], root)
        b.call(dict(S=0x34D10, F=0x34CA0, C=0x34BC4, N=0x343F0, O=0x341A4)[m], root)
        b.take(tag, folder)
        pixels = memoryview(b.frames[-1]).cast("H")
        assert len(set(pixels[480 * 42 : 480 * 300])) > 8
        return pixels

    def zoom_state(on):
        assert ((b.rd(root + 16) & 0xFE000000) == 0x5A000000) == on
        assert (b.rd(listing + 28) & 1) == int(not on) and (
            b.rd(b.call(c["child"], root, 15) + 28) & 1
        ) == int(on)

    def sync():
        b.wire.clear()
        b.call(c["sync"], 0)
        w = b.wire
        a = [
            tuple(w[i + 2 : i + 5])
            for i in range(len(w) - 6)
            if w[i : i + 2] == b"\x7f\xa9" and w[i + 5 : i + 7] == b"\x35\x3b"
        ]
        print(m, "sync", a[:12])
        return a

    tap(24, 78)
    tap(24, 159)
    tap(24, 159)
    shot("start")
    assert b.rd(S + 64) >> 16 == 3
    for x in [249, 230, 211, 192, 173]:
        feed(x, 164, 1, 85)
    feed(173, 164, 0)
    shot("slow")
    assert row(1)[0] == 33
    for x in [249, 230, 211, 192, 173]:
        feed(x, 84, 1, 16)
    feed(173, 84, 0)
    pix = shot("fast")
    assert row(0)[0] == 90
    assert pix[118 * 480 + 57] == 0xFD00 and all(
        0xFD00 not in pix[y * 480 + 55 : y * 480 + 360] for y in range(51, 108)
    )
    for x in [268, 201, 114]:
        feed(x, 84)
    feed(x, 84, 0)
    pix = shot("low")
    assert row(0)[0] == 100 and pix[118 * 480 + 48] == 0xFD00
    tap(428, 88)
    assert byte(75) == 1
    drag([(360, 203), (360, 130)])
    drag([(115, 203), (115, 166)])
    pix = shot("frequency")
    assert row(0)[:3] == [100, 3, 5]
    assert pix[118 * 480 + 48] != 0xFD00
    tap(242, 330)
    assert byte(75) == 0
    shot("pair")
    trace = []
    for y in [253, 233, 216, 190, 179, 162, 145]:
        feed(233, y)
        shot("slide" + str(y))
        trace.append(byte(73) * 86 + byte(80))
    feed(233, 145, 0)
    assert trace == [0, 20, 37, 63, 74, 91, 108]
    print(m, "scroll", trace)
    shot("settled")
    tap(84, 328)
    shot("zoom")
    zoom_state(True)
    y = 164 if count == 17 else 81
    tap(399, y)
    shot("zoomA")
    assert row(0)[3] == 1 and row(1)[3] == 0
    tap(417, y)
    assert row(0)[3] == 2
    drag([(16, 199), (48, 199), (85, 199), (131, 199), (194, 199)])
    b.settle()
    shot("back")
    zoom_state(False)
    drag([(x, 100) for x in [465, 415, 350, 295, 203]])
    shot("zoomSwipe")
    zoom_state(True)
    tap(237, 330)
    zoom_state(False)
    a = sync()
    assert (
        all((10, k, v) in a for k, v in [(189, 100), (190, 3), (191, 5), (178, 28)])
        and (11, 189, 33) in a
    )
    original = bytes(u.mem_read(S, 64))
    tap(332, 18)
    assert byte(75) == 3
    shot("linkPick")
    tap(119, 277)
    shot("linkValue")
    b.feed("wheel", diff=1)
    assert row(0)[0] == 97 and row(1)[0] == 30
    tap(74, 180)
    assert bytes(u.mem_read(S, 64)) == original
    tap(415, 30)
    tap(124, 52)
    tap(119, 277)
    tap(315, 30)
    tap(404, 292)
    assert row(0) == [97, 3, 5, 2] and row(1)[0] == 33
    tap(406, 180)
    tap(415, 30)
    tap(429, 209)
    assert not byte(75) and row(0) == [97, 3, 5, 2] and row(1)[0] == 33
    tap(332, 18)
    tap(119, 277)
    tap(230, 202)
    tap(95, 251)
    assert byte(74) == 3
    tap(340, 304)
    assert row(0)[2] == 6
    tap(74, 180)
    assert row(0) == [97, 3, 5, 2]
    tap(415, 30)
    tap(429, 209)
    assert not byte(75)
    print(
        "PASS", m, "relative drag, minimum, frequency, scroll, native zoom, RF and link"
    )


if __name__ == "__main__":
    assert __debug__
    failed = []
    for m in sys.argv[1:] or cfg:
        try:
            run(m)
        except Exception:
            failed.append(m)
            traceback.print_exc()
    assert not failed, failed
