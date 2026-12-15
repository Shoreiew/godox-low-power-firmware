"""V100 touch-only regression. No wheel events, SET presses or injected row values."""
import json
import os
import sys
from hashlib import sha256
from pathlib import Path

from vsim import Board, swipe
import link_steps_v as link


def check(mount):
    out = Path(os.environ['VO'])
    config = json.loads(Path(__file__).with_name('mounts.json').read_text())[mount]
    image = (out / config['name']).read_bytes()
    assert sha256(image).hexdigest() == json.loads((out / (mount + '.json')).read_text())['output']
    ui = Board(mount, image)
    panel = 0x1000fbc0

    def tap(x, y):
        ui.feed('touch', 1, x, y)
        ui.feed('touch', 0, x, y)

    def rows():
        return [list(ui.u.mem_read(panel + 4*i, 4)) for i in range(16)]

    def offsets():
        return bytes(ui.u.mem_read(panel + 165, 8))

    def plus():
        tap(356, 300)

    def minus():
        tap(121, 300)

    tap(24, 78)
    tap(24, 159)
    tap(24, 159)
    assert ui.rd(panel+64) >> 16 == 3
    base = rows()
    assert base[:2] == [[20, 1, 1, 0]]*2
    tap(334, 23)
    link.pick(tap)
    tap(345, 115)  # No members: Select must not fall through to All.
    minus()
    assert rows() == base and not any(offsets())
    tap(115, 115)
    minus()
    for i in (2, 3, 4):
        link.field(tap, i)
        plus()
    assert rows()[:2] == [[23, 2, 2, 1]]*2 and rows()[2:] == base[2:]
    assert offsets() == bytes([255, 1, 1, 1, 0, 0, 0, 0])
    link.apply(tap)
    saved = rows()
    assert not any(offsets())
    tap(198, 43)
    link.pick(tap, [0])
    plus()
    assert rows()[0][3] == 2 and rows()[1:] == saved[1:]
    swipe(ui, [(222, 203), (251, 203), (251, 203)])
    assert rows()[0][3] == 4 and rows()[1:] == saved[1:]
    tap(392, 43)
    assert rows() == saved and not any(offsets())
    for i in (1, 2, 3, 4):
        link.field(tap, i)
        (minus if i == 1 else plus)()
    assert rows()[0] == [27, 3, 3, 2] and rows()[1:] == saved[1:]
    link.done(tap)
    saved = rows()
    swipe(ui, [(x, 40) for x in range(10, 221, 30)])
    tap(240, 181)
    link.pick(tap, [1])
    minus()
    assert rows()[1][0] == 27 and rows()[0] == saved[0]
    tap(203, 45)
    tap(390, 299)
    assert rows() == saved and not any(offsets())
    tap(432, 210)
    assert ui.u.mem_read(panel+75, 1)[0] == 0
    assert ui.u.mem_read(ui.ui+7, 1)[0] == 5
    print('PASS', mount, 'touch only: both entrances, four fields, All, Select, empty Select, drag, apply, reset, clear, exit')


if __name__ == '__main__':
    check(sys.argv[1])
