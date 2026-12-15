# 普通 iT32 V1.18 · 恢复英文 OFF

> 独立的 `OFF` 恢复原厂字体和位置。「群拍」开启时仍会高亮，其余中文标签不变。已完成独立重建和[静态核验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/native-off-static.json)，未追加模拟或实机验证。截图与回放记录沿用早期版本。

**2026 年 12 月 15 日预发布 · X5 联动**　仅适用普通 iT32。[iT32R 请在这里下载](../iT32R/)，两款不可互刷。

[固件与说明 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32-V1.18-Native-OFF-20261215.zip) · [直接下载 BIN](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32_V1.18.bin) · [中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/iT32-Manual.html) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/SHA256SUMS.txt)

[发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215) · [全部组别离线对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/Compare.html) · [界面图集](../screens/iT32/) · [源码和重建](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip) · [重建说明](../sony-zh/)

## 正常闪光从属页

此前版本修复左上角的 A–F 组标显示成噪点的问题。点彩色组标打开选组网格，再点目标组返回从属页。TTL 和 M 档各切遍 16 组后，组标与 Test5 逐像素一致，数字页和选组网格与上一版相同。以上为离线回放，尚未实机刷写。

| 修复前 · A 组 | 修复后 · A 组 |
| --- | --- |
| ![修复前的 A 组](../screens/iT32/rx-before.png) | ![修复后的 A 组](../screens/iT32/rx-a.png) |

本版保留[此前 AuxGuard](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v100-guards-20261215)的索尼机顶 M 档辅助计时保护。本次只改翻译词表和容器校验，七份 X5 镜像、功率和无线代码均未改变。[固件校验](SHA256SUMS.txt) · [历史版 Test5](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5-ttl-test5)

## 主控界面

| 分组调节 | 频闪联调 |
| --- | --- |
| ![分组调节](../screens/iT32/afterLink.png) | ![频闪联调](../screens/iT32/adjust.png) |

## 频闪与联调

1. 在主控快捷菜单把 Gr 切到「频闪」。选组时短按 SET 切换开关。点功率后横滑或转动拨轮，松手后仍可继续用拨轮微调。点次数或频率进入双列，长按 SET 切列，短按退出。
2. 下拉点「联调」。先点组号，橙框表示已选。只勾选 A 就能单调 A，勾选 A、B 可一起调。刚进入时没有勾选，默认用「全部」调所有已开启的组。灰色组不参与。
3. 点底部「功率」或上滑进入调值页。点读数左侧的项目名，选择功率、次数、频率或焦距。点加减、横滑读数或转动拨轮，各组按原值相对变化。焦距按档变化，本机 M 不参与。改变功率或频率可能按灯体上限降低次数。
4. 第二行「全部」与「选组」分开记录。调节时实时发送，数字表示当前范围的相对变化。点「应用」确认当前范围内四个项目的改动，偏移归零。两个范围的改动都要保留时，分别应用一次。
5. 「复位」或退出联调会撤销两个范围未应用的改动，保留已经确认的参数。点顶栏带箭头的「选组」或下滑回选组页。「清空」取消勾选并撤回尚未应用的选组偏移。在调值页短按 SET 或点右上角返回箭头可退出。
6. 在「预设」中选空槽，点「保存」。勾选功率会一起保存组开关、功率、次数和频率，焦距单独勾选。旧版可能无法识别频闪预设，升级前请记录常用设置。

| 勾选 A、B | 点项目名切换四项 |
| --- | --- |
| ![勾选 A、B](../screens/iT32/picked.png) | ![点项目名切换四项](../screens/iT32/parameters.png) |

| 全部 · 所有已开启组 | 应用后 · 当前范围偏移归零 |
| --- | --- |
| ![全部 · 所有已开启组](../screens/iT32/scopeAll.png) | ![应用后 · 当前范围偏移归零](../screens/iT32/applied.png) |

例如 A 为 1/1024，B 为 1/512。勾选 A、B，在「选组」下把功率加三分之一档，点「应用」。两组分别变为 **1/1024 +0.3** 和 **1/512 +0.3**。这时回到选组页取消 B，再调整就只改变 A。

主控可发送 200 mm。实际焦距取决于从灯的无线变焦支持范围和锁定设置。此前回放的 iT32、iT32R 和 V100 接收固件将 24 mm 映射为 28 mm，将 135、200 mm 映射为 105 mm。其他机型需单独确认。

## 拨轮快慢

频闪单组和联调中的功率、次数、频率支持拨轮加速。连续同向单格输入的前两格按原步长调整，之后按速度每格走 1、2 或 3 步。停顿、反向或触摸后恢复单步。选组和焦距保持原有步进。连续两个间隔都在 1–70 ms 时走两步，都在 1–35 ms 时走三步。已合并的多格输入不重复加速。

## 中文菜单与群拍

「群拍」「预设」「联调」「步长」用 24 像素粗体，约占 72 像素菜单块高度的三分之一。简中菜单使用「预设」「步长」「选组」「全部」「返回」等中文标签。Gr 下点「群拍」切换，黄字表示开启，白字表示关闭。灰字表示当前不可用，频闪下无法打开群拍。

| 群拍关闭 | 群拍开启 |
| --- | --- |
| ![群拍关闭](../screens/iT32/off.png) | ![群拍开启](../screens/iT32/on.png) |

## 索尼机顶低功率

普通版沿用既有的低功率回报限制。机顶单灯 M 档低于 1/256 时，灯体向 X5 S 回报 1/256，仍按本地档位计时。此前已补上辅助触发分支的零计时检查。先前 28 组零值注入均完成清理，56 条正常计时和门控记录与旧版一致。七份 X5 附件镜像未变。iT32R 的半按快门问题与该修复分开处理，详见 [R 版说明](../iT32R/)。

## 沿用的 TTL 与机顶操作

修复索尼、OM／松下、富士、徕卡离机精准线性协议接收时误用佳能解码的问题。主控使用精准线性协议、从灯使用自动跟随并收到有效补偿同步帧时，暂时停用从灯本地补偿，退出跟随后恢复原值。未收到同步帧且未处于跟随状态时，本地补偿仍生效。

仅完成离线回放，尚未实机验证。六种卡口的普通同步计数和高速同步首个 PWM 样本已与 神牛协议对照。丢失原始功率帧时只能近似还原，富士普通同步样本从 48 还原为 49。

索尼 X5 S 机顶单灯模式下，双击中央数字或在灯上选择 TTL/M 后，灯体优先保留所选模式，避免半按快门时被相反模式的回报覆盖。机身菜单主动改动 TTL/M 也可能不会同步到灯体，请在灯上切换。原有双击手势不变。已通过模拟报文和界面回放，尚未完成 A7M5 实机验证。

主控 Gr 调节 TTL 补偿会向该组重发 TTL 模式。要同步补偿显示，请在主控选择「精准线性协议」，从灯选择「自动跟随」。从灯显示主控补偿和橙条，跟随期间暂停叠加本地补偿。神牛协议只刷新模式。

[历次源码](source/)
