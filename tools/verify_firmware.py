#!/usr/bin/env python3
"""Godox R11 固件防刷错与 SHA-256 核对工具（零依赖）"""
import hashlib, sys
from pathlib import Path

MODELS = {
    "iT32_V1.18.bin":  ("iT32 普通版（X5 联动）", "仅限普通 iT32！严禁刷入 iT32R"),
    "iT32R_V1.02.bin": ("iT32R X5 联动版（六卡口通用）", "仅限 iT32R！严禁刷入普通 iT32"),
    "V100S_V1.06.bin": ("V100S · 索尼口", "仅限索尼口 V100S，不可跨卡口混刷"),
    "V100C_V1.11.bin": ("V100C · 佳能口", "仅限佳能口 V100C，不可跨卡口混刷"),
    "V100F_V1.03.bin": ("V100F · 富士口", "仅限富士口 V100F，不可跨卡口混刷"),
    "V100N_V1.05.bin": ("V100N · 尼康口", "仅限尼康口 V100N，不可跨卡口混刷"),
    "V100O_V1.04.bin": ("V100O · OM SYSTEM / 松下口", "仅限 M43 口 V100O，不可跨卡口混刷"),
}

def load_sums(base: Path):
    sums = {}
    for cand in (base / "SHA256SUMS.txt", base.parent / "SHA256SUMS.txt"):
        if cand.exists():
            for line in cand.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.strip().split()
                if len(parts) >= 2 and len(parts[0]) == 64:
                    sums[Path(parts[1]).name] = parts[0].lower()
            break
    return sums

def main():
    here = Path(__file__).resolve().parent
    sums = load_sums(here)
    targets = [Path(a) for a in sys.argv[1:] if a.lower().endswith(".bin")]
    if not targets:
        targets = sorted(here.glob("*.bin"))
    if not targets:
        print("未找到 .bin 固件文件。请把 .bin 文件拖到本脚本上，或放在同一目录后运行。")
        return 1
    ok_all = True
    for p in targets:
        if not p.exists():
            print(f"[失败] 文件不存在: {p}")
            ok_all = False
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest().lower()
        matched = [name for name, expected in sums.items() if expected == h]
        print("=" * 60)
        print(f"文件: {p.name} ({p.stat().st_size:,} 字节)")
        print(f"SHA-256: {h}")
        if matched:
            name = matched[0]
            label, warn = MODELS.get(name, (name, "请核对机型"))
            print(f"[通过] 校验匹配: {label}")
            print(f"刷机提醒: {warn}")
            if name != p.name:
                print(f"注意: 文件被重命名，原始官方包内名称为 {name}")
        else:
            print("[警告] 未在当前 SHA256SUMS.txt 中找到匹配项！请勿盲目刷入，先确认文件完整或版本是否一致。")
            ok_all = False
    print("=" * 60)
    return 0 if ok_all else 1

if __name__ == "__main__":
    sys.exit(main())
