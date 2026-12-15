"""Build the ordinary iT32 with its auxiliary guard and receiver font fix."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from elf import branch, contents
import rx_badge

B = 0x0800C000
SITE = 0x080113F0
START = 0x08095340
LIMIT = 0x08095400
NAME = "iT32/iT32_V1.18.bin"
SHA = "3a1f360d00064bb645ec6fee0e6b09741e436c1cc6f065c816b680e39d41673a"
SEAL = 0xE1000


def digest(d):
    return hashlib.sha256(d).hexdigest()


def seal(d):
    return hashlib.md5(d[:SEAL]).digest()


def build(src, dst):
    data = (src / NAME).read_bytes()
    if not __debug__ or digest(data) != SHA:
        raise ValueError("Require ordinary iT32 V1.18 release with assertions enabled")
    assert data[SEAL : SEAL + 16] == seal(data)
    assert data[SITE - B : SITE - B + 4] == branch(SITE, 0x803C484, True)
    assert data[START - B : LIMIT - B] == b"\xff" * (LIMIT - START)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "link.ld").write_text(
            f"original_aux = 0x803c484;\ncleanup = 0x8010e68;\nSECTIONS {{ .link0 {START} : {{ *(.text*) }} /DISCARD/ : {{ *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) }} }}"
        )
        zig = os.environ.get("IT32_ZIG", "zig")
        assert subprocess.check_output([zig, "version"]).strip() == b"0.16.0"
        subprocess.run(
            [
                zig,
                "cc",
                "-target",
                "thumb-freestanding-eabi",
                "-mcpu=cortex_m4",
                "-nostdlib",
                "-Wl,-e,aux_guard",
                "-Wl,-T,link.ld",
                here / "it32.S",
                "-o",
                "guard.elf",
            ],
            cwd=t,
            check=True,
        )
        sections, syms = contents(t / "guard.elf")
    blob = sections.pop(START)
    assert not sections and START + len(blob) <= LIMIT and syms["aux_guard"] == START
    edits = [(SITE - B, branch(SITE, START, True)), (START - B, blob)]
    image = bytearray(data)
    for pos, payload in edits:
        image[pos : pos + len(payload)] = payload
    image[SEAL : SEAL + 16] = seal(image)
    # Check the exact published AuxGuard image before the independent font edit.
    image = rx_badge.fix(image)
    assert (
        len(image) == len(data)
        and image[0xA0000:SEAL] == data[0xA0000:SEAL]
        and image[SEAL + 16 :] == data[SEAL + 16 :]
    )
    assert (src / NAME).resolve() != (dst / NAME).resolve()
    (dst / NAME).parent.mkdir(parents=True, exist_ok=True)
    (dst / NAME).write_bytes(image)
    meta = dict(
        parent=SHA,
        output=digest(image),
        symbols=syms,
        md5=seal(image).hex(),
        x5=digest(image[0xA0000:SEAL]),
        edits=[[pos, pos + len(payload)] for pos, payload in edits]
        + [[rx_badge.OFFSET, rx_badge.OFFSET + 4], [SEAL, SEAL + 16]],
    )
    (dst / "it32.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(NAME, digest(image), len(blob), "bytes at", hex(START))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
