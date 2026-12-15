# Godox iT32、iT32R 与 V100 改版固件

## **禁止一切商业性行为，包括但不限于收费分发、收费安装或代刷、捆绑销售、付费下载，以及利用本项目固件、源码或其修改版本提供任何收费服务或牟利。**

**2026 年 12 月 15 日预发布 · [恢复英文 OFF](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215)**

普通 iT32 和 iT32R X5 联动版恢复独立的 `OFF`，使用原厂字体和位置。V100 五个卡口的主控频闪列表用灰色 `OFF` 标识已关闭的组。其他中文菜单和「群拍」高亮保持原样。

[分机型下载](#按灯体选固件) · [七份固件合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Native-OFF-20261215.zip) · [源码与固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/SHA256SUMS.txt) · [静态核验记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/native-off-static.json)

本次只改显示，保留普通版从属组标、iT32R 待机与索尼回报保护、V100 切页和滑动修复。已独立重建并逐字节核对，未新增模拟或实机验证。图集沿用之前的模拟截图。

此前版本可查阅 [iT32 从属组标](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-rx-badge-20261215) 和 [iT32R 待机 Test2 与 V100 滑动 Test1](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-standby-v100-swipe-20261215)。

## 主控频闪与联调

主控可给 A–F、0–9 共 16 个远端组分别设置功率、次数、频率和焦距，也可以选中多组一起调。常规手动功率最低可选 1/1024。iT32 系列把常用中文菜单字放大加粗，用高亮区分群拍开关，并增加频闪拨轮加速和索尼机顶低功率保护。V100 五卡口采用三行频闪列表。

## 按灯体选固件

普通 iT32 与 iT32R 不可互刷。iT32R 后续仅更新 X5 联动版，保留原厂 X5 的版本已归入[历史发布](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214)。V100 必须匹配灯体卡口。首次使用建议下载对应的 ZIP，解压后核对 SHA-256。

| 机型与版本 | 直接下载 BIN | 分机型包 |
| --- | --- | --- |
| [iT32 普通版 · X5 联动](iT32/) | [iT32_V1.18.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32_V1.18.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32-V1.18-Native-OFF-20261215.zip) |
| [iT32R · X5 联动 · 12 月 15 日](iT32R/) | [iT32R_V1.02.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32R_V1.02.bin) | [固件、说明与核验记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32R-V1.02-Native-OFF-20261215.zip) |
| [V100S · 索尼](V100/) | [V100S_V1.06.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100S_V1.06.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100S-V1.06-Native-OFF-20261215.zip) |
| [V100C · 佳能](V100/) | [V100C_V1.11.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100C_V1.11.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100C-V1.11-Native-OFF-20261215.zip) |
| [V100F · 富士](V100/) | [V100F_V1.03.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100F_V1.03.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100F-V1.03-Native-OFF-20261215.zip) |
| [V100N · 尼康](V100/) | [V100N_V1.05.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100N_V1.05.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100N-V1.05-Native-OFF-20261215.zip) |
| [V100O · OM SYSTEM／松下](V100/) | [V100O_V1.04.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100O_V1.04.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100O-V1.04-Native-OFF-20261215.zip) |

[V100 五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/V100-Native-OFF-5mounts-20261215.zip) · [普通 iT32 中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32-Manual.html) · [此前的辅助计时与切页日志](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v100-guards-20261215/Replay-Logs.zip) · [12 月 14 日历史合集，不含后续修复](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Multi-Sony-ZH-20261214-All.zip)

[本次发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215) · [12 月 14 日发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214) · [界面图集](screens/) · [离线图集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Preview.html) · [12 月 14 日验证报告](sony-zh/REPORT.md) · [源码与重建](sony-zh/) · [固件校验](SHA256SUMS.txt)

## 从两组开始联调

iT32 和 iT32R 在主控频闪页下拉点「联调」。V100 从顶栏或聚合菜单进入。三款灯都按各自的 Gr 界面分开选组和调值，单独调一组时只勾选那一组。

| iT32 系列 · 选择组别 | 调值页 · 只调已选组 |
| --- | --- |
| ![iT32 系列 · 选择组别](screens/iT32/picked.png) | ![调值页 · 只调已选组](screens/iT32/adjust.png) |

| V100 · 选择调节项目 | 调值页 · 全部已开启组 |
| --- | --- |
| ![V100 · 选择调节项目](screens/V100S/parameters.png) | ![调值页 · 全部已开启组](screens/V100S/scopeAll.png) |

例如 A 为 1/1024，B 为 1/512。勾选 A、B，在「选组」下把功率加三分之一档，点「应用」。两组分别变为 **1/1024 +0.3** 和 **1/512 +0.3**。这时回到选组页取消 B，再调整就只改变 A。

第二行「全部」与「选组」分开记录。调节时实时发送，数字表示当前范围的相对变化。点「应用」确认当前范围内四个项目的改动，偏移归零。两个范围的改动都要保留时，分别应用一次。「复位」或退出联调会撤销两个范围未应用的改动，保留已经确认的参数。点顶栏带箭头的「选组」或下滑回选组页。「清空」取消勾选并撤回尚未应用的选组偏移。

- **iT32 和 iT32R** 可将频闪参数保存到预设。Gr 菜单中的「群拍」黄字为开、白字为关、灰字为不可用。频闪下群拍不可用。
- **V100** 在当前开机期间保留频闪参数。频闪页的预设和群拍置灰，Gr 预设与群拍沿用原流程。
- **焦距**　主控可发送 200 mm。实际焦距取决于从灯的无线变焦支持范围和锁定设置。此前回放的 iT32、iT32R 和 V100 接收固件将 24 mm 映射为 28 mm，将 135、200 mm 映射为 105 mm。其他机型需单独确认。

## 升级与回退

先记录重要设置和预设，备好原固件。文件名和设备版本号沿用原厂编号，下载后请按型号和校验值区分。用 Godox G3 V1.1 或更高版本刷写，普通 iT32 可在关机时按住 SET 再连接 USB。旧版可能无法读取新频闪预设，建议先用空槽测试。

[普通 iT32 Test5](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5-ttl-test5) · [iT32R Test8](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-v1.02-test8) · [V100 RC9 休眠修正版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-rc9-rtc-standby-test1) · [V100 R5 群拍无预设版](V100/stable/) · [iT32 分区闪光实验版](iT32/experimental/selective-flash/)

[神牛固件](https://godox.com/firmware-flash/) · [V100 支持页](https://www.godox.com/product-b/Flash/V100.html) · [Godox G3](https://www.godox.com/firmware-launcher-installers/) · [其他闪光灯固件](https://github.com/shengmojiaogexing/godox-firmware-lab)

<details>
<summary>仓库内 8 份 BIN 的 SHA-256（含存档的原厂 X5 版）</summary>

```text
c7d44d1133fadeb7b8186dd9eae3aa84f6227b8668f5a25b33401086350d94ac  V100/V100C_V1.11.bin
15e5a78aa359dc1e9bfd9b4384abbf1900ab1c7c8805a1c8a6fd10e6dd5b7c45  V100/V100F_V1.03.bin
1c410444d19583cd94d29c14bbe665de5b48ad5ad6b461e8d1d177d3b3c5c72b  V100/V100N_V1.05.bin
65ac4d52f05c81d5ddf33f04ee87487f94f6a0887de22a1a12f54391141715fd  V100/V100O_V1.04.bin
dd71c1b45839c1f201bdbdc23c4ec8e1badf9de9be6869804364b38ca3352803  V100/V100S_V1.06.bin
d7ad16a209b42fdd18cca74659b93a97e3859a2dd503eef5e3192a298f47882c  iT32/iT32_V1.18.bin
6886d8a48f44fc60a903765131b65a4da59878272cd2a380a0ad100bc000d51f  iT32R/iT32R_V1.02.bin
bc4736e039a6980a54f310dca7f90e010ce1fff4de1f9f1528f5e2b2472e97ce  iT32R/stock-X5/iT32R_V1.02.bin
```

</details>
