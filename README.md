# Godox iT32、iT32R 与 V100 改版固件

常规手动功率最低可调至 **1/1024**，无线主控和被控均支持 **A–F、0–9**。iT32 版本会在正常关机时保存主控组的设置。V100 版本精简了主控界面的内存占用，并修复了短按 SET 退出编辑和退出 ZOOM 后无法选择新增组的问题。

## 下载

**V100 RC9 五卡口休眠计时修正测试版 1（预发布）**。五口更新主控与菜单操作，S、F、O 修正休眠计时。实机待测。[按卡口选固件](V100/) · [发布附件与校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-rc9-rtc-standby-test1) · [源码与验证](V100/source/rc9-rtc-standby-test1/)

[iT32](iT32/) · [iT32R](iT32R/) · [V100](V100/) · [其他闪光灯固件看这里](https://github.com/shengmojiaogexing/godox-firmware-lab)

| 文件夹 | 适用机型 | 固件 |
| --- | --- | --- |
| [iT32](iT32/) | 普通版 iT32 V1.18 Test4，X5 联动，索尼机顶双击切换后保留灯体 TTL/M 模式 | [X5 联动版 BIN](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-x5s-mode-test4/iT32_V1.18.bin) · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5s-mode-test4) · [源码与重建](iT32/source/x5s-mode-test4/) · [下载中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-x5s-mode-test4/iT32-Manual.html) |
| [iT32R](iT32R/) | iT32R V1.02 Test6，恢复主界面双击切换 TTL／M，修正索尼机顶半按跳回 TTL | [X5 联动版 BIN](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/it32r-v1.02-test6/iT32R/iT32R_V1.02.bin) · [保留原厂 X5 版 BIN](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/it32r-v1.02-test6/iT32R/stock-X5/iT32R_V1.02.bin) · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-v1.02-test6) · [说明与校验](iT32R/) · [源码](iT32R/source/) |
| [V100](V100/) | V100 C（Canon） | [V100C_V1.11.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100C_V1.11.bin) |
| [V100](V100/) | V100 N（Nikon） | [V100N_V1.05.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100N_V1.05.bin) |
| [V100](V100/) | V100 S（Sony），含 M256-test1 半按快门改动 | [V100S_V1.06.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100S_V1.06.bin) |
| [V100](V100/) | V100 F（Fujifilm） | [V100F_V1.03.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100F_V1.03.bin) |
| [V100](V100/) | V100 O（OM SYSTEM／Panasonic） | [V100O_V1.04.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100O_V1.04.bin) |

V100 五个卡口已修复下拉菜单中造型灯按钮右上角的两条白线。五口均已更新 TTL 功率换算。使用扩展无线 TTL 时，主控选择「精准线性协议」，从灯选择「TTL 接收 Auto」。主控默认选项为「Godox协议」。索尼版包含 M256-test1 半按快门改动。[版本说明与收发验证](V100/README.md)

iT32 的 TTL 发射选项为「Godox协议」和「精准线性协议」。在机顶和从属模式下可从下拉菜单右上角进入「步长」。主控模式可从下拉快捷菜单进入「联调」，选择整体或选定组调光。联调数值页上滑回主控后，再下拉会直接回到数值页，保留组别和调整值。功率页从右侧边缘左滑进入逐组变焦页，反向滑动返回。AUTO 显示空条，24 mm 亮第一格。

### iT32 分区闪光中间测试版

- [中间版本说明、固件及源码](iT32/experimental/selective-flash/)，包含测试包和开发审查记录。该版仍待完成与实机验证。

### V100 群拍无预设稳定版

- [V100 R5 五卡口](V100/stable/)按机身卡口选择 BIN，支持 All-Shoot 群拍。

点击表格中的 BIN 文件名即可直接下载。用 **Godox G3 V1.1 或更高版本**刷写。V100 要按机身卡口选文件。iT32 可在关机时按住 SET 再连接 USB。原厂固件和升级工具见 [iT32 固件页](https://godox.com/firmware-flash/)、[V100 支持页](https://www.godox.com/product-b/Flash/V100.html)和 [Godox G3 下载页](https://www.godox.com/firmware-launcher-installers/)。

本页为改版固件。文件名及设备显示版本号沿用原厂版本，可用以下校验值区分。未逐一卡口实测的操作以相应版本的验证说明为准。

<details>
<summary>固件 SHA-256</summary>

```text
32f3b4cdec5da7b8452184225af8704cdb73f82032537ac2f4cfb6380422273c  iT32/iT32_V1.18.bin
b99aab403e2d6d54e8ffac5ec0b62160a4d8cd703c49a565dfd5338f67f3bc31  iT32R/iT32R_V1.02.bin
686652a9ff80a82a46d4300623c42638dd2364bced645410d2984c25d796ee9d  iT32R/stock-X5/iT32R_V1.02.bin
c7614898eda15f497d515825cb98604d1e77ed13ff583606a5600468c10d06af  V100/V100C_V1.11.bin
9e5a5a6d6096edb869695036f8dc8ede50264a396f14ce9836ba231722e5be95  V100/V100N_V1.05.bin
1d55e7d980da131e65b42d3dc88933e41c1072d6336fcafd9dbf65609917dd87  V100/V100S_V1.06.bin
c7ae6561106328ecc82dfbc145be172c997d38b033a64fdc38cf146726395f7f  V100/V100F_V1.03.bin
8b711a58aad9711b2068412cc5972551252e0da21a456a78f268eb32266e260d  V100/V100O_V1.04.bin
```

</details>
