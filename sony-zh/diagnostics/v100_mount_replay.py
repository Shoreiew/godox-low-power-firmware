"""One native touch replay per invocation for a pinned C/F/O/N image."""

import argparse
import hashlib
import json
from pathlib import Path
from v100s_swipe_replay import SensorBoard, SCENARIOS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("scenario", choices=SCENARIOS)
    args = p.parse_args()
    mount = args.image.name[4]
    data = args.image.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    here = Path(__file__).resolve().parent
    parent = json.loads((here / "pre_swipe.json").read_text())["v100/" + args.image.name]
    if not __debug__ or mount not in "CFON":
        raise ValueError("Require C/F/O/N with assertions")
    if sha != parent:
        from v100_mount_swipe import OUTPUT

        if OUTPUT.get(mount) != sha:
            raise ValueError("Unexpected image")
    print(mount, args.scenario, sha, flush=True)
    args.out.mkdir(exist_ok=False, parents=True)
    s = SensorBoard(data, args.out, mount)
    try:
        SCENARIOS[args.scenario](s)
        print(
            "DONE",
            s.state(),
            "LCD",
            s.lcd_updates,
            "packets",
            s.packets,
            "trap",
            s.trap,
        )
    finally:
        (args.out / "samples.csv").write_text(
            "ms,sensor,pressed\n" + "".join(f"{a},{b},{c}\n" for a, b, c in s.reads)
        )


if __name__ == "__main__":
    main()
