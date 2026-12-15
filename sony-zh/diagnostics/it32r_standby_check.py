"""Read-only consistency checks for the linked iT32R candidate. No CPU emulation."""
import argparse
import hashlib
import json
from pathlib import Path
from struct import unpack_from

from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs
from it32r_standby import BRANDS, HERE, NAME, PARENT, OUTPUT, SONY, sha

BASE, MD5 = 0x0800C000, 0xE1000
SLOTS = (0xA0000, 0xA8000, 0xB0000, 0xB8000, 0xC1000, 0xCB000, 0xD3000, 0xDC800)
# The entry at AAABA is adjacent to an earlier power guard. The next byte
# after 0x080AAAFF belongs to display data. Do not allow a wider write window.
WINDOWS = [(0xC79C, 4), (0x22FA8, 4), (0x2309E, 4), (0x9EABA, 70), (MD5, 16)]


def check_code(data):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    md.detail = True
    listing = []

    def block(pc, expected):
        seq = md.disasm(data[pc - BASE : pc - BASE + 128], pc)
        for text in expected:
            i = next(seq)
            actual = f"{i.mnemonic} {i.op_str}"
            if text.startswith("literal "):
                _, reg, value = text.split()
                assert i.mnemonic in ("ldr", "ldr.w") and i.op_str.startswith(reg + ", [pc,")
                addr = ((i.address + 4) & ~3) + i.operands[1].mem.disp
                loaded = unpack_from("<I", data, addr - BASE)[0]
                assert loaded == int(value, 16), (hex(i.address), hex(loaded))
                actual += f"  => {loaded:#010x}"
            else:
                assert actual == text, (hex(i.address), actual, text)
            listing.append(f"{i.address:#010x}  {actual}")
        return i.address + i.size

    # Verify the native GPIO port, mask, return style and the preserved clear.
    block(0x8018710, ["literal r0 40020400"])
    block(0x801879A, ["movs r1, #0x80", "b.w #0x80aaad0"])
    block(0x802EE3E, ["literal sl 200000a4"])
    block(0x802EEBE, ["literal fp 40020400"])
    block(0x802EFA4, ["movs r1, #0x80", "mov r0, fp", "bl #0x80aaae0", "movs r4, #0"])
    block(0x802EFF6, ["movs r1, #0x80", "mov r0, fp", "bl #0x803d920", "b.w #0x80a9918"])
    block(0x802F09E, ["bl #0x80aaaba", "ldrb.w r0, [sl]"])
    block(0x803D920, ["lsls r1, r1, #0x10", "str r1, [r0, #0x18]", "bx lr",
                      "str r1, [r0, #0x18]", "bx lr"])
    # Decode the entire patch, including literal pools, exits and bit tests.
    assert block(0x80AAAB6, ["b.w #0x8027a12"]) == 0x80AAABA
    assert block(0x80AAABA, [
        "literal r2 1000f900", "ldrb r3, [r2, #5]", "cbnz r3, #0x80aaacc",
        "ldrb r3, [r2, #1]", "cbz r3, #0x80aaacc", "ldrb r2, [r2]",
        "cbz r2, #0x80aaacc", "b.w #0x80155d4", "b.w #0x8015604",
    ]) == 0x80AAAD0
    assert block(0x80AAAD0, [
        "literal r2 1000f900", "ldrb r2, [r2, #1]", "cbz r2, #0x80aaaf4",
        "literal r2 2000009d", "ldrb r3, [r2]", "lsls r3, r3, #0x1b",
        "bmi #0x80aaaf2", "b #0x80aaaf4",
    ]) == 0x80AAAE0
    assert block(0x80AAAE0, [
        f"ldrb.w r2, [sl, #{0x20000A23 - 0x200000A4:#x}]", "cmp r2, #1", "bne #0x80aaaf4",
        f"ldrb.w r2, [sl, #{0x20000828 - 0x200000A4:#x}]", "cbz r2, #0x80aaaf2",
        "cmp r2, #3", "bne #0x80aaaf4", "lsls r1, r1, #0x10", "b.w #0x803d926",
    ]) == 0x80AAAF8
    return listing


def check_frames(slots):
    old = json.loads((HERE / "it32r_standby_frames.json").read_text())
    assert set(old) == set(BRANDS)
    counts = {}
    for mount, record in old.items():
        if mount == "S":
            # Historical Sony frames predate the M256 X5 change. They are
            # only inputs from Test1, not traces captured from this image.
            assert record["slot_sha256"] != slots[mount]
        else:
            assert record["slot_sha256"] == slots[mount]
        assert f"{mount}-97" in record["frames"]
        counts[mount] = len(record["frames"])
        for pair in record["frames"].values():
            idle, active = [bytes.fromhex(pair[name]) for name in ("idle", "meter")]
            for packet in (idle, active):
                assert len(packet) == 25 and packet[0] == 0xB0
                assert (sum(packet[:-1]) + 1) & 255 == packet[-1]
            assert (idle[8], active[8]) == (4, 0x44)
            assert [i for i in range(25) if idle[i] != active[i]] == [8, 24]
    assert counts == dict(C=3, N=3, F=3, O=2, L=2, S=1)
    return counts


def check(parent, candidate, manifest):
    if not __debug__:
        raise ValueError("Enable assertions")
    before, data = parent.read_bytes(), candidate.read_bytes()
    assert sha(before) == PARENT and sha(data) == OUTPUT
    assert len(before) == len(data) == MD5 + 41
    for image in (before, data):
        assert hashlib.md5(image[:MD5]).digest() == image[MD5 : MD5 + 16]
    allowed = {i for start, length in WINDOWS for i in range(start, start + length)}
    diff = {i for i, (a, b) in enumerate(zip(before, data)) if a != b}
    assert diff <= allowed and len(diff) == 96
    assert before[0x9EABA:0x9EB00] == b"\xff" * 70
    assert before[MD5 + 16 :] == data[MD5 + 16 :]
    prior = json.loads(manifest.read_text())
    if "edits" not in prior:
        prior = prior[f"iT32R/{NAME}"]
    assert prior["after"] == PARENT and len(prior["edits"]) == 138
    for left, right, label in prior["edits"]:
        a, b = int(left, 16) - BASE, int(right, 16) - BASE
        assert 0 <= a < b <= MD5 and not allowed.intersection(range(a, b)), label
        assert before[a:b] == data[a:b], label
    assert before[0xA0000:MD5] == data[0xA0000:MD5]
    slots = {k: sha(data[a:b]) for k, a, b in zip(("N", "F", "O", "C", "S", "L", "C6"), SLOTS, SLOTS[1:])}
    assert slots["S"] == SONY
    # The second Canon image has no captured frames in this set. Compare
    # the machine code that assembles the B0 status, up to the power field.
    c3, c6 = SLOTS[3] + 0x9B98 - 0x2000, SLOTS[6] + 0xA070 - 0x2000
    assert data[c3:c3+0x184] == data[c6:c6+0x184]
    return dict(check="static", parent=PARENT, output=OUTPUT, size=len(data),
                changed_bytes=len(diff), prior_ranges_unchanged=len(prior["edits"]),
                md5=data[MD5:MD5+16].hex(), footer_unchanged=True, x5_unchanged=True,
                x5_sha256=sha(data[0xA0000:MD5]), slots=slots, canon_common_bytes=0x184,
                historical_frames=check_frames(slots), disassembly=check_code(data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("parent", "candidate", "manifest"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.parent, args.candidate, args.manifest), indent=2))
