# V100 RC9 四卡口界面同步测试版 1

基于公开提交 0f9ea39 的 MENU 修正版。C、F、S、O 各选同卡口同版本号的 BIN。N 口仅作对照，未改动。实机未验，勿跨卡口使用。请先记录重要设置及预设，保留原固件。

## 变更
- 移植 N 口的八槽预设页、字段勾选、应用、储存、删除、清空和确认提示。P1 居中时，P7 和 P3 均为深灰。修正后已逐槽对照。
- 同步中英文菜单字体、群拍开启色、步长字号及选灯交互。C 口本机 M 行保持禁用。沿用各口原有热靴、无线发包、预设保存区和机型参数。
- 预设、选灯和步长从右缘左滑暂回主控，主控从左缘右滑恢复。预设左缘右滑或点箭头回菜单。保留实体短按回主控路径。
- 152×152 静态资源改为无损按行解码以放入移植内容。BIN 长度不变，未占用文件偏移 0xB8000 后的区域。本次新资源区余 18,392 字节是 Flash 空间。界面使用原 LVGL 堆，预设打开时动态控件增加。

## 证据和限制
screens 含各口中文和英文原生仿真截图。每口每语言 29 张。对照 N 口，C 口选灯和联调的本机 M 状态及可用组显示有差异，其余抽查画面逐像素相同。evidence 下的 release_test.log 记录 4 轮单次进出、释放和堆状态，routes 记录滑动、恢复和返回。storage.log 为模拟 Flash 的读回。未连接实机，不能排除其他时序下重复加载。请复测开机第一按、快速反向切换、锁屏、断电保持、各卡口机身联动和无线选灯。

[完整构建源码与仿真依赖](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/v100-rc9-n-ui-test1/source-tests.zip) · [发布页](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/v100-rc9-n-ui-test1)

## 复现

解压上方 source-tests.zip，在解压目录运行，保留 replay 目录。将 RC9_BASE 指向 [0f9ea39 的 V100 目录](https://github.com/ggssghatsys-beep/godox-low-power-firmware/tree/0f9ea39/V100)，按 inputs.txt 核对五个输入文件。具体依赖及命令见 [BUILD.md](BUILD.md)。仅使用 new 目录的四个输出，勿刷写 replay 中的参考文件。

## 富士口中文仿真

![主菜单](F-menu.png)
![预设页](F-P1.png)
