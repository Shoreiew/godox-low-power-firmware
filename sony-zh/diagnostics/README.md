# 英文 OFF 恢复版 · 2026 年 12 月 15 日

[本次发布](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/native-off-20261215) · [源码和固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/Source-Rebuild.zip) · [核验记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/native-off-20261215/native-off-static.json) · [最终哈希](../expected.json)

统一构建先在 `build/pre-off/` 复建[上版固件](pre_off.json)，再运行[恢复脚本](../native_off.py)。[静态检查](native_off_check.py)读取成品，核对 iT32 系列的 54 项保留翻译、X5 镜像和容器校验，以及 V100 五个卡口的 `OFF` 字面量、绘制调用与返回地址。原厂 X5 存档版逐字节一致。未新增模拟或实机测试。

## 此前的机顶待机与菜单滑动修复

[待机与滑动修复发布](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32r-standby-v100-swipe-20261215) · [统一源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/Source-Rebuild.zip) · [滑动修复前](pre_swipe.json) · [滑动修复后](pre_off.json)

- [iT32R 联动版待机 Test2](IT32R-X5-STANDBY.md) · [早期索尼 Test1 记录](IT32R-SONY-STANDBY.md) · [静态检查](it32r_standby_check.py)
- [V100 五口滑动 Test1](V100-MOUNT-SWIPE.md) · [索尼现场](V100S-SWIPE.md) · [S 口回放](v100s_swipe_replay.py) · [其他四口回放](v100_mount_replay.py)

iT32R Test2 已完成重建和静态检查，尚未做新版模拟。V100 有分卡口模拟记录，间隔短至 15 毫秒时仍可能漏掉一次抬手。两款均待实机验证。

## 历史版本与对照

[普通 iT32 从属组标修复](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-rx-badge-20261215) · [组标修复源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-rx-badge-20261215/Source-Rebuild.zip) · [组标验证](../README.md#从属组标)

[V100 五卡口切换结果](MOUNTS.md) · [原 AuxGuard 与 V100 下载](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v100-guards-20261215) · [日志](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v100-guards-20261215/Replay-Logs.zip) · [原发布源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v100-guards-20261215/Source-Rebuild.zip)

# 普通 iT32 V1.18 索尼 M 档辅助计时保护

2026 年 12 月 15 日 · AuxGuard · 离线验证

索尼机顶单灯 M 档还有一条辅助触发路径，旧版在补偿计时值为零时仍会启动计时。在模拟器中，SysTick 的 LOAD 为零，程序等不到结束标志，中断保持屏蔽，触发请求也没有清除。新版在这个调用点先检查计时值，遇到零就跳过当次输出，进入原有的清理流程，清除请求并恢复中断。**异常当次可能不闪。**

这条路径在触发后执行。iT32R 搭配索尼机身半按快门时的黑屏问题另行处理，不能用本次普通版的结果判断该问题是否解决。

## 已有回放记录

以 `multi-sony-zh-20261214` 的普通 iT32 为对照，模拟器设置辅助标志 `0x20000ACA/ACB`，并注入零采样。以下统计来自与发布文件哈希一致的历史回放，未进行实机刷写或实拍。

| 核对项目 | 旧版 | AuxGuard |
| --- | --- | --- |
| 两种时钟、两条辅助路径、七个功率码共 28 组零值输入 | 28 组均停在等待循环 | 28 组均跳过输出并完成清理 |
| 56 组正常输入，含异常后的下一次触发 | 记录计时与门控 | 56 组与旧版逐项相同 |
| 机身通信模拟与触发 | 记录 D0、B0、DMA 和触发 | 对照的 487 条记录与旧版相同 |
| 菜单操作 | 24 次模式切换、32 次触控改值、64 次触发 | 同一场景通过 |

模拟器替代了部分 ADC、时钟和外设响应。注入条件不代表实机出现频率，报文记录也无法验证实际总线时序、射频和曝光。

## 镜像改动

以下范围和计时数据对应原 AuxGuard 预发布版。当前构建器验证该版本的 SHA-256 后，再应用[普通版从属组标修复](../README.md#从属组标)，并在 `build/pre-off/it/it32.json` 中单独记录字形回调字段。

在 `0x080113F0` 调用点增加检查。相对旧版，改动范围仅为文件偏移 `0x53F0` 的 4 字节、`0x89340` 的 14 字节和 `0xE1000` 的 16 字节容器校验。七份 X5 附件镜像没有变化，保留原有机身回报、正常计时表、功率小数档、频闪和分页联调。增量源码为 `it32.S` 和 `it32_guard.py`，故障注入用例见 `auxiliary.py`。

## 源码与对照

先按[统一构建说明](../README.md)运行 `python3.11 -B sony-zh/rebuild.py`。构建器按 [parents.json](parents.json) 校验 `build/baseline/` 下的对照文件，再按 [expected.json](../expected.json) 校验最终结果。iT32R 联动版待机基线在 `build/baseline/it/iT32R/`，V100 滑动基线在 `build/role-guard/`。

- [普通版保护](it32.S) · [构建](it32_guard.py) · [辅助触发回放](auxiliary.py) · [相机状态模拟](camera.py)
- [五卡口切页保护](v100s.S) · [地址与构建](v100s_guard.py) · [连续报文回放](mount_race.py) · [索尼卡口切换回放](v100s_replay.py)
- [专项脚本](run.py)用于从基线单独导出普通 iT32 和 V100S RoleGuard 中间版本 至指定的新目录。附加 `--test` 会运行这两款的专项回放。其他四个卡口由统一入口构建，使用 `mount_race.py` 对照 `build/baseline/v100` 和 `build/role-guard`。旧版连续报文使用 `--burst`，新版使用 `--burst --candidate`。
