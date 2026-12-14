# iT32 V1.18 Test4 · X5 S

索尼 X5 S 机顶单灯模式下，双击中央数字或在灯上选择 TTL/M 后，灯体优先保留所选模式，避免半按快门时被相反模式的回报覆盖。机身菜单主动改动 TTL/M 也可能不会同步到灯体，请在灯上切换。原有双击手势不变。已通过模拟报文和界面回放，尚未完成 A7M5 实机验证。

[下载 Test3 基线](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-x5-gr-test3/iT32_V1.18.bin)

iT32 V1.18 X5 S 机顶模式保持 Test4（普通版，未实机验证）
仅适用普通版 iT32 灯体，不可刷入 iT32R、V100 或单独的 X5 S。基线为 Test3 X5 联动版，保留内嵌附件镜像和原菜单。
针对索尼 A7M5 反馈。机顶单灯 TTL 与 M 由灯体优先选择。忽略相反模式的热靴 B0 回写及对应的异模式功率或补偿数据。机身菜单主动切换这两个模式时也可能无法带动灯体，请在灯上切换。相同模式的数据继续按原逻辑处理。未修改手势识别、同步位、闪光计时和附件代码。
实测建议：双击屏幕中央大数字，确认 TTL 变为 M。选 1/64 后半按、松开、再拍一张，核对 M 和功率。菜单切 M 后重复。双击切回 TTL，检查测光、实拍曝光和同步。若异常，回退 Test3。
基线和回退 https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5-gr-test3
重建：Python 3、keystone-engine 0.9.2、unicorn 2.1.4 和 Pillow。把 Test3 放在此目录另存为 base.bin。运行 python build_sony.py base.bin iT32_V1.18.bin 和 python -B check.py。
审计：挂接 X5 S 的单灯 B0 处理在 0x0801cf82 和 0x0801d24c 分支，补丁分别位于 0x08091338 与 0x080913b8。回放使用模拟的 X5 S 状态，由附件原始序列化代码生成 B0，注入灯体已解包的缓存。已对照 Test3，检查模式、功率、同步位、LCD 画面及主控和尼康对照。不包含 A7M5 实机抓包、实际快门、物理出光或完整电气链路。单独的触摸不响应未复现。
