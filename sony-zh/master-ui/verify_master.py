"""Check the seven distribution images and preserved ranges without simulation."""

from pathlib import Path
import hashlib
import json
import sys

H = Path(__file__).resolve().parent
BASE = H.parent / "build"
OUTPUT = H / "output"
sys.path.insert(0, str(H.parent / "diagnostics"))
from it32r_standby_check import check_code, WINDOWS


def digest(b):
    return hashlib.sha256(b).hexdigest()


def verify(name, expected):
    data = (OUTPUT / name).read_bytes()
    parent = (BASE / name).read_bytes()
    meta = json.loads((OUTPUT / name).with_suffix(".json").read_text())
    assert digest(data) == expected == meta["output"], name
    assert (
        len(data) == len(parent)
        and digest(parent)
        == meta["parent"]
        == json.loads((H / "parents.json").read_text())[name]
    )
    it = name.startswith("it/")
    limit = 0xA0000 if it else 0xB8000
    pos = 0
    for i, j, reason in sorted(meta["edits"]):
        assert pos <= i < j <= limit and data[pos:i] == parent[pos:i], (
            name,
            reason,
            i,
            j,
        )
        pos = j
    assert data[pos:limit] == parent[pos:limit]
    report = dict(
        size=len(data),
        sha256=expected,
        changed=sum(a != b for a, b in zip(data, parent)),
        protected=[],
    )

    def intact(i, j, tag):
        assert 0 <= i < j <= len(data) and parent[i:j] == data[i:j], (name, tag, i, j)
        report["protected"].append([tag, hex(i), hex(j)])

    if it:
        assert hashlib.md5(data[:0xE1000]).digest() == data[0xE1000:0xE1010]
        intact(limit, 0xE1000, "X5")
        intact(0xE1010, len(data), "container footer")
        report["x5_sha256"] = digest(data[limit:0xE1000])
        report["md5"] = data[0xE1000:0xE1010].hex()
        baseline = json.loads((BASE / "it/manifest.json").read_text())[name[3:]]
        for i, j, tag in baseline["edits"]:
            if tag in {
                "guard",
                "Sony auxiliary zero guard",
                "sony",
                "standby",
                "standby_led",
            }:
                intact(int(i, 16) - 0x800C000, int(j, 16) - 0x800C000, tag)
        if name.startswith("it/iT32R/"):
            for offset, size in WINDOWS[:-1]:
                intact(offset, offset + size, "standby code")
            assert check_code(data)
        assert "zoom_list" in meta["symbols"]
        assert b"mm\x00" in data and b"AUTO\x00" in data
    else:
        mount = Path(name).name[4]
        base = json.loads((BASE / f"v100/{mount}.json").read_text())
        intact(limit, len(data), "container tail")
        for i, j, tag in base["edits"]:
            if tag in {
                "V100 request guard",
                "input_gate",
                "end_contact",
                "defer_panel",
                "swipe",
                "sender_load",
                "request",
            }:
                intact(i, j, tag)
        assert ("body_multi" in meta["symbols"]) == (mount in "CF")
        assert sum(
            tag.startswith("Separate M index") for _, _, tag in meta["edits"]
        ) == (0 if mount == "C" else 11)
        assert (
            sum(tag.startswith("Multi slider writeback") for _, _, tag in meta["edits"])
            == 2
        )
        assert (
            sum(tag.startswith("Multi bar complement") for _, _, tag in meta["edits"])
            == 2
        )
    return report


if __name__ == "__main__":
    assert __debug__
    expected = json.loads((H / "expected.json").read_text())
    assert len(expected) == 7 and not any("stock" in name for name in expected)
    result = {name: verify(name, v) for name, v in expected.items()}
    (OUTPUT / "checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print("PASS seven master images, digests, X5, Sony/standby and V100 guard ranges")
