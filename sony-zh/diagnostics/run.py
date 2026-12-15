"""Build two diagnostic images from an already rebuilt release. Use a fresh output folder."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

import it32_guard
import v100s_guard
from pins_diagnostic import IT, V100

here = Path(__file__).resolve().parent
src = here.parent
root = src.parent
base = src / "build/baseline"
vs = root / "V100/source/multi-layout02"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    if not __debug__ or os.getenv("PYTHONOPTIMIZE") or args.jobs < 1:
        parser.error("Enable assertions and use at least one job")
    target = args.dest.resolve()
    if target.exists():
        parser.error("Choose a new output directory")
    zig = os.getenv("IT32_ZIG") or shutil.which("zig")
    if not zig:
        import ziglang

        zig = Path(ziglang.__file__).parent / ("zig.exe" if os.name == "nt" else "zig")
    os.environ["IT32_ZIG"] = str(Path(zig).resolve())
    expected = json.loads((here / "parents.json").read_text())
    for key, digest in expected.items():
        assert sha256((base / key).read_bytes()).hexdigest() == digest, key
    it = target / "it"
    vo = target / "v100"
    logs = target / "logs"
    lab = target / "lab"
    it32_guard.build(base / "it", it)
    v100s_guard.build(base / "v100", vo)
    for p, digest in ((it / it32_guard.NAME, IT), (vo / v100s_guard.NAME, V100)):
        assert sha256(p.read_bytes()).hexdigest() == digest, p
    if not args.test:
        return
    logs.mkdir()
    (vo / "checks").mkdir()
    (it / "checks").mkdir()
    shutil.copytree(src / "build/lab/inputs", lab / "inputs")
    for key in expected:
        dst = target / key
        if dst.is_file():
            continue
        dst.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(base / key, dst)
    for p in (base / "v100").glob("?.json"):
        if p.name != "S.json":
            shutil.copyfile(p, vo / p.name)
    env = dict(
        os.environ,
        REPO=str(root),
        SRC=str(src),
        LAB=str(lab),
        OUT=str(it),
        VO=str(vo),
        D7=str(src / "Test7"),
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUTF8="1",
    )
    tasks = []

    def add(tag, path, *args, old=False):
        tasks.append((tag, path, args, old))

    for t in (0, 380, 420, 680):
        add(f"cycle-{t}", here / "v100s_cycles.py", vo, t, 10)
    add("pair", here / "paired.py", vo, 6)
    add("cross", vs / "cross.py")
    add("it-stress", src / "stress.py", 0, 8, "--peak")
    add("previous-race", here / "v100s_replay.py", base / "v100", "--baseline")
    add("candidate-race", here / "v100s_replay.py", vo)
    add("wake", here / "wake.py")
    for name in ("smoke", "replay"):
        add("v-" + name, vs / (name + ".py"), "S")
    add("sony", src / "sony_test.py")
    add("preset", src / "linked_preset.py")
    add("dial", src / "dial_test.py", 0)
    add("compare", here / "compare.py")
    for label, old in (("previous", True), ("candidate", False)):
        for name in ("matrix", "menu", "faults"):
            add(label + "-" + name, here / "it32_replay.py", name, old=old)
        for name in ("auxiliary", "camera", "overlap"):
            add(label + "-" + name, here / (name + ".py"), old=old)

    def replay(task):
        tag, path, args, old = task
        with (logs / (tag + ".log")).open("wb") as log:
            result = subprocess.run(
                [sys.executable, "-Bu", path, *map(str, args)],
                cwd=path.parent,
                env=dict(env, OUT=str(base / "it")) if old else env,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        print(tag, "OK" if not result.returncode else "FAILED", flush=True)
        return tag if result.returncode else None

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        failures = list(filter(None, pool.map(replay, tasks)))
    if failures:
        raise RuntimeError(f"{failures} failed, see {logs}")

    def records(prefix, task, starts):
        return [
            line
            for line in (logs / (prefix + "-" + task + ".log")).read_text().splitlines()
            if line.startswith(starts)
        ]

    for name, starts, count in [
        ("auxiliary", ("normal ",), 56),
        ("camera", ("D0/B0/DMA ", "trigger "), 487),
        ("matrix", ("M ",), 9),
        ("overlap", ("pending ",), 98),
    ]:
        lhs, rhs = [
            records(prefix, name, starts) for prefix in ("previous", "candidate")
        ]
        assert len(lhs) == count and lhs == rhs, name
        print("MATCH", name, len(lhs))
    print("PASS", len(tasks), "tasks")


if __name__ == "__main__":
    main()
