"""Build the V100 role-change overlay from the pinned Layout02 binary. No OTA or device I/O."""

import argparse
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

B = 0x08008000
NAME = "V100S_V1.06.bin"  # Existing S-only runner.
# Offsets in each exact Layout02 image; the original camera filter is in RC9.
# request site / page variable / sender construction routine (absolute address)
PORTS = {
    "S": (0x8AB12, 0x200003E8, 0x0804C704),
    "C": (0x8AB12, 0x200003EB, 0x0804C534),
    "F": (0x8AB12, 0x20000398, 0x0804C75C),
    "O": (0x8AB12, 0x200003E8, 0x0804BA44),
    "N": (0x96D0E, 0x200003A8, 0x0804BCAC),
}


def digest(d):
    return hashlib.sha256(d).hexdigest()


def build(src, dst, mount="S"):
    cfg = json.loads(
        (here.parents[1] / "V100/source/multi-layout02/mounts.json").read_text()
    )[mount]
    name = cfg["name"]
    sha = json.loads((here / "parents.json").read_text())["v100/" + name]
    data = (src / name).read_bytes()
    if not __debug__ or digest(data) != sha:
        raise ValueError(f"Require original {name} Layout02 with assertions enabled")
    meta = json.loads((src / f"{mount}.json").read_text())
    assert meta["output"] == sha and name.startswith("V100" + mount + "_")
    site, req, gr = PORTS[mount]
    load = cfg["nav"] + 0x1C4
    active = cfg["ready"] + 0x9E
    child = cfg["child"]
    remove = child - 0x9C8
    # Only use the reclaimed 32 px glyph area after the Multi program.
    [(left, end)] = [
        (l, r) for l, r, k in meta["edits"] if k == "Multi panel and transport"
    ]
    limit = cfg["fonts"][0][2] + 35322
    start = (end + 3) & ~3
    assert (
        cfg["fonts"][0][2] < left < end <= start < limit < 0xB8000
        and limit - start == 118
    )
    assert data[site : site + 8].hex() == "022818bf107006bc"
    assert data[site + 14 : site + 22] == req.to_bytes(4, "little") + cfg[
        "role"
    ].to_bytes(4, "little")
    assert data[load : load + 4] == branch(load, gr - B, True)
    assert data[load + 4 : load + 14].hex() == "00942823c8225146a86e"
    assert data[active : active + 18].hex() == "10b520b9fff7b4ff002808bf10bd006910bd"
    assert data[child : child + 12].hex() == "8068002808bf7047002902da"
    assert data[remove : remove + 18].hex() == "2de9f041064602f0adf8002e0cbf00257568"
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        (t / "link.ld").write_text(
            f"build_gr = {gr};\nactive = {B + active + 1};\nchild = {B + child + 1};\nremove_obj = {B + remove + 1};\nresume = {B + site + 6};\nSECTIONS {{ .link0 {B + start} : {{ *(.text*) }} /DISCARD/ : {{ *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) }} }}"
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
                f"-DROLE_SCREEN={cfg['screen']:#x}",
                "-Wl,-e,request",
                "-Wl,-T,link.ld",
                here / "v100s.S",
                "-o",
                "guard.elf",
            ],
            cwd=t,
            check=True,
        )
        sections, syms = contents(t / "guard.elf")
    blob = sections.pop(B + start)
    assert not sections and start + len(blob) <= limit and syms["request"] == B + start
    edits = [
        (site, branch(site, start) + b"\x00\xbf"),
        (load, branch(load, syms["sender_load"] - B, True)),
        (start, blob),
    ]
    image = bytearray(data)
    for pos, payload in edits:
        assert all(pos + len(payload) <= a or pos >= b for a, b, _ in meta["edits"])
        image[pos : pos + len(payload)] = payload
    assert image[0xB8000:] == data[0xB8000:] and len(data) == len(image)
    dst.mkdir(parents=True, exist_ok=True)
    assert (src / name).resolve() != (dst / name).resolve()
    (dst / name).write_bytes(image)
    meta.update(parent=sha, output=digest(image))
    meta["symbols"].update(syms)
    for pos, payload in edits:
        meta["edits"].append([pos, pos + len(payload), "V100 request guard"])
    (dst / f"{mount}.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(name, digest(image), len(blob), "bytes at", hex(start))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("dst", type=Path)
    p.add_argument("--mount", choices=[*PORTS, "all"], default="S")
    opt = p.parse_args()
    for key in PORTS if opt.mount == "all" else [opt.mount]:
        build(opt.src, opt.dst, key)
