# 固件构建和回放

[全部固件下载](../README.md#最新固件下载) · [iT32 源码](../iT32/source/) · [iT32R 源码](../iT32R/source/) · [V100 源码](../V100/source/)

**iT32、iT32R X5 联动版 · Multi 顶栏 Step 与菜单焦点**　[预发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-multi-step-20261216) · [菜单截图](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Preview.html) · [可重建源码](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/SHA256SUMS.txt)

[当前源码和重建方法](master-ui/) · [菜单专项回放](master-ui/test_drawer.py)

## V100 与历史构建说明

**V100 Multi UI R5 预发布** · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [界面对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [源码与固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/SHA256SUMS.txt)

[当前界面源码与构建步骤](https://github.com/ggssghatsys-beep/godox-low-power-firmware/tree/v100-multi-ui-r5-20261215/sony-zh/master-ui)　本次仅发布 `sony-zh/master-ui/output/v100/` 下的五份固件。共用构建流程同时生成 iT32 和 iT32R 开发样本，这两个型号仍请使用仓库下载页原有版本。

## 早期版本与构建基线

## 恢复英文 OFF

[预发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215) · [本版源码和固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip) · [本版核验记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/native-off-static.json)

普通 iT32 和 iT32R X5 联动版直接用原厂字体和位置显示独立的 `OFF`。「群拍」仍按状态高亮，其余中文标签不变。V100 五个卡口的主控频闪列表用原厂中号字库居中显示灰色 `OFF`。原厂 X5 存档版保持原样。

[恢复脚本](native_off.py)只调整 iT32 系列的词表和容器校验，以及各 V100 的 20 字节绘制分支。[静态核验](diagnostics/native_off_check.py)读取成品，核对其余 54 项翻译、X5 镜像、字面量、绘制调用和返回地址，结果在 `build/native-off-static.json`。此改动未追加模拟或实机验证。下列验证记录与截图对应此前版本。

## 历史版本

**[iT32R X5 待机 Test2 与 V100 滑动 Test1](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-standby-v100-swipe-20261215)** · [该次发布源码和固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/Source-Rebuild.zip) · [待机核验](diagnostics/IT32R-X5-STANDBY.md) · [五卡口回放](diagnostics/V100-MOUNT-SWIPE.md)

本次构建默认执行 iT32R 静态检查，结果在 `build/it/checks/standby-static.json`。iT32R Test2 已完成重建和静态检查，尚未做新版模拟。V100 有分卡口模拟记录，间隔短至 15 毫秒时仍可能漏掉一次抬手。两款均待实机验证。

**2026 年 12 月 15 日**　[普通 iT32 从属组标修复](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-rx-badge-20261215) · [该次源码、固定输入与回放记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/Source-Rebuild.zip) · [16 个组标离线对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/Compare.html)

**2026 年 12 月 15 日**　[此前的 AuxGuard 与 V100 五卡口预发布](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v100-guards-20261215) · [该次发布源码](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v100-guards-20261215/Source-Rebuild.zip) · [iT32 计时保护](diagnostics/) · [V100 切页保护](diagnostics/MOUNTS.md) · [回放日志](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v100-guards-20261215/Replay-Logs.zip)

整仓构建保留 [iT32R 联动版的 X5 S 回报保护](../iT32R/source/sony_m256/)，待机 Test2 只修改联动版灯体。原厂 X5 版只用于历史对照。

[12 月 14 日验证报告](REPORT.md) · [12 月 14 日源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Source-Rebuild.zip) · [回放日志与截图](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Checks-LCD.zip) · [发布附件](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214)

这里包含 iT32、iT32R 与 V100 本次修改涉及的 ARM 增量源码、固定输入、地址映射及仿真脚本。原厂完整工程不在包内。`inputs` 和 `Test7/source` 内的 `.input` 是旧版构建输入，不能直接刷写。

## 从属组标

普通 iT32 的从属组标和原字库共享 A–F 字形。原字库压缩后，组标仍按原始位图读数据，导致这六个字母显示成噪点。[修复脚本](rx_badge.py)先验证 AuxGuard 镜像，再让组标复用原字库的解压函数。相对 AuxGuard，只改文件偏移 `0x92F1C` 的 4 字节回调字段和 `0xE1000` 的 16 字节校验。数字回退字体、七份 X5 镜像、辅助计时保护和无线代码保持不变。

[回放用例](rx_badge_test.py)对普通版和 iT32R X5 分别使用 Test5、联动版固定输入作参照。正常闪光的 TTL、M 各从 A 进入网格，依次选择 B–F、0–9，再回到 A。核对每组的地址、界面索引、彩色组标和首次打开的完整网格。两款均通过。iT32R X5 原有读取方式正确，组标修复时未改变 R 版固件。以上为离线 ARM 和 LCD 回放，未实机刷写。

按下节构建后，可在仓库根目录单独执行以下两条命令。截图保存在 `sony-zh/build/lab/rx-badge/` 下。

```sh
python3.11 -B sony-zh/rx_badge_test.py 0
python3.11 -B sony-zh/rx_badge_test.py 1
```

## 从仓库根目录或源码包根目录构建

使用 Python 3.11 和 Zig 0.16.0，保留 Python 断言。构建 OFF 恢复版请使用标签 `native-off-20261215` 或对应源码包。标签 `it32r-standby-v100-swipe-20261215` 对应恢复前的版本。仅需此前组标修复版可使用标签 `it32-v1.18-rx-badge-20261215` 或对应源码包。标签 `it32-v100-guards-20261215` 和该次发布的源码包可重建此前的 AuxGuard 版。macOS 和 Linux 可执行下列命令。

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r sony-zh/requirements.txt
python -B sony-zh/rebuild.py
```

Windows 可用 `py -3.11 -m venv .venv` 创建环境，用 `.venv\Scripts\python.exe` 代替后两行的 `python`。脚本先看 `IT32_ZIG` 指定的绝对路径，再看 PATH 和 Python 的 ziglang 包。若本机已安装其他版本，显式指定 0.16.0。不要启用 `-O` 或 `PYTHONOPTIMIZE`。

脚本从 Test5 重建普通版 Test7，检查输入后在 `build/baseline` 生成并核对 [8 份基线](diagnostics/parents.json)。普通 iT32 保留组标修复，iT32R 联动版在基线上应用待机修复，原厂 X5 版仅作存档。V100 五口先在 `build/role-guard/` 生成并核对 [RoleGuard 镜像](diagnostics/pre_swipe.json)，再应用滑动修复。在 `build/pre-off/` 核对[恢复前的八份固件](diagnostics/pre_off.json)，再恢复 `OFF` 并校验 [8 个最终 SHA-256](expected.json)。请使用下表中的最终文件。再次运行会覆盖同名构建结果。附加 `--test` 可执行通用回放，`--jobs 2` 可限制并发数。专项验证范围见 [诊断说明](diagnostics/)。

| 基线 | 输出目录，均在 `sony-zh/build/` 内 | 修改位置 |
| --- | --- | --- |
| 普通版 Test5 → [Test7](Test7/source/) | `it/iT32/` | [从属组标](rx_badge.py)、[中文菜单](ui.c)、[字表](words.py)、[索尼计时保护](hooks.S)、[辅助计时保护](diagnostics/it32.S)、[频闪联调与拨轮](live.c) |
| iT32R Test8 联动和原厂 X5 | `it/iT32R/`、`it/iT32R-stock/` | 复用上述公共代码，另含 [R 调节页](wheel.h)、[存档](rslots.h)、[发包与行管理](radioR.S)、[联动版待机](diagnostics/it32r_standby.S) |
| V100 RC9 RTC Standby Test1 | `v100/` | [五卡口 Layout02](../V100/source/multi-layout02/)、[切页保护](diagnostics/v100s.S)、[滑动与触点处理](diagnostics/v100s_swipe.S) |

[构建器](build.py)核对原指令、写入范围、重叠和 X5 数据，再更新灯体校验。[链接脚本生成器](linkbuild.py)处理普通版与 R 版的地址差异，逐字形校验压缩结果。Test7 构建脚本直接编码两条 Thumb 短跳转，省去对平台专用 Keystone 动态库的依赖，产物与输入哈希一致。iT32 系列的 [字形子集](subset.hex) 由 [subset.py](subset.py) 从 Noto Sans SC 可变字体以字重 680 生成。常用大字为 24 像素，其余按空间使用 20 或 18 像素。构建无需重新生成字体。许可见 [Noto Sans SC](Test7/source/OFL-Noto-Sans-SC.txt) 和 [思源黑体](Test7/source/OFL-Source-Han-Sans.txt)。

## 分页联调

三款共用 [edit.h](edit.h)，分别在 [live.c](live.c) 与 [V100 panel.c](../V100/source/multi-layout02/panel.c) 处理界面和收发。选组、调值、四项选择各用一页。「全部」与「选组」用两套偏移，共用打开时的参数快照。应用只确认当前范围，复位或退出撤销两套未应用改动。iT32 系列从 `0x1000f670` 留出 80 字节，快照及编辑状态占 79 字节。V100 在 `0x1000fc70` 前使用 75 字节，未扩大原有预留区。

## 复核测试

- [拨轮计时](dial_test.py)驱动真实编码器定时器。相同编辑项连续同向输入，最近两个间隔都在 1–70 ms 内为两步，都在 1–35 ms 内为三步。已经合并的多格采样沿用原上限，避免重复加速。`0x1000f710` 至 `0x1000f714` 使用预留区，后续无线状态从 `0x1000f715` 开始。
- [机顶与计时](sony_test.py)比较旧基线与新固件，包含零采样故障注入。[混合操作](stress.py)检查跨菜单、循环选组、相对联调与发包。[普通版存档](linked_preset.py)和 [R 存档](rslots_test.py)覆盖冷启动及恢复。[群拍](group.py)直接检查 LCD 颜色。
- [基线回归](suite.py)在临时副本中执行 Test7、TTL 和 R 的旧用例，替换原先禁止进入联调的断言。独立运行 Test7 下的历史脚本仅针对当时的功能。
- [跨机收发](../V100/source/multi-layout02/cross.py)把实际发送帧送入接收固件的 SPI 读取入口，另测 A、B 两组 200 mm。日志和截图在 `it/checks`、`it/lcd`、`v100/checks` 与 `v100/lcd`。`PASS all tasks` 表示当次全部回放通过。仿真不测实际射频、灯头动作和曝光。
