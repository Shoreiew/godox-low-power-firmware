# iT32R · R 版 · V1.02

**iT32R V1.02 · Multi Step**　[下载 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32R-V1.02-Multi-Step.zip) · [iT32R_V1.02.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32R_V1.02.bin) · [全部机型](../../README.md#最新固件下载)

**iT32、iT32R X5 联动版 · Multi 顶栏 Step 与菜单焦点**　[预发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-multi-step-20261216) · [菜单截图](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Preview.html) · [可重建源码](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/SHA256SUMS.txt)

保留原厂 Multi 标题，机顶和从属的 Multi 顶栏改用英文 Step，沿用 Multi 字体，缺少的 e、p 由原厂完整字库补齐。下拉菜单保留中文「步长」。主控布局和菜单字号不变。下拉后拨轮按屏幕顺序移动白框，首尾循环。Gr 主控可依次选群拍、步长。Multi 主控跳过不可用的群拍，联调、预设和步长均可用 SET 打开。机顶和从属会跳过禁用项，滚动到步长时自动把白框带进屏幕。

| Multi 机顶 | Multi 从属 |
| --- | --- |
| ![机顶](Multi-Top.png) | ![从属](Multi-RX.png) |

[主控画面](Multi-Master.png)

| Gr 群拍 | Gr 步长 |
| --- | --- |
| ![Gr 群拍](Drawer-Gr-Shoot.png) | ![Gr 步长](Drawer-Gr-Step.png) |

| Multi 联调 | Multi 预设 |
| --- | --- |
| ![Multi 联调](Drawer-Multi-Link.png) | ![Multi 预设](Drawer-Multi-Preset.png) |

| Multi 步长 | 从属步长 |
| --- | --- |
| ![Multi 步长](Drawer-Multi-Step.png) | ![从属步长](Drawer-RX-Step.png) |

## 历史截图

> 本页保留原始回放截图。[英文 OFF 恢复版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215)已将独立的「关」改回 `OFF`。

[全部机型](../) · [iT32R 操作与下载](../../iT32R/) · [待机修复记录](../../sony-zh/diagnostics/IT32R-X5-STANDBY.md) · [原界面报告](../../sony-zh/REPORT.md)

在主控频闪页下拉，点「联调」。勾选要单独调整的组，或留空调全部。点底部「功率」或上滑进入调值页，点左侧项目名切换四项。第二行切换「全部／选组」。两种范围独立记录，调整实时生效。「应用」确认当前范围，「复位」或退出撤销两种范围未应用的改动。功率、次数和频率支持拨轮加速。Gr 下「群拍」白字表示关闭，黄字表示开启，灰字表示不可用。

以下画面沿用 12 月 14 日的离线截图，频道和电量为模拟值。

| 频闪主页 | 选组页 · 勾选 A、B |
| --- | --- |
| ![频闪主页](afterLink.png) | ![选组页 · 勾选 A、B](picked.png) |

| 切换调节项目 | 选组 · 功率增加三分之一档 |
| --- | --- |
| ![切换调节项目](parameters.png) | ![选组 · 功率增加三分之一档](adjust.png) |

| 全部 · 调节所有已开启组 | 应用后 · 当前偏移归零 |
| --- | --- |
| ![全部 · 调节所有已开启组](scopeAll.png) | ![应用后 · 当前偏移归零](applied.png) |

| 联调次数 | 联调频率 |
| --- | --- |
| ![联调次数](count.png) | ![联调频率](hz.png) |

| 焦距偏移 · 按档调整 | 从预设恢复频闪 |
| --- | --- |
| ![焦距偏移 · 按档调整](mm.png) | ![从预设恢复频闪](presetToMulti.png) |

| 下拉菜单 | 保存选项 |
| --- | --- |
| ![下拉菜单](multiDrawer.png) | ![保存选项](multiSave.png) |

| 预设列表 | 回到 Gr |
| --- | --- |
| ![预设列表](multiSaved.png) | ![回到 Gr](presetToGr.png) |

| 群拍关闭 | 群拍开启 |
| --- | --- |
| ![群拍关闭](off.png) | ![群拍开启](on.png) |

| 步长设置 | TTL 协议 |
| --- | --- |
| ![步长设置](step.png) | ![TTL 协议](ttl.png) |
