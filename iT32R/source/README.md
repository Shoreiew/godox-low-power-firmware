# iT32R 固件源码

[返回 iT32R 下载页](../) · [Multi 顶栏 Step 字体处理](../../sony-zh/master-ui/ui.c) · [构建脚本](../../sony-zh/master-ui/build_master.py)

**iT32、iT32R X5 联动版 · Multi 顶栏 Step 与菜单焦点**　[预发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-multi-step-20261216) · [菜单截图](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Preview.html) · [可重建源码](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/SHA256SUMS.txt)

[下拉菜单绘制与输入](../../sony-zh/master-ui/live.c) · [专项回放](../../sony-zh/master-ui/test_drawer.py) · [重建方法](../../sony-zh/master-ui/)

## 早期版本

[英文 OFF 恢复版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215) · [恢复脚本](../../sony-zh/native_off.py) · [静态核验](../../sony-zh/diagnostics/native_off_check.py) · [本版源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip)

**R 版 V1.02 · X5 联动版 · 六卡口待机 Test2**

[待机修复与验证范围](../../sony-zh/diagnostics/IT32R-X5-STANDBY.md) · [汇编](../../sony-zh/diagnostics/it32r_standby.S) · [构建](../../sony-zh/diagnostics/it32r_standby.py) · [静态核验](../../sony-zh/diagnostics/it32r_standby_check.py) · [回放入口](../../sony-zh/diagnostics/it32r_standby_replay.py)

[当前固件与操作说明](../) · [整仓重建](../../sony-zh/) · [待机 Test2 历史包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/iT32R-X5-Standby-20261215-Test2.zip) · [索尼回报保护记录](sony_m256/verification.txt) · [当前校验值](../SHA256SUMS.txt)

[R 版地址映射](../../sony-zh/linkbuild.py) · [R 预设](../../sony-zh/rslots.h) · [单组调节](../../sony-zh/wheel.h) · [联调](../../sony-zh/live.c)

[全部和选组的应用与复位](../../sony-zh/edit.h) · [各机型界面](../../screens/)

从仓库根目录安装 `sony-zh/requirements.txt`，运行 `python -B sony-zh/rebuild.py`。本次使用固定输入重建，未进行实体灯刷写。

## 索尼 X5 S 机身回报保护 · 2026 年 12 月 15 日预发布

[增量构建器](sony_m256/)以 12 月 14 日联动版为输入。整仓构建在 `sony-zh/build/baseline/it/iT32R/` 生成该阶段文件，随后应用灯体待机修复，最终输出为 `sony-zh/build/it/iT32R/iT32R_V1.02.bin`。仅联动版含本次改动。

## 历史源码

### Test8 构建
使用下文固定的原厂输入、普通版参考提交和工具，依次运行 `python -B -m v8.build` 和 `python -B -m v8.x5`。输出在 engineering/v8 和 engineering/v8/X5。v8/local.S 控制从灯本地补偿，v8/rx7.c 处理同组能量。

对照回放先运行 v7.build、v7.x5，再执行 `python -B -m v8.burst`。每对数值为能量码和计时值。索尼前三张切换补偿标志，第五张只有 E5，第六张只有 B9，第八张两包均缺失。尼康包含预闪。模拟回电就绪，未测实际光量。

### Test6 构建

使用下方相同的固定输入和工具。依次运行 `python -B -m v6.build`、`python -B -m v6.x5`。输出位于 engineering/v6 和 engineering/v6/X5。v6/overlay.py 移植普通版双击手势，v6/sony.S 处理索尼机顶模式回写。使用 v5.build 生成对照后运行 `python -B -m v6.check`。

### iT32R V1.02 Test5 重建与回放

从仓库根目录进入 iT32R/source。使用 Python 3.12 和 Zig 0.16.0。把 IT32_ZIG 设为 zig.exe 的绝对路径。准备下列输入，保留文件名和目录结构。

| 位置 | SHA-256 或来源 |
|---|---|
| stock/iT32R_V1.02.bin | 原厂 R 版，`42292e1dc1b80e85564af0d586e7eab08a2c671a1c4a756e5d561f5b1a4ddb13` |
| stock/iT32_V1.18.bin | 普通版原厂，`34667d1b2b9dabad7b368cd8c711ad56520b327eddf34e76273cef9985705dc2` |
| upstream/iT32/ | 从[固定提交的 iT32 目录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/tree/496027f627c22e13e42b9792f7aac03e65c53023/iT32)复制 source 文件夹和 iT32_V1.18.bin。后者摘要为 `97927a1d7dcffc2397424aa8a5855473ff88023262bd9841a874459215e1d2bb` |

```powershell
python -m pip install -r requirements.txt
python -B -m v5.build
python -B -m v5.x5
```

输出为 engineering/v5/iT32R_V1.02.bin 和 engineering/v5/X5/iT32R_V1.02.bin。第二条构建只替换 X5 区并更新校验，主程序相同。请在干净目录中运行并对照 [Test5 校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/blob/it32r-v1.02-test5/iT32R/SHA256SUMS.txt)。

## 关键代码

- v5/overlay.py 在原有 Gr 手势中复用边缘识别，预置内层菜单的滚动位置，并按手指移动速度调整 Gr TTL 补偿。每秒约 500 像素以上时移动 8 像素一格，慢拖约 16 像素一格。进入拖动前仍会检查水平位移和轨道范围。M、变焦和预设滚轮各用原来的逻辑。
- v5/ttl_refresh.c 记录主控的 TTL 组值。变化后合并连续输入，待空闲发送 A9、组号、B1、00。精准线性发射随后发送 A9、组号、E6、0xA0 + 档位。档位 0 到 18，每档 1/3 EV，9 为零。首次提交后再补发一次。变更频道、ID、角色或布局时清除待发记录。
- v5/display.py 和 display.S 是针对普通版 iT32 V1.18 固定基线的配套显示验证程序。只读取自动跟随的同组 E6，在独立内存中保存显示值。切换频道、组、角色、接收设置或改变本地补偿时退出。没有改写本地曝光补偿、无线测光码或能量表。此配套程序只用于检查收发，普通版发布以仓库的 iT32 目录为准。
- v4/energy.c 和 wake.S 处理系统关机计时及唤醒。v4/select 与 qsui 处理快选，v3 提供双列预设、TTL 和造型灯界面，v2 提供原有 TTL 协议。旧版独立测试依赖相应历史构建，Test5 的回放入口如下。

```powershell
python -B -m v5.display
python -B -m v5.check ui
python -B -m v5.check
python -B -m v5.meter
```

回放使用模拟触控、存储和 SPI。下拉过程中两帧的差异在 Preset 卡片的颜色过渡区域，卡片位置与原版一致。松手后画面逐像素相同。计量对照为模拟尼康普通同步输入，不能外推至所有相机。
