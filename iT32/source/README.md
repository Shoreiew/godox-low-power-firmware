# iT32 固件源码

**普通版 V1.18 · Test7 + 中文菜单、频闪分页联调和拨轮速度检测**

[当前固件与操作说明](../) · [源码和重建](../../sony-zh/) · [独立源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/Source-Rebuild.zip) · [验证报告](../../sony-zh/REPORT.md) · [当前校验值](../SHA256SUMS.txt)

[Test7 基线](../../sony-zh/Test7/source/) · [频闪与拨轮](../../sony-zh/live.c) · [中文手册](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-sony-zh-20261214/iT32-Manual.html)

[全部和选组的应用与复位](../../sony-zh/edit.h) · [各机型界面](../../screens/)

从仓库根目录安装 `sony-zh/requirements.txt`，运行 `python -B sony-zh/rebuild.py --test`。本次使用固定输入重建，未进行实体灯刷写。

## 历史源码

[Test7 基线](../../sony-zh/Test7/source/) · [Test5 离机 TTL](x5-ttl-test5/) · [Test4 索尼机顶模式](x5s-mode-test4/) · [Test3 Gr 联动](x5-gr-test3/) · [主控空闲优化](mounted-idle/)

此前构建依次叠加[模式切换修正](role-cycle/)、[半按快门与低功率保护](halfshutter-wake/)、[TTL 发射选项改名](ttl-godox/)、[待机唤醒修正](standby-fix/)、[充电与光控待机修正](charge-standby/)以及[界面、空闲调度与 X5 节电优化](mounted-idle/)。

历史构建与源码保存在[预设与群拍](preset-page/)、[双向 TTL](ttl-duplex/)、[联调](link/)和[逐组变焦](zoom/)目录。循环拨轮构建器可用于从原厂固件重建基线。
