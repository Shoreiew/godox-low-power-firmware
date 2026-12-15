"""Build the iT32R V1.02 linked-X5 Sony M firmware from the pinned release."""

import argparse
from hashlib import md5, sha256
import os
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
NAME = "iT32R_V1.02.bin"
PARENT = "e9aa771149437a9d5389c34fcad4a6cf0f0ce693a48c277b2f87d8f5685703ad"
SONY = "4fc876dee9ddaf55a8c24b14f2aba348ffc0c908303298682f355586ad9a159f"
START, END, BASE = 0xC1000, 0xCB000, 0x08002000
SITE, GUARD = 0x0800A2A6, 0x0800BE40
SEAL = 0xE1000


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def validated(src):
    return validate_bytes(src.read_bytes())


def validate_bytes(data):
    check(
        len(data) == 0xE1029 and digest(data) == PARENT,
        "Expected 20261214 linked iT32R only",
    )
    check(data[SEAL : SEAL + 16] == md5(data[:SEAL]).digest(), "Invalid container MD5")
    s = data[START:END]
    check(digest(s) == SONY, "Incorrect X5 S slot")
    check(
        s[SITE - BASE - 4 : SITE - BASE + 6] == bytes.fromhex("50494e480978405cdae7"),
        "Unexpected M load",
    )
    check(
        s[GUARD - BASE :] == b"\xff" * (END - START - (GUARD - BASE)),
        "X5 S padding occupied",
    )
    return data


def assemble():
    zig = os.environ.get("IT32_ZIG", "zig")
    with TemporaryDirectory(prefix="it32r-m256-") as tmp:
        run(
            [
                zig,
                "cc",
                "-target",
                "thumb-freestanding-eabi",
                "-mcpu=cortex_m0",
                "-nostdlib",
                "-Wl,-e,manual_read",
                f"-Wl,-T,{HERE / 'm256.ld'}",
                HERE / "m256.S",
                "-o",
                "patch.elf",
            ],
            cwd=tmp,
            check=True,
        )
        run(
            [zig, "objcopy", "-O", "binary", "patch.elf", "patch.bin"],
            cwd=tmp,
            check=True,
        )
        patch = (Path(tmp) / "patch.bin").read_bytes()
    # The interval between linker sections contains LIVE firmware. Never copy it.
    check(
        len(patch) == GUARD - SITE + 12 and not any(patch[4:-12]),
        "Unexpected overlay layout",
    )
    check(
        patch[:4] == bytes.fromhex("01f0cbfd")
        and patch[-12:] == bytes.fromhex("0978405c502800d950207047"),
        "Review changed machine code",
    )
    return patch[:4], patch[-12:]


def apply_guard(data):
    validate_bytes(data)
    result = bytearray(data)
    for addr, payload in zip((SITE, GUARD), assemble()):
        offset = START + addr - BASE
        check(START <= offset < offset + len(payload) <= END, "Outside X5 S")
        result[offset : offset + len(payload)] = payload
    result[SEAL : SEAL + 16] = md5(result[:SEAL]).digest()
    check(
        len(result) == len(data)
        and data[:START] == result[:START]
        and data[END:SEAL] == result[END:SEAL]
        and data[SEAL + 16 :] == result[SEAL + 16 :],
        "Unexpected change outside X5 S",
    )
    return bytes(result)


def build(src, folder):
    dst = folder / NAME
    check(dst.resolve() != src.resolve(), "Refusing to overwrite the input")
    result = apply_guard(src.read_bytes())
    folder.mkdir(exist_ok=True, parents=True)
    if dst.exists():
        check(dst.read_bytes() == result, "Use a fresh output directory")
    else:
        with dst.open("xb") as f:
            f.write(result)
    check(dst.read_bytes() == result, "Output readback failed")
    print(digest(result), NAME)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output_dir", type=Path)
    args = cli.parse_args()
    build(args.input, args.output_dir)
