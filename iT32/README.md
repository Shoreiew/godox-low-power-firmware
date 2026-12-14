# iT32 V1.18 Test5 · X5 联动版

[下载普通版 BIN](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-x5-ttl-test5/iT32_V1.18.bin) · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5-ttl-test5) · [中文手册](iT32-使用说明.html) · [源码、重建与回放](source/x5-ttl-test5/) · [校验](SHA256SUMS.txt)

仅适用于普通版 iT32。[iT32R 请在此下载](../iT32R/)。两款灯的固件不可互刷。

修复索尼、OM／松下、富士、徕卡离机精准线性协议接收时误用佳能解码的问题。主控使用精准线性协议、从灯使用自动跟随并收到有效补偿同步帧时，暂时停用从灯本地补偿，退出跟随后恢复原值。未收到同步帧且未处于跟随状态时，本地补偿仍生效。

仅完成离线回放，尚未实机验证。六种卡口的普通同步计数和高速同步首个 PWM 样本已与 Godox 协议对照。丢失原始功率帧时只能近似还原，富士普通同步样本从 48 还原为 49。

索尼 X5 S 机顶单灯模式下，双击中央数字或在灯上选择 TTL/M 后，灯体优先保留所选模式，避免半按快门时被相反模式的回报覆盖。机身菜单主动改动 TTL/M 也可能不会同步到灯体，请在灯上切换。原有双击手势不变。已通过模拟报文和界面回放，尚未完成 A7M5 实机验证。

主控 Gr 调节 TTL 补偿会向该组重发 TTL 模式。要同步补偿显示，请在主控选择「精准线性协议」，从灯选择「自动跟随」。从灯显示主控补偿和橙条，跟随期间暂停叠加本地补偿。Godox 协议只刷新模式。

本版采用与 iT32R Test5 联动版相同的 X5 镜像，保留普通版的菜单、左缘快选、尼康预闪和离机 TTL 修复。已完成离线回放，未完成实机验证。

[上一版 Test4](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5s-mode-test4)
