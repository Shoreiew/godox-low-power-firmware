# iT32R V1.02 · X5 联动版 · Multi 顶栏 Step 与菜单焦点

**iT32R V1.02 · Multi Step**　[下载 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32R-V1.02-Multi-Step.zip) · [iT32R_V1.02.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/iT32R_V1.02.bin)

仅适用于 iT32R X5 联动版。六卡口共用一份固件。 **iT32 与 iT32R 不可互刷。** [返回全部机型](../README.md#最新固件下载)

[本机型截图](../screens/iT32R/) · [源码](source/) · [固件校验](SHA256SUMS.txt) · [测试记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/checks.json)

[发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-multi-step-20261216) · [界面图集](../screens/iT32R/) · [离线图集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Preview.html) · [历史待机核验记录](../sony-zh/diagnostics/IT32R-X5-STANDBY.md) · [源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Source-Rebuild.zip) · [重建说明](../sony-zh/master-ui/) · [固件校验](SHA256SUMS.txt)

## 12 月 16 日更新

保留原厂 Multi 标题，机顶和从属的 Multi 顶栏改用英文 Step，沿用 Multi 字体，缺少的 e、p 由原厂完整字库补齐。下拉菜单保留中文「步长」。主控布局和菜单字号不变。下拉后拨轮按屏幕顺序移动白框，首尾循环。Gr 主控可依次选群拍、步长。Multi 主控跳过不可用的群拍，联调、预设和步长均可用 SET 打开。机顶和从属会跳过禁用项，滚动到步长时自动把白框带进屏幕。

以本地 Master UI 为基础，保留菜单布局、图标、字体和触摸区域。相较 12 月 15 日公开的英文 OFF 版，还包含本地已有的快选组、联调分页、共用焦距列表和预设组别记忆。升级前请记录常用参数和预设，先用空槽测试。iT32 与 iT32R 不可互刷。V100 与原厂 X5 存档未更新。

iT32R X5 联动版在机顶单灯或主控待机时，过滤空闲通信引起的亮屏、回电亮绿灯和定时绿灯短闪。保留半按测光、按键和有效触摸唤醒。六种卡口共用一个 BIN。适用索尼 S、佳能 C、尼康 N、富士 F、OM／松下 O 和徕卡 L。

> 已完成编译、静态检查和独立重建。旧版与索尼 Test1 有模拟记录，当前联动版待机回放见页首，尚未实机验证。灯体依据 X5 连接标志判断状态，单独装上 X5 但没有上机时也可能取消待机绿灯短闪。无线从属模式及拆下 X5 后保留定时指示。

索尼机顶 M 档给机身的功率回报最低为 **1/256**。灯体仍可选 1/1024 和小数档。下载后请按 SHA-256 区分同名固件。[普通 iT32 在此下载](../iT32/)。

> **索尼 M 档回报保护的生效条件**　实体 X5 S 需要加载新版附件镜像。仅凭灯体显示的 V1.02 无法确认更新成功。本次已完成静态检查、旧记录核算和源码重建，尚未实机验证索尼 M5 半按快门黑屏是否消除。

<details>
<summary>模拟验证与已知限制</summary>

[专项检查记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/checks.json)　顶栏 Step 在点击进入再返回、功率调节、收起菜单与拨轮操作后通过 16 项核对。两款各三种角色、两种语言设置共 12 组 Multi 画面对比通过。在两款 ARM 固件上完成 14 组下拉导航检查、10 组 SET 操作检查，204 个检查点的白框位置及卡片刷新通过核对。比较两次开关菜单、四个滚动位置的 32 张触摸画面，均与修复前本地版逐像素一致。已核对独立重建、X5 区、索尼保护及待机代码。模拟中未复现偶发图标丢失，尚未在实体灯上验证。 iT32R X5 待机逻辑本次未改。机顶和主控的本地模拟均到达 STOP 入口。六卡口机顶收到完整的半按测光帧后均恢复显示，索尼另测仅熄屏、主控及恢复后首帧即测光。索尼 Multi 机顶与主控另用修改模式位并重算校验的模拟帧，验证熄屏后测光、空闲后重入 STOP、首帧测光及空闲帧后测光。输入 M 档测光帧会切回 M，实机首帧尚未采集。USB 连接、机顶 M 档开启 S1/S2 光控会阻止深睡。屏幕关闭和整机待机分别计时。未测实机电流、首帧电气时序或实际放电，偶发不休眠原因仍待确认。

</details>

[12 月 14 日联动版与原厂 X5 历史版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-sony-zh-20261214) · [Test8](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-v1.02-test8) · [R 版源码索引](source/)

## 下拉菜单回放

| Multi 机顶 | Multi 从属 |
| --- | --- |
| ![机顶](../screens/iT32R/Multi-Top.png) | ![从属](../screens/iT32R/Multi-RX.png) |

[主控画面](../screens/iT32R/Multi-Master.png)

| Gr 群拍 | Gr 步长 |
| --- | --- |
| ![Gr 群拍](../screens/iT32R/Drawer-Gr-Shoot.png) | ![Gr 步长](../screens/iT32R/Drawer-Gr-Step.png) |

| Multi 联调 | Multi 预设 |
| --- | --- |
| ![Multi 联调](../screens/iT32R/Drawer-Multi-Link.png) | ![Multi 预设](../screens/iT32R/Drawer-Multi-Preset.png) |

| Multi 步长 | 从属步长 |
| --- | --- |
| ![Multi 步长](../screens/iT32R/Drawer-Multi-Step.png) | ![从属步长](../screens/iT32R/Drawer-RX-Step.png) |

## 历史界面对照

| 分组调节 | 频闪联调 |
| --- | --- |
| ![分组调节](../screens/iT32R/afterLink.png) | ![频闪联调](../screens/iT32R/adjust.png) |

## 频闪与联调

1. 在主控下拉菜单切到 Multi。点左侧组号进入快选，双击功率区切换当前组开关。短按 SET 在组别、功率、次数和频率间切换。点焦距或从右向左滑打开焦距列表。
2. 下拉点「联调」。先点组号，橙框表示已选。只勾选 A 就能单调 A，勾选 A、B 可一起调。刚进入时没有勾选，默认用 ALL调所有已开启的组。灰色组不参与。
3. 点底部「功率」或上滑进入调值页。点中间读数，选择功率、次数、频率或焦距。点加减、横滑读数或转动拨轮，各组按原值相对变化。焦距按档变化，本机 M 不参与。改变功率或频率可能按灯体上限降低次数。
4. 顶部 ALL与「选组」分开记录。调节时实时发送，数字表示当前范围的相对变化。点「应用」确认当前范围内四个项目的改动，偏移归零。两个范围的改动都要保留时，分别应用一次。
5. 点左侧复位图标或退出联调会撤销两个范围未应用的改动，保留已经确认的参数。点顶栏带箭头的「选组」或下滑回选组页。「清空」取消勾选并撤回尚未应用的选组偏移。在调值页短按 SET 可退出。
6. 在「预设」中选空槽，点「保存」。勾选功率会一起保存组开关、功率、次数和频率，焦距单独勾选。旧版可能无法识别频闪预设，升级前请记录常用设置。

| 勾选 A、B | 点项目名切换四项 |
| --- | --- |
| ![勾选 A、B](../screens/iT32R/picked.png) | ![点项目名切换四项](../screens/iT32R/parameters.png) |

| 全部 · 所有已开启组 | 应用后 · 当前范围偏移归零 |
| --- | --- |
| ![全部 · 所有已开启组](../screens/iT32R/scopeAll.png) | ![应用后 · 当前范围偏移归零](../screens/iT32R/applied.png) |

例如 A 为 1/1024，B 为 1/512。勾选 A、B，在「选组」下把功率加三分之一档，点「应用」。两组分别变为 **1/1024 +0.3** 和 **1/512 +0.3**。这时回到选组页取消 B，再调整就只改变 A。

主控可发送 200 mm。实际焦距取决于从灯的无线变焦支持范围和锁定设置。此前回放的 iT32、iT32R 和 V100 接收固件将 24 mm 映射为 28 mm，将 135、200 mm 映射为 105 mm。其他机型需单独确认。

## 拨轮快慢

频闪单组和联调中的功率、次数、频率支持拨轮加速。连续同向单格输入的前两格按原步长调整，之后按速度每格走 1、2 或 3 步。停顿、反向或触摸后恢复单步。选组和焦距保持原有步进。连续两个间隔都在 1–70 ms 时走两步，都在 1–35 ms 时走三步。已合并的多格输入不重复加速。

## 中文菜单与群拍

「群拍」「预设」「联调」「步长」用 24 像素粗体，约占 72 像素菜单块高度的三分之一。简中菜单使用「预设」「步长」「选组」「全部」「返回」等中文标签。Gr 下点「群拍」切换，黄字表示开启，白字表示关闭。灰字表示当前不可用，频闪下无法打开群拍。

| 群拍关闭 | 群拍开启 |
| --- | --- |
| ![群拍关闭](../screens/iT32R/off.png) | ![群拍开启](../screens/iT32R/on.png) |

## 索尼机顶低功率

[上一版 X5 S 回报保护](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-v1.02-x5s-m256-20261215)已包含在待机 Test2 中。

灯体给附件的 D0 回复已有功率限制。现在 X5 S 还会在向机身编码手动功率时再次检查，覆盖机身输入在轮询后更新内部功率的情况。1/1024 +0.3、1/512 +0.3 和更低的手动功率统一报告为 1/256，1/256 以上照常编码。灯体出光控制、TTL、频闪、无线联调和其他卡口保持原样。

[索尼 1/256 保护的核验记录](source/sony_m256/) · [12 月 14 日基线测试报告](../sony-zh/REPORT.md)

## 沿用的 Test8 功能与已知限制

- 离机 TTL 接收选「自动跟随」时，主控发来的能量不再叠加从灯的本地补偿。即使从灯显示本地补偿，该值也不参与此次计算，原设置保留。需要从灯单独补偿时，请选「仅原厂」并确认 A 组本地补偿可见。
- 调整跨品牌计时处理，优先保留同组原厂能量码。索尼普通同步缺少 B9 时，可用匹配的精准线性 E5 近似还原，存在取整误差。
- 延续 Test6 的主界面双击切换和索尼机顶 M 模式保持。待机 Test2 仅改灯体，七份内嵌 X5 镜像与上一版一致。

**已知限制**　同一张的 B9 和 E5 都丢失时，仍可能沿用上一张功率。尚未证实这是现场忽明忽暗的原因。仅完成离线回放，未验证实体灯升级、真实无线丢包率、回电和实拍曝光。

[连续触发回放](checks/burst8.log) · [补偿对照](checks/control8.log) · [Test6 历史版本](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-v1.02-test6)

## Gr 操作与历史回放

- **快选闪光**　在带独立 M 格的 Gr 功率页，从屏幕左侧向右滑。起手区拓宽到左侧 40 像素，快速短滑和松手时才达到阈值的手势都能识别。点选可用组，空选时全部不闪。右侧向左滑退出快选。在 Gr 功率页从右缘向左滑仍进逐组变焦。
- **下拉菜单**　从顶部下拉，中间两行从手指按下开始就位，外层仍跟随手指移动。主控可点「预设」进入双列滚轮预设。原有联调、造型灯和设置入口保留。
- **Gr 主控 TTL 补偿**　横向慢拖可微调，快拖相同距离变化更大。每格 1/3 EV，范围 −3.0 至 +3.0 EV。调到端点后可以直接反拖。M 档沿用原操作。
- **模式刷新**　主控某组已经是 TTL、从灯仍是 M 时，调动该组补偿会定向重发 TTL 模式。仅在补偿值实际改变或组切到 TTL 时发送，忙时延后，等待快选恢复完成。不会给其他组广播模式。
- **补偿显示**　主控选「精准线性协议」，从灯选「自动跟随」。两端需支持E6 显示消息。旧版 iT32 可能只显示 TTL，或一直显示自己的补偿，即使实拍曝光已经改变。仅更新主控无法让旧版从灯解读新数值。神牛协议发射只刷新模式。
- **待机**　自动关机跟随灯体系统菜单，改档后重新计时，选「关」可关闭空闲关机。前台和深睡共用计时。接入 USB 时暂停，拔线后重计。

## 如何判断 TTL 是否工作

TEST 键试闪与相机实拍不同。普通版 iT32 在 TTL 试闪路径使用固定的计时值。比较曝光时请固定机位、灯距和机身曝光参数，用相机分别拍摄负补偿、零补偿和正补偿。不要通过 TEST 的亮度判断 TTL 补偿。

显示消息只负责让从灯显示主控补偿。原有 B9 和精准线性 E5 的曝光计算保持不变。离线回放中，主控 A 组调至 +3.0，配套 iT32 的数字和橙色条同步更新，原来保存的 −1.3 没有被写掉。下图来自历史版本的固件回放。

| 主控 | 支持 E6 的 iT32 从灯 |
|---|---|
| ![主控 +3.0](screens/Fast.png) | ![从灯 +3.0](screens/Match.png) |
| ![主控 +2.3](screens/Slow.png) | ![从灯 +2.3](screens/SlowMatch.png) |

[构建和协议说明](source/) · [触摸检查](checks/ui.log) · [两端回放](checks/paired.log) · [试闪和模拟测光](checks/meter.log) · [重建校验](checks/rebuild.log)

尚未验证真实射频收包、跨卡口曝光、长期稳定性和深睡首拍。模拟发包成功不代表从灯在现场一定收到。
