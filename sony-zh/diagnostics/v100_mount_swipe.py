"""Build standalone swipe candidates. Only accept the four exact RoleGuard parents."""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from v100s_swipe import BASE, HERE, branch, contents, digest

# Offsets in the respective RoleGuard images. First/limit use the remaining
# aligned ranges from RC9 navigation. The second range on N is now in use.
PORTS = {
    "C": (0x8AA9A, 0x578C4, 0x579A0, 0x7E0B4, 0x7B054),
    "F": (0x8AA86, 0x57820, 0x5798C, 0x7E0F8, 0x7B040),
    "O": (0x89D42, 0x56ADC, 0x56C48, 0x7D3B4, 0x7A2FC),
    "N": (None, 0x964D0, 0x9656C, None, None),
}
OUTPUT = {
    "C": "5da7718ea135d25ef58a95a3d09be3e30ec41019d2570f87986bc85f12c6bfc7",
    "F": "6e05c63ab26a2667270095b55ebc5ad8dc4361ae7b47bd401e73316806c144e5",
    "N": "dacaed13577e6026f745f2fe13c3827bb6c07e57b275abd76367f36b012f324a",
    "O": "d5289c3b9f91a64a11390e01d6906b75b5721c8db33578777dfe6d538d6f55c4",
}


def build(image, out):
    m = image.name[4]
    site, first, limit, picker, preset = PORTS[m]
    c = json.loads(
        (HERE.parents[1] / "V100/source/multi-layout02/mounts.json").read_text()
    )[m]
    data = image.read_bytes()
    name = c["name"]
    parent = json.loads((HERE / "pre_swipe.json").read_text())["v100/" + name]
    if (
        not __debug__
        or image.name != name
        or digest(data) != parent
        or image.resolve() == (out / name).resolve()
    ):
        raise ValueError(
            "Require matching published image, assertions and separate output"
        )
    assert data[first:limit] == b"\xff" * (limit - first)
    nav = c["nav"]
    read = c["heap"] - 0x1D2E
    chain = c["input"] - 8
    unlock = nav - 16
    assert data[nav + 0x34 : nav + 0x40].hex() == "bd4801240021006800684476"
    assert data[read - 6 : read].hex() == "6946d8f80800" and data[
        read : read + 4
    ] == branch(read, chain, True)
    assert data[read + 4 : read + 10].hex() == "d8f808009df8"
    hooks = [(nav + 0x3A, "end_contact", True), (read, "input_gate", True)]
    defines = [f"-DTOUCH_PTR={c['group'] - 12:#x}"]
    externals = {"native_read": c["read"], "input_chain": chain}
    if site:
        assert data[unlock : unlock + 10].hex() == "02480021417001737047"
        assert int.from_bytes(data[nav - 4 : nav], "little") == c["screen"]
        assert data[site - 4 : site] == branch(site - 4, nav, True)
        assert data[site : site + 10].hex() == "e079052816d1606ea0b1"
        assert data[site + 0x34 : site + 0x36].hex() == "70bd"
        for offset, target in [
            (14, c["child"]),
            (34, c["child"]),
            (40, picker),
            (48, preset),
        ]:
            assert data[site + offset : site + offset + 4] == branch(
                site + offset, target, True
            )
        assert data[picker : picker + 4] == branch(picker, site - 0x526)
        assert data[c["ready"] + 14 : c["ready"] + 20].hex() == "0148c0687047"
        externals.update(
            native_unlock=unlock, default_display=c["ready"] + 14, panel_checks=site + 6
        )
        defines += [
            f"-DUNLOCK_FN={BASE + unlock + 1:#x}",
            f"-DUI_BASE={c['screen']:#x}",
            f"-DROLE_PTR={c['role']:#x}",
        ]
        hooks.insert(0, (site, "defer_panel", False))
    else:
        defines += ["-DCONTACT_ONLY"]
    zig = os.environ.get("IT32_ZIG", "zig")
    assert subprocess.check_output([zig, "version"]).strip() == b"0.16.0"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "link.ld").write_text(
            "".join(f"{key} = {BASE + val + 1:#x};\n" for key, val in externals.items())
            + f"SECTIONS {{ .link0 {BASE + first:#x} : {{ *(.text*) }} /DISCARD/ : {{ *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) }} }}"
        )
        subprocess.run(
            [
                zig,
                "cc",
                "-target",
                "thumb-freestanding-eabi",
                "-mcpu=cortex_m4",
                "-nostdlib",
                *defines,
                "-Wl,-e," + hooks[0][1],
                "-Wl,-T,link.ld",
                HERE / "v100s_swipe.S",
                "-o",
                "swipe.elf",
            ],
            cwd=t,
            check=True,
        )
        sections, syms = contents(t / "swipe.elf")
    blob = sections.pop(BASE + first)
    assert (
        not sections
        and first + len(blob) <= limit
        and syms[hooks[0][1]] == BASE + first
    )
    if site:
        assert (syms["on_unlock"] | 1).to_bytes(4, "little") in blob and len(
            blob
        ) == 192
    else:
        assert "on_unlock" not in syms
    edits = []
    result = bytearray(data)
    for pos, key, link in hooks:
        assert BASE + first <= syms[key] < BASE + first + len(blob)
        result[pos : pos + 4] = branch(BASE + pos, syms[key], link)
        edits.append([pos, pos + 4, key])
    result[first : first + len(blob)] = blob
    edits.append([first, first + len(blob), "swipe"])
    cur = 0
    for left, right, _ in sorted(edits):
        assert cur <= left < right < 0xB8000 and result[cur:left] == data[cur:left]
        cur = right
    assert (
        len(result) == len(data)
        and result[cur:] == data[cur:]
        and result[0xB8000:] == data[0xB8000:]
    )
    print(name, digest(result), len(blob), hex(first))
    if digest(result) != OUTPUT[m]:
        raise ValueError("Unexpected output")
    out.mkdir(exist_ok=True, parents=True)
    (out / name).write_bytes(result)
    (out / (m + ".json")).write_text(
        json.dumps(
            dict(parent=parent, output=digest(result), edits=edits, symbols=syms),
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
