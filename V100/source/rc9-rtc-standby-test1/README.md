# V100 RC9 五卡口休眠计时修正测试版 1

本版包含装机主控切换、选灯、短按主页键、滑动和快门亮屏调整。S、F、O 另修正休眠时外部中断可能加快自动关机计时的问题。C、N 与 Wake-Swipe Test1 相同，已刷该测试版的 C、N 无需重复刷写。

五口均已通过固件仿真，尚未实机验证。索尼口在模拟有效输入下可恢复背光。唤醒与时钟事件同时到达时，首次唤醒仍可能被忽略。实际半按快门唤醒和首拍请装机复测。

按灯体卡口下载，勿跨卡口刷写。请先记录重要设置和预设，保留原固件。设备版本号沿用原厂编号，请核对 SHA-256。

## 从上一公开版本重建

使用 Python 3.12 并安装 unicorn 2.1.4、capstone 5.0.9、keystone-engine 0.9.2。下载并解压 [3d282d8 基线](https://github.com/ggssghatsys-beep/godox-low-power-firmware/archive/3d282d8e11192e6c02210be6d2be43234de8d173.zip)，把下方 BASE 替换为该提交的 V100 目录。请保留断言，输出到新目录。

    python -m pip install unicorn==2.1.4 capstone==5.0.9 keystone-engine==0.9.2
    python rebuild.py BASE rebuilt

脚本依次构建 Standby-Gap、Sender-Select、Home-Key、Wake-Swipe、RTC-Standby，每步校验五个卡口的输入和输出。最终文件在 rebuilt/V100-RC9-RTC-Standby-Test1。其余文件夹为中间结果。

[验证记录](VERIFICATION.txt) 包含五口计时回放及 S 口两版唤醒对照。模拟外设和时钟不代表机身实际输入。工程内历史 UI 脚本依赖额外的本地回放环境，重建与本次电源回归不需要该环境。

## 差异与回滚

[本次差异](RTC-Standby/DIFF.json) 以 Wake-Swipe Test1 为输入。运行下列命令可恢复其文件，不会自动刷写设备。

    python RTC-Standby/delta.py rollback rebuilt/V100-RC9-RTC-Standby-Test1 restored

需要回到上次公开版时，请直接使用上方 3d282d8 基线内的同卡口 BIN。
