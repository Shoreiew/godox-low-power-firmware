# iT32R V1.02 全卡口机顶待机修复 · Test2 预发布

2026 年 12 月 15 日　仅适用于含 X5 联动的 iT32R。压缩包中只有一个升级文件 `firmware/iT32R_V1.02.bin`，六种卡口通用。文件名和灯体版本号与上一版相同，本版 SHA-256 以 `bbc455c9df38` 开头。

[下载六卡口联动包及记录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-standby-v100-swipe-20261215/iT32R-X5-Standby-20261215-Test2.zip) · [上一版固件](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32r-v1.02-x5s-m256-20261215/iT32R_V1.02.bin)

## 预期表现

| 使用场景 | 屏幕和绿色就绪灯 |
| --- | --- |
| 机顶单灯或无线主控进入待机，机身发来空闲通信 | 屏幕与背光保持关闭。回电完成时，绿灯保持熄灭 |
| 已识别 X5 连接，单灯或主控在待机中定时检查 | 取消这次绿灯短闪，保留机顶信号采样和自动关机计时 |
| 半按快门触发测光，或通过按键、有效触摸唤醒 | 沿用原有亮屏与回电就绪提示 |
| X5 已脱离，或处于无线从属模式 | 保留原有待机定时指示 |

适用卡口包括索尼 S、佳能 C、尼康 N、富士 F、OM／松下 O 和徕卡 L。是否连接 X5 以灯体读到的附件连接标志为准。这个标志无法单独区分 X5 已接上灯体但尚未装到相机的情况。

## 本次改动

上一版恢复显示时先点亮屏幕，随后才处理机身是否在测光。索尼 Test1 限定卡口，保留了定时短闪。Test2 在上一版基础上重新构建，三处改动都在灯体端。

- `0x0802F09E` 检查待机探测状态。未获得本地唤醒授权且正在暗屏探测时，调用原有关屏函数。正常唤醒仍调用原有亮屏函数。
- `0x0801879C` 在暗屏探测期间阻止回电就绪灯点亮，包括探测计数归零后、重新进入深睡之前的最后一个计时周期。
- `0x0802EFA8` 仅在 X5 连接标志等于 1、单灯或主控模式下，将定时点亮改为熄灭。保留采样循环以及 `0x0802EFFA` 的关灯调用。

本版没有改动机身通信、同步、触发、回电控制、闪光功率、频闪联调或自动关机逻辑。索尼 M 档向机身报告的功率仍以 1/256 为下限。七份内嵌 X5 镜像均与基线一致，包含佳能的两个镜像。

## 验证范围

**Test2 完成了编译、重建和静态检查，尚未运行新一轮模拟或实机验证。** 本轮共记录 14 次 V100 与 6 次 iT32R 模拟，其中 iT32R 有一次因模拟器映射错误中止。压缩包 `evidence/history/` 中的日志仅记录上一版和索尼 Test1。定时绿灯和其他卡口待机效果仍需实机确认。

- `evidence/verification.json` 记录 Test2 的三处跳转、完整新增指令、内存地址、七份 X5 镜像哈希和容器校验。三个跳转各 4 字节，使用 70 字节原空白区并更新 16 字节校验。与上一版相比实际变化 96 字节。原构建清单中 138 处修改范围均未被覆盖。
- `it32r_standby_frames.json` 摘录了 13 组非索尼和 1 组索尼历史通信。检查了空闲与测光状态位、报文长度和校验。非索尼记录来自与本版对应附件哈希相同的镜像。第二个佳能镜像另核对了构造状态报文的 388 字节代码。索尼记录是 Test1 曾用的输入，采集时间早于索尼 M 档保护改动。
- 真实机身的轮询间隔和触摸、同步、测光同时发生时的时序尚未验证。若实机还有闪烁，区分固定间隔的短闪与跟随机身操作的亮灭，有助于定位剩余触发条件。

## 复建与静态检查

从仓库或统一源码包根目录运行 `python3.11 -B sony-zh/rebuild.py` 会自动生成基线并检查 Test2。静态检查结果保存在 `sony-zh/build/it/checks/standby-static.json`。

单独复建时，基线取自仓库提交 `2ccb0d9c6e82b6575dadc3246a8540f0a84a5fb3` 的 `iT32R/iT32R_V1.02.bin`。从六卡口联动包的 `source/` 目录执行下列命令，将 `BASELINE` 指向该文件。使用 Python 3.11、Zig 0.16.0 和 Capstone 5。可通过 `IT32_ZIG` 指定 Zig 可执行文件。两条命令均不会启动模拟器。

```sh
python3.11 -B sony-zh/diagnostics/it32r_standby.py "$BASELINE" build/standby
python3.11 -B sony-zh/diagnostics/it32r_standby_check.py "$BASELINE" build/standby/iT32R_V1.02.bin ../evidence/linked-parent.json
```

`it32r_standby_replay.py` 提供后续单场景模拟入口，可选 `--mount C/N/S/O/F/L` 中的一个卡口。`idle`、`meter`、`master`、`key` 处理待机与正常唤醒。`pulse`、`pulse-master`、`pulse-detached`、`pulse-receiver` 单独检查定时指示调用。每次执行都会启动一次模拟。

| 文件 | SHA-256 |
| --- | --- |
| 上一版基线 | `7a9680d971b93fbbbd726d487231667593e387b9cf028950a913819cfb1b1f10` |
| Test2 | `bbc455c9df38cd24344be5a06f84e008d32c3ecece466f573ed99b52f0004e7a` |
