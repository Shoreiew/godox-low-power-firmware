"""Restore standalone OFF after reproducing the pinned standby and swipe builds."""

import json
from hashlib import md5, sha256
from pathlib import Path
from struct import unpack_from

from elf import branch, short_branch
from words import baseline_labels, encoded_entries, labels

HERE = Path(__file__).resolve().parent
BASE = 0x08008000
CHECKSUM = 0xE1000
STOCK = "it/iT32R-stock/iT32R_V1.02.bin"


def it_off(data):
    chars = "".join(
        chr(int(line.split(":")[0], 16))
        for line in (HERE / "subset.hex").read_text().splitlines()
    )
    before = b"".join(encoded_entries(baseline_labels, chars)) + b"\0"
    after = b"".join(encoded_entries(labels, chars)) + b"\0"
    # The first two entries control group-shooting highlighting in ui.c.
    assert list(labels.items())[:2] == [
        ("All-Shoot OFF", "群拍"),
        ("All-Shoot ON", "群拍"),
    ]
    off = encoded_entries({"OFF": "关"}, chars)[0]
    assert after == before.replace(b"\0" + off, b"\0", 1) and len(after) == len(
        before
    ) - len(off)
    assert (
        data.count(before) == 1
        and data[CHECKSUM : CHECKSUM + 16] == md5(data[:CHECKSUM]).digest()
    )
    start = data.index(before)
    end = start + len(before)
    assert end <= 0xA0000
    result = bytearray(data)
    result[start:end] = after.ljust(len(before), b"\0")
    result[CHECKSUM : CHECKSUM + 16] = md5(result[:CHECKSUM]).digest()
    assert (
        result[end:CHECKSUM] == data[end:CHECKSUM]
        and result[CHECKSUM + 16 :] == data[CHECKSUM + 16 :]
    )
    return result, [start, end]


def v100_off(data, symbols, cfg):
    # Same centering as panel.c: center(157, y+41, "OFF", 1, DIM).
    metrics = cfg["fonts"][2][1]
    advances = []
    for char in "OFF":
        glyph = metrics + (ord(char) - ord("A") + 18) * 8
        value, width, height = unpack_from("<IBB", data, glyph)
        assert width and height == 20
        advances.append(((value >> 20) + 8) >> 4)
    assert advances == [19, 16, 16]
    x = 157 - sum(advances) // 2
    site = symbols["list"] - BASE + 0x102
    resume = site + 516
    assert site % 4 == 0 and site < resume < symbols["detail"] - BASE < 0xB8000
    # r5 = DIM, r1 = y + 41. Verify the old cn call and the continuation.
    assert (
        data[site - 14 : site + 12].hex()
        == "47f6ef350095fff771faa4f11f019d200e2201230227cde90075"
    )
    assert data[site + 12 : site + 16] == branch(site + 12, symbols["cn"] - BASE, True)
    assert data[site + 16 : site + 20] == short_branch(site + 16, resume) + b"\x00\xbf"
    assert data[resume : resume + 8].hex() == "d9450ad1a4f14801"
    # Keep the existing 20-byte slot. ADR uses aligned PC = site+4.
    code = (
        bytes([x, 0x20])  # movs r0, #x
        + bytes.fromhex("03a2 0123 0095")  # adr r2, label; movs r3, #1; str r5, [sp]
        + branch(site + 8, symbols["text"] - BASE, True)
        + bytes.fromhex("0227")  # preserve the old r7 value at resume
        + short_branch(site + 14, resume)
        + b"OFF\0"
    )
    assert len(code) == 20
    result = data[:site] + code + data[site + 20 :]
    return result, [site, site + 20]


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def restore(previous, work, pins):
    mounts = json.loads(
        (HERE.parent / "V100/source/multi-layout02/mounts.json").read_text()
    )
    manifest = json.loads((previous / "it/manifest.json").read_text())
    for key, digest in pins.items():
        data = (previous / key).read_bytes()
        assert sha256(data).hexdigest() == digest
        family, name = key.split("/", 1)
        dest = work / key
        dest.parent.mkdir(parents=True, exist_ok=True)
        if key == STOCK:
            dest.write_bytes(data)
            continue
        if family == "it":
            info = manifest[name]
            assert info["after"] == digest
            result, span = it_off(data)
            assert sha256(result[0xA0000:CHECKSUM]).hexdigest() == info["x5"]
            info["after"] = sha256(result).hexdigest()
        else:
            mount = name[4]
            assert family == "v100" and mounts[mount]["name"] == name
            meta = Path("v100", mount + ".json")
            info = json.loads((previous / meta).read_text())
            assert info["output"] == digest
            result, span = v100_off(data, info["symbols"], mounts[mount])
            info.update(parent=digest, output=sha256(result).hexdigest())
        assert len(result) == len(data) and result != data
        info["native_off"] = {"parent": digest, "file_range": span}
        if family == "v100":
            save_json(work / meta, info)
        dest.write_bytes(result)
    save_json(work / "it/manifest.json", manifest)
