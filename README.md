# Godox iT32、iT32R 与 V100 改版固件

## **禁止一切商业性行为，包括但不限于收费分发、收费安装或代刷、捆绑销售、付费下载，以及利用本项目固件、源码或其修改版本提供任何收费服务或牟利。**

**iT32、iT32R X5 联动版 · Multi 顶栏 Step 与菜单焦点**　[预发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-multi-step-20261216) · [菜单截图](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Preview.html) · [可重建源码](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/SHA256SUMS.txt)

保留原厂 Multi 标题，机顶和从属的 Multi 顶栏改用英文 Step，沿用 Multi 字体，缺少的 e、p 由原厂完整字库补齐。下拉菜单保留中文「步长」。主控布局和菜单字号不变。下拉后拨轮按屏幕顺序移动白框，首尾循环。Gr 主控可依次选群拍、步长。Multi 主控跳过不可用的群拍，联调、预设和步长均可用 SET 打开。机顶和从属会跳过禁用项，滚动到步长时自动把白框带进屏幕。

以本地 Master UI 为基础，保留菜单布局、图标、字体和触摸区域。相较 12 月 15 日公开的英文 OFF 版，还包含本地已有的快选组、联调分页、共用焦距列表和预设组别记忆。升级前请记录常用参数和预设，先用空槽测试。iT32 与 iT32R 不可互刷。V100 与原厂 X5 存档未更新。

顶栏 Step 在点击进入再返回、功率调节、收起菜单与拨轮操作后通过 16 项核对。两款各三种角色、两种语言设置共 12 组 Multi 画面对比通过。在两款 ARM 固件上完成 14 组下拉导航检查、10 组 SET 操作检查，204 个检查点的白框位置及卡片刷新通过核对。比较两次开关菜单、四个滚动位置的 32 张触摸画面，均与修复前本地版逐像素一致。已核对独立重建、X5 区、索尼保护及待机代码。模拟中未复现偶发图标丢失，尚未在实体灯上验证。 iT32R X5 待机逻辑本次未改。机顶和主控的本地模拟均到达 STOP 入口。六卡口机顶收到完整的半按测光帧后均恢复显示，索尼另测仅熄屏、主控及恢复后首帧即测光。索尼 Multi 机顶与主控另用修改模式位并重算校验的模拟帧，验证熄屏后测光、空闲后重入 STOP、首帧测光及空闲帧后测光。输入 M 档测光帧会切回 M，实机首帧尚未采集。USB 连接、机顶 M 档开启 S1/S2 光控会阻止深睡。屏幕关闭和整机待机分别计时。未测实机电流、首帧电气时序或实际放电，偶发不休眠原因仍待确认。

**V100 Multi UI R5 预发布** · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [界面对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [源码与固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/SHA256SUMS.txt)

V100 五卡口更新 Multi 主控、机顶和从属功率显示。分母与 OFF 独立居中，微调值显示在右侧。底栏 AUTO 加粗，字高增至 30 像素。联调保留上下边距，使用 36 像素中文字体。

R5 仅发布 V100S、C、F、N、O。五份固件已通过静态校验，独立重建结果逐字节一致。R5 未追加模拟或实机测试。预览为静态绘图，实际闪光输出、无线联动及机身兼容性仍需实机验证。

此前版本可查阅 [iT32 从属组标](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-rx-badge-20261215) 和 [iT32R 待机 Test2 与 V100 滑动 Test1](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-standby-v100-swipe-20261215)。

## 主控频闪与联调

主控可给 A–F、0–9 共 16 个远端组分别设置功率、次数、频率和焦距，也可以选中多组一起调。常规手动功率最低可选 1/1024。iT32 系列把常用中文菜单字放大加粗，用高亮区分群拍开关，并增加频闪拨轮加速和索尼机顶低功率保护。V100 五卡口采用三行频闪列表。

## 按灯体选固件

普通 iT32 与 iT32R 不可互刷。iT32R 后续仅更新 X5 联动版，保留原厂 X5 的版本已归入[历史发布](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214)。V100 必须匹配灯体卡口。首次使用建议下载对应的 ZIP，解压后核对 SHA-256。

| 机型与版本 | 直接下载 BIN | 分机型包 |
| --- | --- | --- |
| [iT32 普通版 · X5 联动](iT32/) | [iT32_V1.18.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32_V1.18.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32-V1.18-Multi-Step.zip) |
| [iT32R · X5 联动 · 12 月 16 日](iT32R/) | [iT32R_V1.02.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32R_V1.02.bin) | [固件、说明与核验记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32R-V1.02-Multi-Step.zip) |
| [V100S · 索尼](V100/) | [V100S_V1.06.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100S_V1.06.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100S-V1.06-Multi-UI-R5.zip) |
| [V100C · 佳能](V100/) | [V100C_V1.11.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100C_V1.11.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100C-V1.11-Multi-UI-R5.zip) |
| [V100F · 富士](V100/) | [V100F_V1.03.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100F_V1.03.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100F-V1.03-Multi-UI-R5.zip) |
| [V100N · 尼康](V100/) | [V100N_V1.05.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100N_V1.05.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100N-V1.05-Multi-UI-R5.zip) |
| [V100O · OM SYSTEM／松下](V100/) | [V100O_V1.04.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100O_V1.04.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100O-V1.04-Multi-UI-R5.zip) |

[V100 五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [普通 iT32 中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32-Manual.html) · [此前的辅助计时与切页日志](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v100-guards-20261215/Replay-Logs.zip) · [12 月 14 日历史合集，不含后续修复](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Multi-Sony-ZH-20261214-All.zip)

[V100 R5 发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [12 月 14 日发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214) · [界面图集](screens/) · [离线图集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [12 月 14 日验证报告](sony-zh/REPORT.md) · [源码与重建](sony-zh/) · [固件校验](SHA256SUMS.txt)

## 从两组开始联调

iT32 和 iT32R 在主控频闪页下拉点「联调」。V100 从顶栏或聚合菜单进入。三款灯都按各自的 Gr 界面分开选组和调值，单独调一组时只勾选那一组。

| iT32 系列 · 下拉选联调 | Multi · 步长 |
| --- | --- |
| ![联调白框](screens/iT32/Drawer-Multi-Link.png) | ![步长白框](screens/iT32R/Drawer-Multi-Step.png) |

| V100 · 选择调节项目 | 调值页 · 全部已开启组 |
| --- | --- |
| ![V100 · 选择调节项目](screens/V100-Multi-R5/V100-Param.png) | ![调值页 · 全部已开启组](screens/V100-Multi-R5/V100-Link.png) |

例如 A 为 1/1024，B 为 1/512。勾选 A、B，在「选组」下把功率加三分之一档，点「应用」。两组分别变为 **1/1024 +0.3** 和 **1/512 +0.3**。这时回到选组页取消 B，再调整就只改变 A。

在顶部选择 ALL 或「选组」。全调与「选组」分开记录。调节时实时发送，数字表示当前范围的相对变化。点「应用」确认当前范围内四个项目的改动，偏移归零。两个范围的改动都要保留时，分别应用一次。「复位」或退出联调会撤销两个范围未应用的改动，保留已经确认的参数。点顶栏带箭头的「选组」回选组页。「清空」取消勾选并撤回尚未应用的选组偏移。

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
e7587f93518434a63aba0bca9fedc7e750feee01732a5829d0783edbe4632a9f  V100/V100C_V1.11.bin
cb8ff60eedbe24819eb85b5e9ee6f15c469e678bd8423c9ef4db3bea4151cd21  V100/V100F_V1.03.bin
5614b70f64ea773c5c97814bd61f3ea8f6e828d43bcb128cd38262e9a731f399  V100/V100N_V1.05.bin
576e9460736046263efda9c34526ce65787f52d9a2672bf05f19a6bc4835d13b  V100/V100O_V1.04.bin
708a1bcb4c50d761c9f8e96efb6eaacc7240e741588949eb808786ffaf2f7152  V100/V100S_V1.06.bin
7fc5d0450b193b45f05502c331663ae86431bdd1e751353b527aadc7b7d513ee  iT32/iT32_V1.18.bin
46fec6ab6d52dad1b88e5c227acdbf8daf9a68cc3e8b558b7c29dc7040553bc4  iT32R/iT32R_V1.02.bin
bc4736e039a6980a54f310dca7f90e010ce1fff4de1f9f1528f5e2b2472e97ce  iT32R/stock-X5/iT32R_V1.02.bin
```

</details>
