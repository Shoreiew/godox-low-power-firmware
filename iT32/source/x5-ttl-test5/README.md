# iT32 V1.18 Test5

仅适用于普通版 iT32 V1.18，不适用于 iT32R。

修复索尼、OM／松下、富士、徕卡离机精准线性协议接收时误用佳能解码的问题。主控使用精准线性协议、从灯使用自动跟随并收到有效补偿同步帧时，暂时停用从灯本地补偿，退出跟随后恢复原值。未收到同步帧且未处于跟随状态时，本地补偿仍生效。

保留 Test4 的索尼机顶 TTL/M 模式保持、尼康修复及 X5 联动。未修改内嵌 X5 镜像。

仅完成离线回放，尚未实机验证。六种卡口的普通同步计数和高速同步首个 PWM 样本已与 Godox 协议对照。丢失原始功率帧时只能近似还原，富士普通同步样本从 48 还原为 49。

[源码与回放](https://github.com/ggssghatsys-beep/godox-low-power-firmware/tree/it32-v1.18-x5-ttl-test5/iT32/source/x5-ttl-test5) · [上一版 Test4](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/it32-v1.18-x5s-mode-test4)

BIN SHA-256 `61f33733caf01e46c1c7ee20a8820a485fff694ddbaa5720cd4c6308ffa7d6f6`

[下载重建基线 Test4](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/it32-v1.18-x5s-mode-test4/iT32_V1.18.bin)

普通版 iT32 V1.18 X5 TTL Test5 ｜测试版，未实机验证，不适用于 iT32R。
仅 iT32_V1.18.bin 为测试固件。基于普通版 Test4，保留内嵌 X5 区域、菜单及索尼机顶模式改动。
索尼、OM/松下、富士、徕卡的自动接收保留原卡口 B9 数据，避免量化后的 E5 覆盖原值并误走佳能分支。仅有匹配头和可反算 E5 时尝试近似恢复。富士普通同步丢 B9 样本 48 还原为 49。佳能和尼康沿用既有解码。
从灯收到有效 E6 跟随补偿时，计算中临时忽略本地补偿，保留原值。无 E6 跟随时本地补偿仍有效。切频道验证了退出跟随后恢复。
实测建议固定灯位、机位、ISO、光圈、快门和场景，关闭自动 ISO。接收设自动，先用普通同步分别拍神牛和精准，再测高速同步。另用支持 E6 的主控固定补偿，分别预设从灯 -1.3、0、+1.3 后重新触发跟随，比较照片。记录机身、引闪器、协议、快门、组别和原片。
CSV 为六种品牌的单点软件回放，普通同步记录主闪计数，高速同步仅首个 PWM。另有 X5 S/N 发包回放及从灯界面回放。外设有模拟，不能证明实际曝光或无线可靠性。没有实测开机和刷写。
复建时在本目录放入普通版 Test4 原文件，改名 base.bin。SHA256 32f3b4cdec5da7b8452184225af8704cdb73f82032537ac2f4cfb6380422273c

    python -m pip install -r requirements.txt
    python build_test5.py base.bin rebuilt.bin
    python check.py rebuilt.bin
    python shadow.py rebuilt.bin
    python cross.py rebuilt.bin
