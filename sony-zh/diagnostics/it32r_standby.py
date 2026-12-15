"""Build the all-mount standby candidate from the pinned linked iT32R only."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from elf import branch, contents  # noqa: E402

NAME = "iT32R_V1.02.bin"
BASE, START, LIMIT = 0x0800C000, 0x080AAABA, 0x080AAB00
LINK = START & ~3
MD5 = 0xE1000
PARENT = "7a9680d971b93fbbbd726d487231667593e387b9cf028950a913819cfb1b1f10"
TEST1 = "b4e65df7f42454640609784b8581cc5c03ab447e019a535faa6e0ee2d17100f6"
OUTPUT = "bbc455c9df38cd24344be5a06f84e008d32c3ecece466f573ed99b52f0004e7a"
SONY = "4943f308173f7063c03ef217859589dc222f7504fc2e87fa0171964afb814049"
BRANDS = {"C": 1, "N": 2, "S": 3, "O": 4, "F": 5, "L": 7}
NATIVE = dict(lcd_on=0x8015604, lcd_off=0x80155D4, gpio_set=0x803D926)
HOOKS = [
    (0x802F09E, "resume_lcd", "lcd_on", True),
    (0x801879C, "ready_led", "gpio_set", False),
    (0x802EFA8, "standby_led", "gpio_set", True),
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build(image, out):
    data = image.read_bytes()
    if (
        not __debug__
        or sha(data) != PARENT
        or image.resolve() == (out / NAME).resolve()
    ):
        raise ValueError("Require linked iT32R parent, assertions and separate output")
    assert (
        len(data) == MD5 + 41
        and data[MD5 : MD5 + 16] == hashlib.md5(data[:MD5]).digest()
    )
    assert sha(data[0xC1000:0xCB000]) == SONY
    pos = START - BASE
    assert data[pos : LIMIT - BASE] == b"\xff" * (LIMIT - START)
    zig = os.environ.get("IT32_ZIG", "zig")
    assert subprocess.check_output([zig, "version"]).strip() == b"0.16.0"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "link.ld").write_text(
            "".join(f"{key} = {addr + 1:#x};\n" for key, addr in NATIVE.items())
            + f"SECTIONS {{ .link0 {LINK:#x} : {{ *(.text*) }} /DISCARD/ : {{ *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) }} }}"
        )
        subprocess.run(
            [
                zig,
                "cc",
                "-target",
                "thumb-freestanding-eabi",
                "-mcpu=cortex_m4",
                "-nostdlib",
                "-Wl,-e,resume_lcd",
                "-Wl,-T,link.ld",
                HERE / "it32r_standby.S",
                "-o",
                "standby.elf",
            ],
            cwd=t,
            check=True,
        )
        sections, syms = contents(t / "standby.elf")
    section = sections.pop(LINK)
    assert section[: START - LINK] == b"\0\0"
    blob = section[START - LINK :]
    assert not sections and len(blob) == LIMIT - START and syms["resume_lcd"] == START
    for addr in NATIVE.values():
        assert (
            sum(
                blob[i : i + 4] == branch(START + i, addr)
                for i in range(0, len(blob) - 3, 2)
            )
            == 1
        )
    result = bytearray(data)
    edits = []
    for addr, key, old, link in HOOKS:
        a = addr - BASE
        assert data[a : a + 4] == branch(addr, NATIVE[old], link) and START <= syms[
            key
        ] < START + len(blob)
        result[a : a + 4] = branch(addr, syms[key], link)
        edits.append([a, a + 4, key])
    result[pos : pos + len(blob)] = blob
    edits.append([pos, pos + len(blob), "standby"])
    result[MD5 : MD5 + 16] = hashlib.md5(result[:MD5]).digest()
    edits.append([MD5, MD5 + 16, "MD5"])
    cursor = 0
    for left, right, _ in sorted(edits):
        assert cursor <= left < right and data[cursor:left] == result[cursor:left]
        cursor = right
    assert (
        len(data) == len(result)
        and result[cursor:] == data[cursor:]
        and result[0xA0000:MD5] == data[0xA0000:MD5]
    )
    digest = sha(result)
    print(NAME, digest, len(blob), hex(START))
    if digest != OUTPUT:
        raise ValueError("Unexpected output")
    out.mkdir(exist_ok=True, parents=True)
    (out / NAME).write_bytes(result)
    (out / "R.json").write_text(
        json.dumps(
            dict(parent=PARENT, output=OUTPUT, sony=SONY, edits=edits, symbols=syms),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    build(a.image, a.out)
