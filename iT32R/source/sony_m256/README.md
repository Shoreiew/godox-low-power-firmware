# iT32R V1.02 联动版 · X5 S 手动功率回报保护

2026 年 12 月 15 日 · 待机 Test2 之前的历史基线 · 仅适用于含联动 X5 的 iT32R

索尼机顶 M 档向机身报告的功率最低为 **1/256**。保护始终开启，无需设置。灯上的功率选择和出光控制代码保持原样。普通 iT32、保留原厂 X5 的 iT32R 和 V100 均不适用。

| 灯上选择 | X5 S 向机身回报 |
| --- | --- |
| 1/1024、1/1024 +0.3 | 1/256 |
| 1/512、1/512 +0.3 | 1/256 |
| 1/256 | 1/256 |
| 1/256 +0.3、1/128 等更高功率 | 仍按原值编码 |

**生效条件**　更改位于内嵌的索尼附件镜像。实体 X5 S 需要实际加载这份镜像。包名和版本号沿用原版，单看灯体显示的 V1.02 无法确认附件已更新。尚未刷机、实测出光或在 M5 上验证半按快门，黑屏能否消除仍待确认。

## 如何核对固件

解压包中只有一份固件 `iT32R_V1.02.bin`，长度为 921641 字节。请用 SHA-256 区分同名版本。发布基线保留在原仓库中。

| 文件 | SHA-256 |
| --- | --- |
| 本次预发布版 | `7a9680d971b93fbbbd726d487231667593e387b9cf028950a913819cfb1b1f10` |
| 12 月 14 日联动版基线 | `e9aa771149437a9d5389c34fcad4a6cf0f0ce693a48c277b2f87d8f5685703ad` |
| 本次发布的 X5 S 镜像 | `4943f308173f7063c03ef217859589dc222f7504fc2e87fa0171964afb814049` |

## 保护位置

灯体给 X5 S 的 D0 回复已有功率限制。附件也能从机身指令 `0x1F` 更新功率表，因此在 M 档构造机身状态帧时再限制一次。功率码越大，输出越弱。新代码对当前选中项执行 `min(功率码, 80)`。无符号字节在 0 至 80 时直接返回，81 至 255 时只把寄存器 `r0` 改为 80。此操作不向共享功率表写入数据。

| 文件偏移 | 更改 |
| --- | --- |
| `0xC92A6` | 4 字节。X5 S 的 `0x0800A2A6` 调用保护函数。 |
| `0xCAE40` | 12 字节。`0x0800BE40` 保留原来的两次读操作，比较后返回 `0x0800A2AA`。 |
| `0xE1000` | 16 字节。重算容器 MD5。 |

原函数已保存返回地址。M 档完成保护后跳到 `0x0800A262` 编码。频闪从 `0x0800A25E` 读取独立功率，直接进入公共编码。TTL 不进入保护函数。灯体、其他卡口、无线控制和尾部元数据均未改动。灯体更新逻辑为索尼选择 40 KiB 镜像，两个更改都在这个范围内。传输校验由原代码按镜像内容计算。

## 验证范围

静态检查涵盖成品反汇编、跳转和返回、镜像边界、两份初始帧模板、完整二进制差异和校验。两份初始模板的功率字段均为 `38 20`，对应 1/128。详见[静态核验记录](verification.txt)。

[六份索尼记录](records/)来自旧版模拟。四份常规记录和一份人工早写记录原本就回报 `40 20`。另一份人工晚写记录中，灯体仍设为 1/1024 +0.3，附件编码输入变为 97。按新规则离线计算，偏移 65、66 从 `C8 2C` 变为 `40 20`。假定其他字段不变，偏移 80 的校验从 `FE` 变为 `AE`，完整 81 字节与历史整 1/1024 对照相同。校验随整帧内容计算，未固定为 `AE`。

旧版诊断共启动 20 次。本次仅作静态检查和旧记录核算，未运行新固件仿真。人工输入未在真实热靴上采集，无法据此判断 M5 是否会发送同样的指令或是否因该字段卡死。

## 独立重建

使用 Python 3.11 和 Zig 0.16.0，将 `zig` 放入 PATH 或通过 `IT32_ZIG` 指定可执行文件。静态检查需要 Capstone 5.0.7。基线取自提交 `ee205f1ba8a6ecb30e2ae9ce5ab4076816774902` 的 `iT32R/iT32R_V1.02.bin`。构建器检查完整输入摘要，只接受指定联动版。

从[12 月 14 日联动版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32R_V1.02.bin)取得基线。新旧文件同名，请分目录保存。仓库用户可在根目录运行 `python -B sony-zh/rebuild.py` 从固定输入构建全部镜像，也可用下列命令单独重建本次更新。

```sh
mkdir -p build/m256
git show multi-sony-zh-20261214:iT32R/iT32R_V1.02.bin > build/m256/base.bin
python3 -B iT32R/source/sony_m256/build.py build/m256/base.bin build/m256/out
python3 -B iT32R/source/sony_m256/verify.py build/m256/base.bin build/m256/out/iT32R_V1.02.bin --records iT32R/source/sony_m256/records
git show it32r-v1.02-x5s-m256-20261215:iT32R/iT32R_V1.02.bin | cmp - build/m256/out/iT32R_V1.02.bin
```

使用[固件与源码 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-v1.02-x5s-m256-20261215/iT32R-V1.02-X5S-M256-20261215.zip)时，在解压目录下将 `BASE` 设为 12 月 14 日联动版文件的路径。

```sh
BASE=/path/to/original/iT32R_V1.02.bin
python3 -B source/build.py "$BASE" rebuilt
python3 -B source/verify.py "$BASE" rebuilt/iT32R_V1.02.bin --records records
cmp iT32R_V1.02.bin rebuilt/iT32R_V1.02.bin
shasum -a 256 -c SHA256SUMS.txt
```
