"""Build a separate V100S swipe candidate from the exact published RoleGuard image."""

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

BASE = 0x08008000
NAME = "V100S_V1.06.bin"
PARENT = "6e9e80e9555e4fc8c49239ceb4ec34eccf7f36cc63b85f32947d0258c57f5014"
CANDIDATE = "66020e5108ffbae7ff9635fa549f7b3b5985bdad45dd15a734aa709cd50357c5"
# S-layout.json, RC9 navigation preview. The transparent font margins are gone.
FIRST, LIMIT = 0x577B0, 0x5791C
HOOKS = [
    (0x08092A16, "defer_panel", False, bytes.fromhex("e0790528")),
    (0x0801D196, "end_contact", True, bytes.fromhex("00680068")),
    (0x08037FF4, "input_gate", True, branch(0x08037FF4, 0x0809E8C0, True)),
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(image, out):
    data = image.read_bytes()
    if not __debug__ or digest(data) != PARENT:
        raise ValueError("Require S V1.06 RoleGuard and assertions enabled")
    if image.resolve() == (out / NAME).resolve():
        raise ValueError("Choose a separate output directory")
    assert len(data) == 1013192 and data[FIRST:LIMIT] == b"\xff" * (LIMIT - FIRST)
    assert data[0x1514C:0x15156].hex() == "02480021417001737047"
    assert data[0x8AA1C:0x8AA20].hex() == "606ea0b1"
    assert data[0x8AA4A:0x8AA4C].hex() == "70bd"
    assert data[0x23D9C:0x23D9E].hex() == "fee7"
    assert data[0x31CCA:0x31CCC].hex() == "fee7"
    zig = os.environ.get("IT32_ZIG", "zig")
    assert subprocess.check_output([zig, "version"]).strip() == b"0.16.0"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "link.ld").write_text("""
            native_unlock = 0x0801d14d;
            default_display = 0x080316c5;
            panel_checks = 0x08092a1d;
            native_read = 0x08021051;
            input_chain = 0x0809e8c1;
            SECTIONS {
              .link0 0x0805f7b0 : { *(.text*) }
              /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) }
            }
        """)
        subprocess.run(
            [
                zig,
                "cc",
                "-target",
                "thumb-freestanding-eabi",
                "-mcpu=cortex_m4",
                "-nostdlib",
                "-Wl,-e,defer_panel",
                "-Wl,-T,link.ld",
                HERE / "v100s_swipe.S",
                "-o",
                "swipe.elf",
            ],
            cwd=t,
            check=True,
        )
        sections, symbols = contents(t / "swipe.elf")
    blob = sections.pop(BASE + FIRST)
    assert not sections and FIRST + len(blob) <= LIMIT
    assert (symbols["on_unlock"] | 1).to_bytes(4, "little") in blob
    edits = []
    result = bytearray(data)
    for pc, name, link, original in HOOKS:
        pos = pc - BASE
        assert data[pos : pos + 4] == original and FIRST <= symbols[
            name
        ] - BASE < FIRST + len(blob)
        result[pos : pos + 4] = branch(pc, symbols[name], link)
        edits.append([pos, pos + 4, name])
    result[FIRST : FIRST + len(blob)] = blob
    edits.append([FIRST, FIRST + len(blob), "swipe"])
    cursor = 0
    for a, b, _ in sorted(edits):
        assert cursor <= a < b < 0xB8000 and data[cursor:a] == result[cursor:a]
        cursor = b
    assert result[cursor:] == data[cursor:] and len(data) == len(result)
    assert data[0xB8000:] == result[0xB8000:]
    if digest(result) != CANDIDATE:
        raise ValueError("Build differs from the replayed candidate")
    out.mkdir(exist_ok=True, parents=True)
    (out / NAME).write_bytes(result)
    meta = dict(parent=PARENT, output=digest(result), edits=edits, symbols=symbols)
    (out / "S.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(NAME, meta["output"], len(blob), "bytes at", hex(FIRST))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.image, args.out)
