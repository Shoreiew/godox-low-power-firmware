"""Compare the RC9 post-STOP state on the two V100S images."""

import hashlib
import os
import sys
from itertools import product
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "V100/source/rc9-rtc-standby-test1")
)
from check_sony_wake import trace


def main():
    imgs = [
        (p / "V100S_V1.06.bin").read_bytes()
        for p in [Path(os.environ["SRC"]) / "build/baseline/v100", Path(os.environ["VO"])]
    ]
    assert [hashlib.sha256(x).hexdigest() for x in imgs] == [
        "088a79e9d20c966977bc6216b2157d3ea1f029eb2738110ebe4d49badfe8356c",
        "6e9e80e9555e4fc8c49239ceb4ec34eccf7f36cc63b85f32947d0258c57f5014",
    ]
    n = 0
    for role, irq, high, (rtc, mask) in product(
        (0, 3), (0x8000, 0x100), (0, 1), ((0, 0), (1, 0), (0, 3))
    ):
        a, b = [trace(img, role, irq, high, rtc, mask) for img in imgs]
        print(role, hex(irq), high, rtc, mask, a, b)
        assert a == b
        n += 1
    print("PASS", n, "post-STOP cases match release")


if __name__ == "__main__":
    main()
