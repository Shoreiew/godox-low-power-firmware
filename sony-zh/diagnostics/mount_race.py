"""One delayed B0 request while the outgoing UI is locked, without a flash trigger."""

import argparse
import hashlib
import json
from pathlib import Path
from v100s_replay import Station, MOUNTS, here
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC


def run(folder, mount, candidate=False, burst=False):
    cfg = json.loads(
        (here.parents[1] / "V100/source/multi-layout02/mounts.json").read_text()
    )[mount]
    name = cfg["name"]
    image = (folder / name).read_bytes()
    sha = hashlib.sha256(image).hexdigest()
    expected = json.loads((here / "parents.json").read_text())["v100/" + name]
    meta = json.loads((folder / (mount + ".json")).read_text())
    assert (
        __debug__
        and sha == meta["output"]
        and (meta["parent"] if candidate else sha) == expected
    )
    print(name, sha, flush=True)
    s = Station(image, mount)

    def track(cpu, k, ptr, n, value, d):
        print(
            "page-write",
            s.now,
            hex(cpu.reg_read(UC_ARM_REG_PC)),
            value,
            s.state(),
            flush=True,
        )

    s.u.hook_add(UC_HOOK_MEM_WRITE, track, begin=s.req, end=s.req)
    s.enter()
    s.leave()
    if not burst:
        s.wait(420)
    print("before delayed request", s.state(), s.heap(), flush=True)
    assert s.state()[1:3] == (0, 0) and any(s.state()[3:5])
    where = "locked"
    try:
        if burst:
            # Identical ten-packet train to the previous S reproduction, one transition.
            for i in range(10):
                s.frame([1, 5, 1, 9][i % 4], (i // 2) % 3)
                print("packet", i, s.state(), flush=True)
                s.wait(80)
            s.wait(260)
        else:
            s.frame(5, 1)
            print("after delayed request", s.state(), flush=True)
            s.wait(1060)
        print("after unlock", s.state(), s.heap(), flush=True)
        if s.state()[1] == 1:
            s.check(1, 3)
            assert not candidate
            print("LATE-REQUEST-TAKEN", mount)
            return
        s.check(0, 0)
        where = "unlocked"
        s.frame(5, 1)
        s.wait(1060)
        s.check(1, 3)
    except AssertionError:
        if candidate or not s.trap:
            raise
        assert s.trap[0] == hex(s.oom) and s.trap[1] > s.trap[2][2]
        print("REPRODUCED", mount, where, s.trap)
        return
    print("PASS", mount, "B0", s.packets, "LCD", s.lcd_updates, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("mount", choices=list(MOUNTS))
    p.add_argument("--candidate", action="store_true")
    p.add_argument("--burst", action="store_true")
    a = p.parse_args()
    run(a.folder, a.mount, a.candidate, a.burst)
