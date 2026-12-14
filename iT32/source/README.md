# iT32 V1.18 改版固件源码

当前下载为 [Test4 X5 联动版](x5s-mode-test4/)，修复索尼机顶模式回写。

前一版为 [Test3 X5 联动版](x5-gr-test3/)，包含选灯预闪、尼康离机 TTL 和本次 Gr 联动补丁。[BIN](../iT32_V1.18.bin) · [校验](../SHA256SUMS.txt) · [中文手册](../iT32-使用说明.html)

此前的 mounted-idle 版优化主控、从属与插 X5 机顶的空闲开销，并保留 USB 充电与 S1/S2 待机保护。[固件](../iT32_V1.18.bin) · [SHA-256](../SHA256SUMS.txt) · [中文手册](../iT32-使用说明.html) · [完整重建步骤](mounted-idle/)

此前构建依次叠加[模式切换修正](role-cycle/)、[半按快门与低功率保护](halfshutter-wake/)、[TTL 发射选项改名](ttl-godox/)、[待机唤醒修正](standby-fix/)、[充电与光控待机修正](charge-standby/)以及[界面、空闲调度与 X5 节电优化](mounted-idle/)。

历史构建与源码保存在[预设与群拍](preset-page/)、[双向 TTL](ttl-duplex/)、[联调](link/)和[逐组变焦](zoom/)目录。循环拨轮构建器可用于从原厂固件重建基线。
