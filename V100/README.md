# V100 五卡口 · Multi UI R5

## **禁止一切商业性行为，包括但不限于收费分发、收费安装或代刷、捆绑销售、付费下载，以及利用本项目固件、源码或其修改版本提供任何收费服务或牟利。**

## 12 月 15 日 · 五卡口固件下载

请按灯体卡口选择对应的 Multi UI R5 固件。[返回全部机型](../README.md#最新固件下载)

| 灯体与卡口 | 直接下载 BIN | 分卡口包 |
| --- | --- | --- |
| [V100S · 索尼](../screens/V100S/) | [V100S_V1.06.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100S_V1.06.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100S-V1.06-Multi-UI-R5.zip) |
| [V100C · 佳能](../screens/V100C/) | [V100C_V1.11.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100C_V1.11.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100C-V1.11-Multi-UI-R5.zip) |
| [V100F · 富士](../screens/V100F/) | [V100F_V1.03.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100F_V1.03.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100F-V1.03-Multi-UI-R5.zip) |
| [V100N · 尼康](../screens/V100N/) | [V100N_V1.05.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100N_V1.05.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100N-V1.05-Multi-UI-R5.zip) |
| [V100O · OM SYSTEM／松下](../screens/V100O/) | [V100O_V1.04.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100O_V1.04.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100O-V1.04-Multi-UI-R5.zip) |

**V100 Multi UI R5 预发布** · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [界面对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [源码与固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/SHA256SUMS.txt)

V100 五卡口更新 Multi 主控、机顶和从属功率显示。分母与 OFF 独立居中，微调值显示在右侧。底栏 AUTO 加粗，字高增至 30 像素。联调保留上下边距，使用 36 像素中文字体。

本次仅发布 V100S、C、F、N、O。五份固件已通过静态校验，独立重建结果逐字节一致。R5 未追加模拟或实机测试。预览为静态绘图，实际闪光输出、无线联动及机身兼容性仍需实机验证。

**2026 年 12 月 15 日预发布 · 保留滑动 Test1**　S、C、F、O 口在主控滑回菜单时，等页面切换完成再恢复选灯或预设，避免新旧页面同时占用绘图内存。N 口未复现同一死循环，沿用原来的返回流程。五个卡口都处理了按住屏幕切页后，松手误点新页面的问题。

保留上一版的机顶与主控切换保护、频闪分页联调和原拨轮步进。设备版本号沿用原编号，请按灯体卡口选包并核对校验值。升级前请备好原固件，记录常用设置和预设。

[五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [历史版 RC9 休眠计时修正测试版 1](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-rc9-rtc-standby-test1) · [五口源码](../sony-zh/master-ui/)

[发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [界面图集](../screens/) · [离线图集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [五口滑动验证](../sony-zh/diagnostics/V100-MOUNT-SWIPE.md) · [索尼详细记录](../sony-zh/diagnostics/V100S-SWIPE.md) · [源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [重建说明](../sony-zh/master-ui/) · [固件校验](SHA256SUMS.txt)

> 此前滑动修复版的模拟中，S、F、O 在常规条件下复现卡死，C 在额外占用 1,152 字节内存后复现。修复版完成对应的加压回放。两次手势仅隔 15 毫秒时仍可能漏掉抬手，松手后再滑一次可恢复。尚未实测机身、从灯和射频。

切页期间可能忽略新的请求。若动画结束后停在菜单，可直接点开选灯或预设。唤醒与时钟事件同时到达时仍可能漏掉首次唤醒。[上一版 RoleGuard](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v100-guards-20261215) · [切页保护记录](../sony-zh/diagnostics/MOUNTS.md)

## 在主控频闪页调节

主控点当前组号切换 OFF，横滑功率区进行相对调节。点左下角进入 Gr 共用焦距页。机顶和从属 Multi 支持 0.1 EV 微调。

联调时，先勾选组别再点底部「功率」。顶部 ALL 调整所有开启组，「选组」仅调整勾选组。点三角返回选组，点中央数值选择功率、次数、频率或焦距。横滑读数或点加减号调节。「应用」确认当前范围，左侧复位图标撤销两个范围尚未应用的改动。

以下为 S 口字库静态样张，省略系统状态图标。

| 主控 | 联调 |
| --- | --- |
| ![主控](../screens/V100-Multi-R5/V100-Master.png) | ![联调](../screens/V100-Multi-R5/V100-Link.png) |

| 选组 | 参数 |
| --- | --- |
| ![选组](../screens/V100-Multi-R5/V100-Pick.png) | ![参数](../screens/V100-Multi-R5/V100-Param.png) |

- **次数上限**　频率或功率变化时，次数可能按原厂限制自动下调。低于 1/128 的功率沿用 1/128 行限制。
- **保留范围**　频闪参数可跨菜单和 Gr 往返保留到关机。频闪下「预设」「群拍」置灰，未新增频闪掉电保存。Gr 仍可用原有预设和群拍。

## Gr 主控操作

主界面短按开机键打开聚合菜单，普通子页短按回当前模式主页。主控也可从左缘右滑打开聚合菜单。从焦距、联调、造型灯、设置等子页短按实体开机键返回主控。点主控左下角变焦按钮直接进入分组焦距控制，也可以从主控右边缘左滑进入、再右滑返回。五个卡口的 AUTO 已统一为居中的大号粗体。

历史导航预览五口均完成固件指令仿真和原生 LCD 回放，覆盖连续滑动、实体按键返回、输入解锁和回主控后的再操作。N 口以 10 或 17 ms 节拍回放时，从确认右滑到聚合菜单稳定由 250–306 ms 降至 40–68 ms。实机触感、射频与电池电流待复测。[各卡口性能与验证范围](experimental/rc9-navigation-preview/)

## 无线 TTL

主控与从灯设为相同频道和无线 ID，从灯选择主控已启用的 TTL 组。使用扩展无线 TTL 时，主控选「精准线性协议」（TTL TX Linear），从灯选「TTL 接收 Auto」。主控默认使用「Godox协议」（Godox）发送原厂格式。S 口保留 M256-test1 半按快门改动。[TTL 历史源码与收发验证](source/ttl/)

## 历史版本

原 RC9 阶段候选、RC2 联测固件均保留各自的版本号、哈希和验证记录。[原 RC9 阶段候选](experimental/rc9-preview/) · [RC2 五口联测](experimental/five-mount-rc2/)

### RC2 联测记录

RC2 在机顶、主控和从属模式下回放了下拉菜单的造型灯按钮操作，修复了按钮右上角的两条白线。该版使用 P1–P8 预设操作页，下拉可进入当前角色的原厂快捷面板。

五口的机顶 TTL 功率换算，以及主控与从属的普通同步、高速同步（HSS），在该阶段完成了固件指令仿真，涵盖 V100 互配、与 iT32 双向配对及旧格式功率回退。定向 TTL 能量接收覆盖原生 A–E 组，扩展手动组另计。实机射频、曝光量、预闪测光及后帘时序待联测。[RC2 功能与验证范围](experimental/five-mount-rc2/) · [TTL 源码和用例](source/ttl/)

### 索尼 M256-test1 半按快门测试版

针对机顶单灯 M 档设为 1/512 或 1/1024 时半按快门导致相机卡死的反馈，此版将发往热靴的手动功率限制在 1/256。灯体保留所选功率，并在收到 1/256 回传时继续使用该档位。已通过固件仿真，半按快门待实机验证。这一改动已用于 S 口导航预览。

## 历史版本 · R5 补丁复用测试版 10

机顶和从属模式使用原厂快捷菜单。点 Sender 按原厂流程直接进入 Gr 功率页。进入主控后再打开快捷菜单，可使用群拍和底行的 P1–P8、Go、Save、Del、Clear。关闭主控快捷菜单回到 Gr 功率页。点 Wi-Off 或 Receiver 回到对应模式的功率页，Menu 与 Wireless 保留原入口。

短按或长按 Clear 后松手，关闭所有当前分组并重置功率和补偿，同时取消待确认的覆盖保存。按住不放时不会反复执行。无线关闭由主控的周期更新发送，已存预设继续可以用 Go 恢复。Save 保存，长按 Del 删除。Flash 预设格式沿用上一版。

五个卡口在仿真中都通过了长按和短按 Clear、保留并恢复已保存预设、长按 Del 和主控自动跳页的检查。

本版将保存和删除的 Flash 写入收尾与回滚合并，统一预设按钮事件表，并让接收端徽标与组别网格共用字符映射。各卡口节省 68 字节，C 口剩 312 字节，N、S、F、O 的测试版 10 基线各剩 244 字节。模拟 Flash 覆盖保存和删除写入失败时，均能恢复上一份存档。接收端字形数据与测试版 9 一致。此版尚未实机刷写验证。

### 富士卡口回放防跳档测试 4

机顶单灯 M 档从照片回放返回拍摄时，固件通过热靴 B7 暂停指令或 B0 控制有效标志的下降沿识别暂停。在 1/256 至 1/512 之间的低功率档（含 1/512），首条可写指令回报灯体当前功率或要求设为 1/256 时，会启动 1.2 秒保护。期间的同值回报和 1/256 回写都保留灯体设定。窗口从首条符合条件的指令开始计时，其他有效调档可提前结束保护。低于 1/512 至 1/1024 的扩展档由灯体控制，机身回写会保留本地档位。

仿真已逐一验证低于 1/256 的 20 个内部功率码，包括两种暂停信号、同值回报后紧接 1/256 回写、灯体功率与闪光定时，以及保护到期。实机可用 0.3 EV 步长在 1/256 和 1/512 之间的两个中间档、1/512 和 1/1024 复测。从回放返回拍摄时松开快门，观察刚返回和两秒后的灯体读数。实际机身的回放序列待确认。

### 索尼卡口热靴功率兼容测试

机顶单灯 M 档低于 1/512 时，灯体仍按本地档位工作，索尼辅助芯片收到的功率回报限制为 1/512。在这段低功率范围内，收到同值的 1/512 回写会保留本地档位，其他有效功率仍按原路径处理。若要明确调到 1/512，可在灯体上直接选。改动涉及机顶单灯 M 档的状态回报和回写，索尼辅助芯片固件沿用原厂镜像。

α9 III 和 α7C II 请先在机顶 M 档调过 1/512 到 1/1024，分别观察调档时、半按快门时和拍摄时的反应。全部 101 个 M 功率码已通过离线状态回报和定时回归，机顶卡死是否消除待实机确认。

[对应源码和构建说明](source/)
