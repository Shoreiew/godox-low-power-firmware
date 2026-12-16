# V100 固件源码

[返回 V100 五卡口下载页](../) · [R5 界面绘制](../../sony-zh/master-ui/panel.c)

**V100 Multi UI R5 预发布** · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [界面对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [源码与固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/SHA256SUMS.txt)

[当前界面源码与构建步骤](https://github.com/ggssghatsys-beep/godox-low-power-firmware/tree/v100-multi-ui-r5-20261215/sony-zh/master-ui)　本次仅发布 `sony-zh/master-ui/output/v100/` 下的五份固件。共用构建流程同时生成 iT32 和 iT32R 开发样本，这两个型号仍请使用仓库下载页原有版本。

## 早期版本与构建基线

[英文 OFF 恢复版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215) · [恢复脚本](../../sony-zh/native_off.py) · [静态核验](../../sony-zh/diagnostics/native_off_check.py) · [本版源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip)

**V100 五卡口 · Layout02、RoleGuard 与滑动 Test1**

[滑动处理](../../sony-zh/diagnostics/v100s_swipe.S) · [索尼构建](../../sony-zh/diagnostics/v100s_swipe.py) · [其他四口构建](../../sony-zh/diagnostics/v100_mount_swipe.py) · [各卡口验证](../../sony-zh/diagnostics/V100-MOUNT-SWIPE.md)

[机顶与主控切页保护](../../sony-zh/diagnostics/v100s.S) · [五卡口构建映射](../../sony-zh/diagnostics/v100s_guard.py) · [切换回放](../../sony-zh/diagnostics/mount_race.py)

[当前固件与操作说明](../) · [源码和重建](../../sony-zh/) · [验证报告](../../sony-zh/diagnostics/V100-MOUNT-SWIPE.md) · [当前校验值](../SHA256SUMS.txt)

[五口界面与协议](multi-layout02/) · [混合操作回放](multi-layout02/replay.py) · [跨机收发](multi-layout02/cross.py)

[全部和选组的应用与复位](../../sony-zh/edit.h) · [各机型界面](../../screens/)

从仓库根目录安装 `sony-zh/requirements.txt`，运行 `python -B sony-zh/rebuild.py`。本次使用固定输入重建，未进行实体灯刷写。

## 历史源码

[RC9 休眠修正版](rc9-rtc-standby-test1/) · [RC9 菜单修正](rc9-menu-fix/) · [RC9 导航预览](rc9-navigation-preview/)


原 RC9 阶段候选有独立的构建输入与成品校验值。[原 RC9 阶段候选源码与复建](rc9-preview/)

### R5 测试版 10

以下脚本用于重建历史 R5 测试版 10。选择与灯体卡口一致的原厂 ZIP 或解压后的 BIN。历史 F 口和 S 口测试另含下面对应的热靴补丁。[神牛 V100 支持页](https://www.godox.com/product-b/Flash/V100.html)

使用 Python 3.12，从仓库根目录运行以下命令。示例构建 N 口，其他卡口可将 mount 参数改为 C、F、O 或 S，并换用该口的原厂文件。

```sh
python -m pip install -r V100/source/requirements.txt
python V100/source/build_test10.py --mount N --input /path/to/Godox_Firmware_V100N_V1.05.zip --output /path/to/V100N_V1.05.bin
```

输出路径应指向一个新文件。构建器会校验原厂镜像的 SHA-256、启动前缀、补丁区后的数据，以及输出是否与测试版 10 基线一致。

### 构建 F 口回放防跳档测试版

```sh
python V100/source/build_test10.py --mount F --input /path/to/Godox_Firmware_V100F_V1.03.zip --output /path/to/V100F-R5-test10-base.bin
python V100/source/build_v100f_playback.py /path/to/V100F-R5-test10-base.bin /path/to/V100F_V1.03.bin
```

第二步校验 V100F 测试版 10 的完整镜像哈希，再写入富士热靴的单灯 M 档补丁。

离线验证另需 Unicorn 2.1.4。

```sh
python -m pip install unicorn==2.1.4
python V100/source/verify_v100f_playback.py /path/to/V100F-R5-test10-base.bin /path/to/V100F_V1.03.bin
```

### 构建 S 口热靴功率兼容测试版

```sh
python V100/source/build_test10.py --mount S --input /path/to/Godox_Firmware_V100S_V1.06.zip --output /path/to/V100S-R5-test10-base.bin
python V100/source/build_v100s_hotshoe.py /path/to/V100S-R5-test10-base.bin /path/to/V100S_V1.06.bin
python V100/source/verify_v100s_hotshoe.py /path/to/V100S-R5-test10-base.bin /path/to/V100S_V1.06.bin
```

验证器需要上节的 Unicorn 依赖。
