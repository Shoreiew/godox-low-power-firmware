# iT32 V1.18 Test3 · X5 联动版

仅适用于普通版 iT32。请勿将本固件刷入 iT32R。内嵌的七个 X5 镜像与 iT32R V1.02 Test5 联动版一致。未改菜单，保留原来的左缘快选、尼康选灯预闪和离机精准 TTL 修复。

## 主控与从灯

- 主控在 Gr 中改变某个远端组的 TTL 补偿时，先向该组重发 TTL 模式（B1 00）。即使从灯停在 M，也不用在主控上切一遍模式。没有改变数值的点击不会发包。
- 要同步显示，主控发射选「精准线性协议」，普通版从灯接收选「自动跟随」。E6 仅更新从灯屏幕上的补偿数字和橙条，不改本地补偿、测光能量或出光计时。Godox 发射仅刷新模式。两端都需要支持相应消息。
- 换组、频道、无线 ID、模式或在从灯本地改补偿后，远端显示退出。主控 TTL 慢拖约 16 像素一格，快拖约 8 像素一格，每格 1/3 EV。M 和 TTL 调节松手后保留橙条。
- 测试时把从灯 A 组设为 M，主控 A 组保留 TTL 并拖到 +3.0。检查从灯切回 TTL，数字和橙条同步。接着缓慢反拖，在从灯本地调整一次，再核对本地补偿。用实际快门比较曝光。

## 构建

需要 Python 3、Zig 0.16.0。把 IT32_ZIG 指向 zig 可执行文件。将 [普通版 Test2](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-x5n-ttl-rx-test2/iT32_V1.18.bin) 另存为本目录的 base.bin。也可把 [mounted-idle](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-mounted-idle/iT32_V1.18.bin) 放在本目录并命名为 mounted.bin，安装 keystone-engine 0.9.2，运行 python prepare.py 重建 Test2。

在此目录运行 python build.py，输出 iT32_V1.18.bin。安装 unicorn 2.1.4 和 Pillow，运行 python check.py 回放。不要加 -O。新增常驻状态占 48 字节，缩减 LVGL 堆后独立分配，保留起始地址 0x1000fa34 及之后的待机、相机和 TTL 状态。程序沿用 Test2 的固件大小、X5 区域和尾部元数据，仅重算应用容器 MD5。

## 验证范围

以尼康布局启动固件，回放主控真实触摸、LCD 渲染、A9 发送字节及接收端处理。A 组快拖到 +3.0，慢拖回 +2.3，发出的 B1 和 E6 与 R Test5 发射回放一致。从灯本地 −1.3 显示随主控变化，换频道恢复。M 和 TTL 松手前后橙色像素数相同。检查忙时延后、错组过滤、模式退出、本地调整及左缘快选。回放替代了硬件外设，未验证实机开机、空中收发、附件升级、实拍光量或全卡口兼容性。
