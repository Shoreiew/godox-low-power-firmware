"""Replay normal-flash receiver group selection on iT32 or iT32R X5."""

import argparse
import os
from pathlib import Path

from PIL import Image

GROUPS = 'ABCDEF0123456789'
BADGE = (14, 28, 53, 68)  # includes the colored tile, excludes the step label
SRC = Path(__file__).resolve().parent


def replay(model, path, mode, dest):
    from lab import board

    dest.mkdir(parents=True, exist_ok=True)
    device = board(model, scene=0, mode=mode, path=path)
    device.dir = dest
    for address, value in ((0x20000828, 4), (0x20000B2C, 0), (0x2000082A, 10),
                           (0x20000843, 1), (0x1000FA4C, 1), (0x200000A4, 4),
                           (0x20000B87, 2), (0x1000FF48, 117)):
        device.set(address, value)
    device.scene(2)
    device.touch(0, 0, 2)
    frames = {}

    def capture(name, group):
        device.settle(3)
        device.capture(name)
        assert device.get(0x20000BE3) == 2 and not device.get(0x20000BDE), name
        assert device.get(0x2000082A) == int(group, 16), name
        assert device.get(0x20000B3B) == GROUPS.index(group) + 1, name
        with Image.open(dest / (name + '.png')) as frame:
            assert frame.size == (320, 172)
            frames[name] = (frame if name == 'grid' else frame.crop(BADGE)).tobytes()

    capture('A', 'A')
    for i, group in enumerate(GROUPS[1:] + 'A', 1):
        device.tap(32, 47)
        if i == 1:
            capture('grid', 'A')
        else:
            device.settle(3)
        slot = i % len(GROUPS)
        device.tap(23 + 39 * (slot % 8), 65 + 48 * (slot // 8))
        capture('backA' if group == 'A' else group, group)
    device.heap('receiver end')
    assert frames['A'] == frames['backA']
    assert len({frames[group] for group in GROUPS}) == len(GROUPS)
    return frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=int, choices=(0, 1), help='0 iT32, 1 iT32R X5')
    parser.add_argument('--image', type=Path, help='override the rebuilt firmware path')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled')
    os.environ.setdefault('REPO', str(SRC.parent))
    lab = Path(os.environ.setdefault('LAB', str(SRC / 'build/lab')))
    out = Path(os.environ.get('OUT', SRC / 'build/it'))
    r = args.model
    dest = lab / 'rx-badge' / str(r)
    reference = SRC / ('inputs/iT32R/iT32R_V1.02.input' if r else 'Test7/source/Test5.input')
    image = args.image or out / ('iT32R/iT32R_V1.02.bin' if r else 'iT32/iT32_V1.18.bin')
    expected = replay(r, reference, 0, dest / 'reference')
    for mode, name in enumerate(('TTL', 'M')):
        actual = replay(r, image, mode, dest / name)
        different = [key for key, pixels in expected.items() if actual[key] != pixels]
        assert not different, (image, name, different)
        print('PASS', name, '16 receiver badges, full grid, addresses and return to A')


if __name__ == '__main__':
    main()
