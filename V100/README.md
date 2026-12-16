# V100 五卡口 · Multi UI R5

## **禁止一切商业性行为，包括但不限于收费分发、收费安装或代刷、捆绑销售、付费下载，以及利用本项目固件、源码或其修改版本提供任何收费服务或牟利。**

## 12 月 15 日 · 五卡口固件下载

请按灯体卡口选择对应的 Multi UI R5 固件。[返回全部机型](../README.md#最新固件下载)

| 灯体与卡口 | 直接下载 BIN | 分卡口包 |
| --- | --- | --- |
| [V100S · 索尼](../screens/V100-Multi-R5/) | [V100S_V1.06.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100S_V1.06.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100S-V1.06-Multi-UI-R5.zip) |
| [V100C · 佳能](../screens/V100-Multi-R5/) | [V100C_V1.11.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100C_V1.11.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100C-V1.11-Multi-UI-R5.zip) |
| [V100F · 富士](../screens/V100-Multi-R5/) | [V100F_V1.03.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100F_V1.03.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100F-V1.03-Multi-UI-R5.zip) |
| [V100N · 尼康](../screens/V100-Multi-R5/) | [V100N_V1.05.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100N_V1.05.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100N-V1.05-Multi-UI-R5.zip) |
| [V100O · OM SYSTEM／松下](../screens/V100-Multi-R5/) | [V100O_V1.04.bin](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100O_V1.04.bin) | [含说明的 ZIP](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100O-V1.04-Multi-UI-R5.zip) |

**V100 Multi UI R5 预发布** · [发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [五卡口合集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/V100-R5.zip) · [界面对照](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [源码与固定输入](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [附件校验](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/SHA256SUMS.txt)

V100 五卡口更新 Multi 主控、机顶和从属功率显示。分母与 OFF 独立居中，微调值显示在右侧。底栏 AUTO 加粗，字高增至 30 像素。联调保留上下边距，使用 36 像素中文字体。

本次仅发布 V100S、C、F、N、O。五份固件已通过静态校验，独立重建结果逐字节一致。R5 未追加模拟或实机测试。预览为静态绘图，实际闪光输出、无线联动及机身兼容性仍需实机验证。

**2026 年 12 月 15 日预发布 · 保留滑动 Test1**　S、C、F、O 口在主控滑回菜单时，等页面切换完成再恢复选灯或预设，避免新旧页面同时占用绘图内存。N 口未复现同一死循环，沿用原来的返回流程。五个卡口都处理了按住屏幕切页后，松手误点新页面的问题。

保留上一版的机顶与主控切换保护、频闪分页联调和原拨轮步进。设备版本号沿用原编号，请按灯体卡口选包并核对校验值。升级前请备好原固件，记录常用设置和预设。


[发布说明](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-multi-ui-r5-20261215) · [界面图集](../screens/) · [离线图集](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Preview.html) · [五口滑动验证](../sony-zh/diagnostics/V100-MOUNT-SWIPE.md) · [索尼详细记录](../sony-zh/diagnostics/V100S-SWIPE.md) · [源码包](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-multi-ui-r5-20261215/Source-Rebuild.zip) · [重建说明](../sony-zh/master-ui/) · [固件校验](SHA256SUMS.txt)

> 此前滑动修复版的模拟中，S、F、O 在常规条件下复现卡死，C 在额外占用 1,152 字节内存后复现。修复版完成对应的加压回放。两次手势仅隔 15 毫秒时仍可能漏掉抬手，松手后再滑一次可恢复。尚未实测机身、从灯和射频。

切页期间可能忽略新的请求。若动画结束后停在菜单，可直接点开选灯或预设。唤醒与时钟事件同时到达时仍可能漏掉首次唤醒。

## 在主控频闪页调节

主控点当前组号切换 OFF，横滑功率区进行相对调节。点左下角进入 Gr 共用焦距页。机顶和从属 Multi 支持 0.1 EV 微调。

联调时，先勾选组别再点底部「功率」。顶部 ALL 调整所有开启组，「选组」仅调整勾选组。点三角返回选组，点中央数值选择功率、次数、频率或焦距。横滑读数或点加减号调节。「应用」确认当前范围，左侧复位图标撤销两个范围尚未应用的改动。

以下为 S 口字库静态样张，省略系统状态图标。

| 主控 | 联调 |
| --- | --- |
| ![主控](../screens/V100-Multi-R5/V100-Master.png) | ![联调](../screens/V100-Multi-R5/V100-Link.png) |

| 选组 | 参数 |
| --- | --- |
| ![选组](../screens/V100-Multi-R5/V100-Pick.png) | ![参数](../screens/V100-Multi-R5/V100-Param.png) |

- **次数上限**　频率或功率变化时，次数可能按原厂限制自动下调。低于 1/128 的功率沿用 1/128 行限制。
- **保留范围**　频闪参数可跨菜单和 Gr 往返保留到关机。频闪下「预设」「群拍」置灰，未新增频闪掉电保存。Gr 仍可用原有预设和群拍。

## Gr 主控操作

主界面短按开机键打开聚合菜单，普通子页短按回当前模式主页。主控也可从左缘右滑打开聚合菜单。从焦距、联调、造型灯、设置等子页短按实体开机键返回主控。点主控左下角变焦按钮直接进入分组焦距控制，也可以从主控右边缘左滑进入、再右滑返回。五个卡口的 AUTO 已统一为居中的大号粗体。


## 无线 TTL

主控与从灯设为相同频道和无线 ID，从灯选择主控已启用的 TTL 组。使用扩展无线 TTL 时，主控选「精准线性协议」（TTL TX Linear），从灯选「TTL 接收 Auto」。主控默认使用「Godox协议」（Godox）发送原厂格式。S 口保留 M256-test1 半按快门改动。
