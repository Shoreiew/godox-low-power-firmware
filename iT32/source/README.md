# iT32 固件源码

[返回 iT32 下载页](../) · [Multi 顶栏 Step 字体处理](../../sony-zh/master-ui/ui.c) · [构建脚本](../../sony-zh/master-ui/build_master.py)

**iT32、iT32R X5 联动版 · Multi 顶栏 Step 与菜单焦点**　[预发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-multi-step-20261216) · [菜单截图](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Preview.html) · [可重建源码](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-multi-step-20261216/SHA256SUMS.txt)

[下拉菜单绘制与输入](../../sony-zh/master-ui/live.c) · [专项回放](../../sony-zh/master-ui/test_drawer.py) · [重建方法](../../sony-zh/master-ui/)

## 早期版本

[英文 OFF 恢复版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215) · [恢复脚本](../../sony-zh/native_off.py) · [静态核验](../../sony-zh/diagnostics/native_off_check.py) · [本版源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip)

**普通 iT32 V1.18 · 从属组标修复**

[组标字形修复](../../sony-zh/rx_badge.py) · [TTL 和 M 选组回放](../../sony-zh/rx_badge_test.py) · [逐像素对照说明](../../sony-zh/#从属组标) · [组标修复发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-rx-badge-20261215)

[索尼 M 档零计时保护](../../sony-zh/diagnostics/it32.S) · [构建与镜像校验](../../sony-zh/diagnostics/it32_guard.py) · [故障注入](../../sony-zh/diagnostics/auxiliary.py)

[当前固件与操作说明](../) · [源码和重建](../../sony-zh/) · [辅助计时验证报告](../../sony-zh/diagnostics/README.md) · [当前校验值](../SHA256SUMS.txt)

[Test7 基线](../../sony-zh/Test7/source/) · [频闪与拨轮](../../sony-zh/live.c) · [中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/iT32-Manual.html)

[全部和选组的应用与复位](../../sony-zh/edit.h) · [各机型界面](../../screens/)

从仓库根目录安装 `sony-zh/requirements.txt`，运行 `python -B sony-zh/rebuild.py`。本次使用固定输入重建，未进行实体灯刷写。

## 历史源码

[Test7 基线](../../sony-zh/Test7/source/) · [Test5 离机 TTL](x5-ttl-test5/) · [Test4 索尼机顶模式](x5s-mode-test4/) · [Test3 Gr 联动](x5-gr-test3/) · [主控空闲优化](mounted-idle/)

此前构建依次叠加[模式切换修正](role-cycle/)、[半按快门与低功率保护](halfshutter-wake/)、[TTL 发射选项改名](ttl-godox/)、[待机唤醒修正](standby-fix/)、[充电与光控待机修正](charge-standby/)以及[界面、空闲调度与 X5 节电优化](mounted-idle/)。

历史构建与源码保存在[预设与群拍](preset-page/)、[双向 TTL](ttl-duplex/)、[联调](link/)和[逐组变焦](zoom/)目录。循环拨轮构建器可用于从原厂固件重建基线。
