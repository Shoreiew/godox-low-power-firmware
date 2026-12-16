"""Local Multi on V100, including the receiver's native power editor."""

import re, struct
from elf import branch


def fix_local(img, cfg, syms):
    data = img.data

    def sites(pattern, count):
        anchors = [
            m.start() for m in re.finditer(re.escape(bytes.fromhex(pattern)), data)
        ]
        assert len(anchors) == count, (img.name, pattern, anchors)
        return anchors

    def edit(i, old, new, reason):
        assert len(old) == len(new)
        img.write(img.base + i, bytes.fromhex(new), reason, bytes.fromhex(old))

    # The original Multi sliders convert arm position to/from whole EV using
    # raw 20..80 and a 13-unit pitch. Earlier code widened only the subtract.
    # There are two native handlers, body and RX. Leave the sender's hidden
    # slider and the adjacent M/TTL paths intact.
    for a in sites("c1f1640111fb02f1ca12a2ebe171", 2):
        img.write(
            img.base + a + 18,
            branch(img.base + a + 18, syms["slide_native"], True)
            + bytes.fromhex("09e0"),
            "Local Multi accelerated travel",
            bytes.fromhex("50ea020424d0"),
        )
        for off, reg in [(46, "29"), (50, "21")]:
            edit(a + off, "06" + reg, "50" + reg, "Multi slider 80 tenths")
        edit(
            a + 4,
            "11fb02f1ca12a2ebe171",
            "00bf00bf00bf00bf00bf",
            "Keep tenths during drag",
        )
        edit(
            a + 52,
            "484200eb800006eb4000",
            "c1f1640000bf00bf00bf",
            "Multi slider writeback 100 - position",
        )
        edit(
            a + 66,
            "01eb810000ebc100401c",
            "4800401c" + "00bf" * 3,
            "Local Multi slider feedback",
        )
    for a in sites("c0f1500010fb01f0c112", 3)[:2]:
        edit(a - 14, "4f22", "a122", "Multi bar range 1..161")
        edit(a, "c0f15000", "c0f16400", "Multi bar complement")
        edit(
            a + 4,
            "10fb01f0c112a1ebe070c1b201eb810202ebc101",
            "4100" + "00bf" * 9,
            "Two bar units per tenth",
        )
        edit(a + 36, "0622", "5022", "Multi drag range")
        edit(a + 46, "0628", "5028", "Multi position limit")
    (a,) = sites("58b1ff2923d03229", 1)
    img.write(
        img.base + a,
        branch(img.base + a, syms["local_step"]),
        "Multi +/- step",
        data[a : a + 4],
    )
    # On non-Canon boards F and 0..9 share Multi slot 6. Native index
    # scratch for M also resides at power[6]. Keep all instructions in the
    # radio extension using the actual extended power cell. Relocate only
    # the eleven OEM pointers to index scratch in the verified code area.
    if cfg["shift"]:
        ptr = struct.pack("<I", cfg["power"] + 6)
        index_sites = [m.start() for m in re.finditer(re.escape(ptr), data[:0x42000])]
        assert len(index_sites) == 11 and all(i % 4 == 0 for i in index_sites)
        assert data[0x90000:].count(ptr) == 1
        for i in index_sites:
            img.write(
                img.base + i,
                struct.pack("<I", 0x1000FE14),
                "Separate M index from F/0..9 Multi power",
                ptr,
            )
