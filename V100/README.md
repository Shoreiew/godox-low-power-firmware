# V100 RC9 五卡口休眠计时修正测试版 1（预发布）

本版包含装机主控切换、选灯、短按主页键、滑动和快门亮屏调整。S、F、O 另修正休眠时外部中断可能加快自动关机计时的问题。C、N 与 Wake-Swipe Test1 相同，已刷该测试版的 C、N 无需重复刷写。

五口均已通过固件仿真，尚未实机验证。索尼口在模拟有效输入下可恢复背光。唤醒与时钟事件同时到达时，首次唤醒仍可能被忽略。实际半按快门唤醒和首拍请装机复测。

按灯体卡口下载，勿跨卡口刷写。请先记录重要设置和预设，保留原固件。设备版本号沿用原厂编号，请核对 SHA-256。

[五口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-rc9-rtc-standby-test1/V100-RC9-RTC-Standby-Test1.zip) · [独立附件](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-rc9-rtc-standby-test1) · [SHA-256](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-rc9-rtc-standby-test1/SHA256SUMS.txt) · [源码与验证](source/rc9-rtc-standby-test1/)

| 卡口 | 固件下载 | SHA-256 |
| --- | --- | --- |
| C · Canon | [V100C_V1.11.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100C_V1.11.bin) | `5f6ee1fb09aed68c7b561f88d109a9414e0594d0796b4c5a40f7107a374eb36c` |
| N · Nikon | [V100N_V1.05.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100N_V1.05.bin) | `9500d136b2b34f0fe721605006f469d5668abe80d6e92becba6ffd735c3562de` |
| S · Sony | [V100S_V1.06.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100S_V1.06.bin) | `7c84b1a1ae490a5dd8d65e96886b4df10645c4620f01ffe7451df9886885527a` |
| F · Fujifilm | [V100F_V1.03.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100F_V1.03.bin) | `b989ea5c1cabcc2e9efb1ae717883d8289e68af476348f7ad38270254ec92018` |
| O · OM SYSTEM／Panasonic | [V100O_V1.04.bin](https://raw.githubusercontent.com/ggssghatsys-beep/godox-low-power-firmware/main/V100/V100O_V1.04.bin) | `297992a16f56e28c121ca613b051e563816ea8f742e8685906b9b2f44164bf25` |

## 主控操作

主界面短按开机键打开聚合菜单，普通子页短按回当前模式主页。主控也可从左缘右滑打开聚合菜单。从焦距、联调、造型灯、设置等子页短按实体开机键返回主控。点主控左下角变焦按钮直接进入分组焦距控制，也可以从主控右边缘左滑进入、再右滑返回。五个卡口的 AUTO 已统一为居中的大号粗体。

上一版导航预览五口均完成固件指令仿真和原生 LCD 回放，覆盖连续滑动、实体按键返回、输入解锁和回主控后的再操作。N 口以 10 或 17 ms 节拍回放时，从确认右滑到聚合菜单稳定由 250–306 ms 降至 40–68 ms。实机触感、射频与电池电流待复测。[各卡口性能与验证范围](experimental/rc9-navigation-preview/)

## 无线 TTL

主控与从灯设为相同频道和无线 ID，从灯选择主控已启用的 TTL 组。使用扩展无线 TTL 时，主控选「精准线性协议」（TTL TX Linear），从灯选「TTL 接收 Auto」。主控默认使用「Godox协议」（Godox）发送原厂格式。S 口保留 M256-test1 半按快门改动。[TTL 历史源码与收发验证](source/ttl/)

## 历史版本

原 RC9 阶段候选、RC2 联测固件均保留各自的版本号、哈希和验证记录。[原 RC9 阶段候选](experimental/rc9-preview/) · [RC2 五口联测](experimental/five-mount-rc2/)

### RC2 联测记录

RC2 在机顶、主控和从属模式下回放了下拉菜单的造型灯按钮操作，修复了按钮右上角的两条白线。该版使用 P1–P8 预设操作页，下拉可进入当前角色的原厂快捷面板。

五口的机顶 TTL 功率换算，以及主控与从属的普通同步、高速同步（HSS），在该阶段完成了固件指令仿真，涵盖 V100 互配、与 iT32 双向配对及旧格式功率回退。定向 TTL 能量接收覆盖原生 A–E 组，扩展手动组另计。实机射频、曝光量、预闪测光及后帘时序待联测。[RC2 功能与验证范围](experimental/five-mount-rc2/) · [TTL 源码和用例](source/ttl/)

### 索尼 M256-test1 半按快门测试版

针对机顶单灯 M 档设为 1/512 或 1/1024 时半按快门导致相机卡死的反馈，此版将发往热靴的手动功率限制在 1/256。灯体保留所选功率，并在收到 1/256 回传时继续使用该档位。已通过固件仿真，半按快门待实机验证。这一改动沿用至本次 S 口导航预览。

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
