# Godox iT32、iT32R 与 V100 改版固件

**主控频闪与联调 · 2026 年 12 月 14 日预发布**

主控可给 A–F、0–9 共 16 个远端组分别设置功率、次数、频率和焦距，也可以选中多组一起调。常规手动功率最低可选 1/1024。iT32 系列把常用中文菜单字放大加粗，用高亮区分群拍开关，并增加频闪拨轮加速和索尼机顶低功率保护。V100 五卡口采用三行频闪列表。

> 本版已通过离线仿真，尚未实机刷写或实拍。旧版在正常模拟电压下未稳定复现索尼小数档卡死，现场效果仍需验证。

## 按灯体选固件

普通 iT32 与 iT32R 不可互刷。两份 R 的 BIN 同名，按内嵌 X5 版本二选一。V100 必须匹配灯体卡口。首次使用建议下载对应的 ZIP，解压后核对 SHA-256。

| 机型与版本 | 直接下载 BIN | 分机型包 |
| --- | --- | --- |
| [iT32 普通版 · X5 联动](iT32/) | [iT32_V1.18.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32_V1.18.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32-V1.18-Multi-Sony-ZH.zip) |
| [iT32R · X5 联动](iT32R/) | [iT32R_V1.02.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32R_V1.02.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32R-V1.02-Multi-Sony-ZH-X5.zip) |
| [iT32R · 保留原厂 X5](iT32R/) | [iT32R_V1.02.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/multi-sony-zh-20261214/iT32R/stock-X5/iT32R_V1.02.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32R-V1.02-Multi-Sony-ZH-Stock-X5.zip) |
| [V100S · 索尼](V100/) | [V100S_V1.06.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100S_V1.06.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100S-V1.06-Multi-Layout02.zip) |
| [V100C · 佳能](V100/) | [V100C_V1.11.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100C_V1.11.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100C-V1.11-Multi-Layout02.zip) |
| [V100F · 富士](V100/) | [V100F_V1.03.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100F_V1.03.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100F-V1.03-Multi-Layout02.zip) |
| [V100N · 尼康](V100/) | [V100N_V1.05.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100N_V1.05.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100N-V1.05-Multi-Layout02.zip) |
| [V100O · OM SYSTEM／松下](V100/) | [V100O_V1.04.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100O_V1.04.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100O-V1.04-Multi-Layout02.zip) |

[全部 8 份固件](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Multi-Sony-ZH-20261214-All.zip) · [V100 五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/V100-Multi-Layout02-5mounts.zip) · [普通 iT32 中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32-Manual.html) · [所有发布附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/SHA256SUMS.txt)

[发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214) · [界面图集](screens/) · [离线图集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Preview.html) · [验证报告](sony-zh/REPORT.md) · [源码与重建](sony-zh/) · [固件校验](SHA256SUMS.txt)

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
- **焦距**　主控可发送 200 mm。实际焦距取决于从灯的无线变焦支持范围和锁定设置。本次回放的 iT32、iT32R 和 V100 接收固件将 24 mm 映射为 28 mm，将 135、200 mm 映射为 105 mm。其他机型需单独确认。

## 升级与回退

先记录重要设置和预设，备好原固件。文件名和设备版本号沿用原厂编号，下载后请按型号和校验值区分。用 Godox G3 V1.1 或更高版本刷写，普通 iT32 可在关机时按住 SET 再连接 USB。旧版可能无法读取新频闪预设，建议先用空槽测试。

[普通 iT32 Test5](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5-ttl-test5) · [iT32R Test8](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-v1.02-test8) · [V100 RC9 休眠修正版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-rc9-rtc-standby-test1) · [V100 R5 群拍无预设版](V100/stable/) · [iT32 分区闪光实验版](iT32/experimental/selective-flash/)

[神牛固件](https://godox.com/firmware-flash/) · [V100 支持页](https://www.godox.com/product-b/Flash/V100.html) · [Godox G3](https://www.godox.com/firmware-launcher-installers/) · [其他闪光灯固件](https://github.com/shengmojiaogexing/godox-firmware-lab)

<details>
<summary>仓库内 8 份 BIN 的 SHA-256</summary>

```text
8c52e3e94df99c713101b8feed05669ac9448aa578a82bf699158c9752acc01f  V100/V100C_V1.11.bin
341038e953491df123c46e6ad8535c789bb2ed54f547ba2d1947ec5ab361f670  V100/V100F_V1.03.bin
b2b7d3e2c7bf07de5157599a366314766077302119e84a30d1c5cd58c5981cf1  V100/V100N_V1.05.bin
7ccb34c22f9183e9a6360dc1801fce7d68ba51deb2fe7cb15eedcc9f3104aac6  V100/V100O_V1.04.bin
088a79e9d20c966977bc6216b2157d3ea1f029eb2738110ebe4d49badfe8356c  V100/V100S_V1.06.bin
3a1f360d00064bb645ec6fee0e6b09741e436c1cc6f065c816b680e39d41673a  iT32/iT32_V1.18.bin
e9aa771149437a9d5389c34fcad4a6cf0f0ce693a48c277b2f87d8f5685703ad  iT32R/iT32R_V1.02.bin
bc4736e039a6980a54f310dca7f90e010ce1fff4de1f9f1528f5e2b2472e97ce  iT32R/stock-X5/iT32R_V1.02.bin
```

</details>
