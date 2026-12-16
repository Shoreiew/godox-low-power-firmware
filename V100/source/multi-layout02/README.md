# V100 主控频闪 Layout02 · 五卡口

**V100 Multi UI R5 预发布** · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [界面对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [源码与固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/SHA256SUMS.txt)

[当前界面源码与构建步骤](https://github.com/ggssghatsys-beep/godox-low-power-firmware/tree/v100-multi-ui-r5-20261215/sony-zh/master-ui)　本次仅发布 `sony-zh/master-ui/output/v100/` 下的五份固件。共用构建流程同时生成 iT32 和 iT32R 开发样本，这两个型号仍请使用仓库下载页原有版本。

## 早期版本与构建基线

[统一重建步骤](../../../sony-zh/) · [测试报告](../../../sony-zh/diagnostics/V100-MOUNT-SWIPE.md) · [英文 OFF 版源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip) · [固件及使用说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/tree/native-off-20261215/V100)

统一入口先构建 Layout02，再按卡口应用 [RoleGuard](../../../sony-zh/diagnostics/v100s_guard.py)，再构建[索尼滑动修复](../../../sony-zh/diagnostics/v100s_swipe.py)和[其他四口滑动修复](../../../sony-zh/diagnostics/v100_mount_swipe.py)。最后由 [OFF 恢复脚本](../../../sony-zh/native_off.py) 将关闭组的「关」改回居中的灰色 `OFF`。仅运行本目录的 `build.py` 会生成旧基线。

五口使用各自的 RC9 RTC Standby Test1 镜像，输入哈希与地址表在 [mounts.json](mounts.json)。从仓库或源码包根目录运行 `python -B sony-zh/rebuild.py`，输出在 `sony-zh/build/v100/`。各卡口 BIN 的 SHA-256 见 [预期值](../../../sony-zh/expected.json)。

- [panel.c](panel.c) 绘制三行列表、双列次数和频率、焦距页和联调页，处理分组参数、原厂限制、菜单恢复与按组发送。只在主控频闪模式接管对应功能，保留原 Gr 预设。V100 维持原拨轮步进，未增加 iT32 系列的速度检测。
- [分页联调](../../../sony-zh/edit.h) 与 iT32 系列共用。组别格为 71 × 69 像素，调值页显示当前项目的相对变化，第二行区分「全部」和「选组」。[触控回放](link_steps_v.py)独立提供点击坐标，覆盖两个入口和不同范围的应用与复位。
- [build.py](build.py) 和 [hooks.S](hooks.S) 负责挂接、区域及输入检查。字体压缩后逐个解码对照，保留偏移 `0xb8000` 起的区域。中文子集在 [sc.h](sc.h)，许可见 [OFL](OFL-Noto-Sans-SC.txt)。
- [纯触屏验证](smoke.py) 在五个卡口上分别从顶栏和聚合菜单进入，检查不使用拨轮和 SET 时的四项调节、空选、单选、全调、拖动、应用、复位、清空和返回。
- [replay.py](replay.py) 通过 [vsim.py](vsim.py) 回放触控、拨轮、按键、跨页、频道与触发，按卡口生成记录。[cross.py](cross.py) 与普通版和 R 版互测 16 个地址，另测 200 mm 发送与接收映射。实机时序、射频丢包和灯头运动需现场确认。
