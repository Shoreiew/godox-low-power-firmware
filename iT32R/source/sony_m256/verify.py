"""Check the candidate as data. No CPU, device, or new scenario runs."""

from argparse import ArgumentParser
from hashlib import md5
import json
from pathlib import Path
from struct import pack, unpack_from

import capstone as cs

from build import (
    BASE,
    END,
    GUARD,
    PARENT,
    SEAL,
    SITE,
    SONY,
    START,
    check,
    digest,
    validated,
)

DIS = cs.Cs(cs.CS_ARCH_ARM, cs.CS_MODE_THUMB | cs.CS_MODE_MCLASS)
CANDIDATE = "7a9680d971b93fbbbd726d487231667593e387b9cf028950a913819cfb1b1f10"
REF_FRAME = "8f5ca2e1b767d5cb318cf6ca70df9e08fb4700dc9d625fa1843dbabb232eb89c"


def check_refs(s):
    # Inspect every possible Thumb halfword, independently of gaps or literal pools.
    for i in range(0, len(s) - 1, 2):
        hw = unpack_from("<H", s, i)[0]
        addr = BASE + i
        if hw & 0xF800 in (0x4800, 0xA000):
            target = ((addr + 4) & ~3) + 4 * (hw & 255)
            check(not GUARD <= target < GUARD + 12, f"Literal/ADR at {addr:#x}")
        if hw & 0xF000 == 0xD000 or hw & 0xF800 in (0xE000, 0xF000):
            for _, _, op, arg in DIS.disasm_lite(s[i : i + 4], addr, count=1):
                if op.startswith("b") and arg.startswith("#0x"):
                    target = int(arg[1:], 16)
                    check(
                        not (
                            GUARD <= target < GUARD + 12 or SITE <= target <= SITE + 4
                        ),
                        f"Original branch at {addr:#x}",
                    )
    for addr in (*range(SITE, SITE + 4), *range(GUARD, GUARD + 12)):
        check(pack("<I", addr) not in s, f"Pointer to {addr:#x}")


def inspect_image(src, dst):
    old = validated(src)
    new = dst.read_bytes()
    check(digest(new) == CANDIDATE and len(old) == len(new), "Candidate mismatch")
    check(md5(new[:SEAL]).digest() == new[SEAL : SEAL + 16], "Bad MD5")
    allowed = (
        set(range(0xC92A6, 0xC92AA))
        | set(range(0xCAE40, 0xCAE4C))
        | set(range(SEAL, SEAL + 16))
    )
    changed = {i for i, (a, b) in enumerate(zip(old, new)) if a != b}
    check(changed == allowed, "Unexpected binary diff")
    before, s = old[START:END], new[START:END]
    check_refs(before)
    print("Input SHA-256", PARENT)
    print(
        "Output SHA-256",
        digest(new),
        "size",
        len(new),
        "MD5",
        new[SEAL : SEAL + 16].hex(),
    )
    print("Sony SHA-256", digest(s))
    print(
        "Diff only at file offsets 0xC92A6 +4, 0xCAE40 +12, 0xE1000 +16. Original tail padding and hook reference checks passed."
    )
    # Brand 3 uses 0x080CD000 on the lamp and 40 blocks of 1024 bytes.
    for pc, raw in [
        (0x3E71A, "032909d0"),
        (0x3E732, "f5494ff02808caf80c100ae0"),
        (0x3E75C, "4fea8827"),
        (0x3EB08, "00d00c08"),
    ]:
        check(new[pc - 0xC000 :].startswith(bytes.fromhex(raw)), "R loader mismatch")
    check(
        START + 0x0800C000 == 0x080CD000
        and BASE + 40 * 1024 == BASE + len(s) >= GUARD + 12,
        "Transfer range",
    )
    check(sum(before) != sum(s), "Update sum collision")
    print(f"Sony 40 KiB slot byte sum {sum(before):#010x} -> {sum(s):#010x}")

    def read(pc, size):
        return s[pc - BASE : pc - BASE + size]

    def expect(pc, size, expected):
        lines = list(DIS.disasm_lite(read(pc, size), pc))
        check(
            [f"{op} {arg}" for _, _, op, arg in lines] == expected,
            f"Unexpected instructions at {pc:#x}",
        )
        for addr, n, op, arg in lines:
            print(f"{addr:#010x}  {read(addr, n).hex():8s}  {op:5s} {arg}")

    expect(0x08009FA8, 2, ["push {r3, r4, r5, r6, r7, lr}"])
    expect(
        0x0800A1A4,
        10,
        [
            "cmp r0, #2",
            "beq #0x800a210",
            "cmp r0, #1",
            "beq #0x800a2a2",
            "b #0x800a288",
        ],
    )
    expect(
        0x0800A2A2,
        10,
        [
            "ldr r1, [pc, #0x140]",
            "ldr r0, [pc, #0x138]",
            "bl #0x800be40",
            "b #0x800a262",
        ],
    )
    expect(
        GUARD,
        12,
        [
            "ldrb r1, [r1]",
            "ldrb r0, [r0, r1]",
            "cmp r0, #0x50",
            "bls #0x800be4a",
            "movs r0, #0x50",
            "bx lr",
        ],
    )
    expect(
        0x0800A25E,
        10,
        ["ldr r0, [pc, #0x174]", "ldrb r0, [r0]", "movs r1, #0xa", "bl #0x80022d8"],
    )
    for pc, value in [
        (0x0800A2A2, 0x20000112),
        (0x0800A2A4, 0x20000135),
        (0x0800A25E, 0x2000013B),
        (0x0800A05C, 0x20000400),
    ]:
        literal = ((pc + 4) & ~3) + 4 * read(pc, 1)[0]
        check(read(literal, 4) == pack("<I", value), "Wrong literal target")
    print(
        "Unsigned LDRB, CMP 80, BLS skips MOVS when v <= 80. Otherwise r0 = 80. No stores. Multi joins after the guard."
    )
    check_templates(s)


def checksum(frame):
    return (4 * sum(frame[:80]) + 2) & 255


def check_templates(sony):
    # Decode the ROM's initialized data format (0x08002626). No Thumb execution.
    src = iter(sony[0x9C4C:0x9D64])
    ram = bytearray()
    while len(ram) < 0x268:
        tag = next(src)
        literals = (tag & 7) or next(src)
        run = (tag >> 4) or next(src)
        ram.extend(next(src) for _ in range(literals - 1))
        if tag & 8:
            distance = next(src)
            for _ in range(run + 2):
                ram.append(ram[-distance])
        else:
            ram.extend(bytes(run))
    check(len(ram) == 0x268 and bytes(src) == bytes(3), "Bad initialized data extent")
    for pos in (0xA2, 0xF3):
        frame = ram[pos : pos + 81]
        check(
            frame[:2] == b"\x4f\x90"
            and frame[65:67] == bytes.fromhex("3820")
            and checksum(frame) == frame[80],
            "Initial frame",
        )
        print(
            f"ROM template at RAM {0x20000100 + pos:#010x}, field 38 20, checksum {frame[80]:02X}"
        )


def check_history(folder):
    print(
        "Saved baseline DMA only. Prediction holds other fields fixed. No new firmware execution."
    )
    for key in ("S-100", "S-97", "S-90", "S-87", "S-97-early", "S-97-late"):
        row = json.loads((folder / (key + ".json")).read_text())
        check(
            row["sha"] == PARENT
            and row["slot_sha"] == SONY
            and row["edge"]["mode"] == 1,
            "Wrong historical record",
        )
        old = bytes.fromhex(row["dma"])
        check(len(old) == 81 and checksum(old) == old[80], "Historical frame checksum")
        value = (
            row["stimulus"]["encoder_input"]
            if "stimulus" in row
            else row["edge"]["adapter_group"]
        )
        check(value == (97 if key == "S-97-late" else 80), "Unexpected saved input")
        check(
            old[65:67] == bytes.fromhex("c82c" if value == 97 else "4020"),
            "Historical field",
        )
        # Every saved sample reaches the threshold after applying the bound.
        q, r = divmod(min(value, 80), 10)
        check((q, r) == (8, 0), "Expected integer 1/256")
        projected = bytearray(old)
        projected[65:67] = bytes([q << 3, 0x20])
        projected[80] = checksum(projected)
        check(digest(projected) == REF_FRAME, "Disagrees with saved integer control")
        print(
            f"{key:11s} lamp={row['edge']['local']:3d}  original={old[65:67].hex(' ')} / {old[80]:02x}  projected={projected[65:67].hex(' ')} / {projected[80]:02x}"
        )
    print("Projected frame SHA-256", REF_FRAME)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--records", type=Path)
    args = parser.parse_args()
    inspect_image(args.input, args.candidate)
    if args.records:
        check_history(args.records)
