"""Replay each firmware suite once and keep separate, complete logs."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

H = Path(__file__).resolve().parent


def replay(name):
    log = H / "output" / (name + ".log")
    with log.open("wb") as f:
        result = subprocess.run(
            [sys.executable, "-B", "-u", H / (name + ".py")],
            cwd=H,
            stdout=f,
            stderr=subprocess.STDOUT,
        )
    passed = sum(line.startswith("PASS ") for line in log.read_text().splitlines())
    print(name, passed, "checks", result.returncode, log, flush=True)
    return not result.returncode


if __name__ == "__main__":
    assert __debug__
    with ThreadPoolExecutor(max_workers=3) as pool:
        ok = list(
            pool.map(
                replay,
                [
                    "testit",
                    "testv",
                    "testrx",
                    "test_pulse",
                    "test_multi",
                    "test_link",
                    "test_ttl10",
                    "test_step",
                    "test_drawer",
                    "test_frames",
                ],
            )
        )
    sys.exit(0 if all(ok) else 1)
