# Godox iT32、iT32R 与 V100 改版固件

## **禁止一切商业性行为，包括但不限于收费分发、收费安装或代刷、捆绑销售、付费下载，以及利用本项目固件、源码或其修改版本提供任何收费服务或牟利。**

**2026 年 12 月 15 日预发布 · [iT32R X5 待机 Test2 与 V100 滑动 Test1](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-standby-v100-swipe-20261215)**

- [iT32R V1.02 · 六卡口联动包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/iT32R-X5-Standby-20261215-Test2.zip)　iT32R X5 联动版在机顶单灯或主控待机时，过滤空闲通信引起的亮屏、回电亮绿灯和定时绿灯短闪。保留半按测光、按键和有效触摸唤醒。六种卡口共用一个 BIN。索尼机顶 M 档仍向机身回报不低于 1/256 的功率。[待机检查记录](sony-zh/diagnostics/IT32R-X5-STANDBY.md)
- [V100 · 五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100-Swipe-5mounts-20261215-Test1.zip)　S、C、F、O 口在主控滑回菜单时，等页面切换完成再恢复选灯或预设，避免新旧页面同时占用绘图内存。N 口未复现同一死循环，沿用原来的返回流程。五个卡口都处理了按住屏幕切页后，松手误点新页面的问题。[各卡口结果](sony-zh/diagnostics/V100-MOUNT-SWIPE.md)

> iT32R Test2 已完成重建和静态检查，尚未做新版模拟。V100 有分卡口模拟记录，间隔短至 15 毫秒时仍可能漏掉一次抬手。两款均待实机验证。文件名和灯体版本号沿用旧版，请按机型和 SHA-256 核对。

[分机型下载](#按灯体选固件) · [统一源码与重建](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/SHA256SUMS.txt) · [上一版 iT32R 索尼回报保护](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-v1.02-x5s-m256-20261215) · [上一版 V100 主控切换保护](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v100-guards-20261215)

**2026 年 12 月 15 日预发布 · [普通 iT32 V1.18 从属组标修复](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-rx-badge-20261215)**

普通 iT32 在正常闪光的从属页可清晰显示 A–F。已回放 TTL 和手动 M 两种模式，逐组核对 16 个组标、选组网格和接收地址。保留索尼辅助计时保护和原有 X5 镜像。仅完成离线验证，尚未实机刷写。

[下载普通 iT32 固件包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/iT32-V1.18-RX-Badge-20261215.zip) · [查看修复前后画面](screens/iT32/#正常闪光从属页) · [全部组别离线对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/Compare.html) · [普通版源码与回放](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/SHA256SUMS.txt)

## 主控频闪与联调

主控可给 A–F、0–9 共 16 个远端组分别设置功率、次数、频率和焦距，也可以选中多组一起调。常规手动功率最低可选 1/1024。iT32 系列把常用中文菜单字放大加粗，用高亮区分群拍开关，并增加频闪拨轮加速和索尼机顶低功率保护。V100 五卡口采用三行频闪列表。

## 按灯体选固件

普通 iT32 与 iT32R 不可互刷。iT32R 后续仅更新 X5 联动版，保留原厂 X5 的版本已归入[历史发布](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214)。V100 必须匹配灯体卡口。首次使用建议下载对应的 ZIP，解压后核对 SHA-256。

| 机型与版本 | 直接下载 BIN | 分机型包 |
| --- | --- | --- |
| [iT32 普通版 · X5 联动](iT32/) | [iT32_V1.18.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/iT32_V1.18.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/iT32-V1.18-RX-Badge-20261215.zip) |
| [iT32R · X5 联动 · 12 月 15 日](iT32R/) | [iT32R_V1.02.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/iT32R_V1.02.bin) | [固件、源码与核验记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/iT32R-X5-Standby-20261215-Test2.zip) |
| [V100S · 索尼](V100/) | [V100S_V1.06.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100S_V1.06.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100S-V1.06-Swipe-Test1.zip) |
| [V100C · 佳能](V100/) | [V100C_V1.11.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100C_V1.11.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100C-V1.11-Swipe-Test1.zip) |
| [V100F · 富士](V100/) | [V100F_V1.03.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100F_V1.03.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100F-V1.03-Swipe-Test1.zip) |
| [V100N · 尼康](V100/) | [V100N_V1.05.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100N_V1.05.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100N-V1.05-Swipe-Test1.zip) |
| [V100O · OM SYSTEM／松下](V100/) | [V100O_V1.04.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100O_V1.04.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100O-V1.04-Swipe-Test1.zip) |

[V100 五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/V100-Swipe-5mounts-20261215-Test1.zip) · [普通 iT32 中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/iT32-Manual.html) · [此前的辅助计时与切页日志](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v100-guards-20261215/Replay-Logs.zip) · [12 月 14 日历史合集，不含后续修复](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Multi-Sony-ZH-20261214-All.zip)

[本次发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-standby-v100-swipe-20261215) · [12 月 14 日发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214) · [界面图集](screens/) · [离线图集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/Preview.html) · [12 月 14 日验证报告](sony-zh/REPORT.md) · [源码与重建](sony-zh/) · [固件校验](SHA256SUMS.txt)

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
5da7718ea135d25ef58a95a3d09be3e30ec41019d2570f87986bc85f12c6bfc7  V100/V100C_V1.11.bin
6e05c63ab26a2667270095b55ebc5ad8dc4361ae7b47bd401e73316806c144e5  V100/V100F_V1.03.bin
dacaed13577e6026f745f2fe13c3827bb6c07e57b275abd76367f36b012f324a  V100/V100N_V1.05.bin
d5289c3b9f91a64a11390e01d6906b75b5721c8db33578777dfe6d538d6f55c4  V100/V100O_V1.04.bin
66020e5108ffbae7ff9635fa549f7b3b5985bdad45dd15a734aa709cd50357c5  V100/V100S_V1.06.bin
35bc20d8e90e7cd7b8229e4d23b106301115bace7f6c6875c7160e8daa42577c  iT32/iT32_V1.18.bin
bbc455c9df38cd24344be5a06f84e008d32c3ecece466f573ed99b52f0004e7a  iT32R/iT32R_V1.02.bin
bc4736e039a6980a54f310dca7f90e010ce1fff4de1f9f1528f5e2b2472e97ce  iT32R/stock-X5/iT32R_V1.02.bin
```

</details>
