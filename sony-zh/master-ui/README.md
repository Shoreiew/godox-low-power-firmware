# V100、iT32 V1.18 与 iT32R V1.02 X5 Multi 联调 R7 正式版

[Multi 联调 R7 正式版](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/tag/multi-link-r7-20261216) · [重建源码](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-link-r7-20261216/Source-Rebuild.zip) · [模拟日志](https://github.com/ggssghatsys-beep/godox-low-power-firmware/releases/download/multi-link-r7-20261216/Checks.zip)

## 12 月 10 日协议适配

在无线从属 TTL Auto 下，适配 X3-F、X3 Pro-F、X3-O 和 X3 Pro-O 的 Direct EV 帧。完整 E0、E1、B3 与本组 E2 至 E5 到齐后，按 E5 最终功率码走原有线性换算，不重复叠加相机补偿。保留原生 B9 和 C0 的切换。此次没有改写机顶 TTL 算法、X5 固件或 V100。

协议参考 https://github.com/shengmojiaogexing/godox-firmware-lab/commit/d03dd6c877479cc9797c15cca0050b88e33f01b0
回放样本来自 godox-low-power-firmware 的 e07ac69 历史版本。源码包包含样本和校验脚本。源码根目录按 sony-zh/master-ui/README.md 重建后运行 python3.11 -B sony-zh/master-ui/test_ttl10.py。

两款灯分别回放 22 种发送场景的 A、B、E 三组，共 132 项功率码及计时器对照，另检查预闪、未寻址组、残帧及切回原生协议。模拟器替代部分外设，尚未验证真机射频丢包、实测曝光、后帘触发时刻或相机握手。实拍建议固定场景与曝光，依次检查普通同步、HSS、补偿和后帘，再切回原生引闪器。

## V100 主控与滑条

Multi 在构建主控界面时直接使用 Gr 的列表、组标、滚动和惯性。功率条右侧为加粗的次数和频率入口。S、F、O、N 的 M 控制本机，C 沿用原厂从 A 开始的 16 行布局。Multi 联调沿用同一组别范围。M 仅调本机功率、次数、频率，不占用无线组地址。Gr 和 Multi 顶栏均可切换 1/3、1/10 步长并进入各自的联调页。

Gr 主控手动功率、Multi 主控、Multi 机顶和从属按同一次手势的速度补偿前段慢滑行程，反向时清除前段补偿。`vslide.S` 保留原生功率换算与上限检查。S、C、F、O 的 Gr 三分之一档小数分支与 N 对齐。

## iT32 系列从属 Multi

加减键和滑条按 Gr 的最低功率设置及步长调节。最低功率设为 1/1024 时，支持从 1/4 调至 1/1024。回放脚本为 `test_pulse.py`。iT32R 只构建包含 X5 的版本。

## iT32 系列菜单

`live.c` 让拨轮按可见行从左到右移动，识别 Gr 的虚拟步长和 Multi 的触摸入口。iT32 在 Multi 用灰显群拍的原生位置承载步长，白框和 SET 都指向右侧步长。iT32R 使用独立的步长对象。机顶和从属沿用各自的可用项。新增白框只绘制边框，使用原生圆角和线宽。`build_master.py` 额外无损压缩普通款的字模区，构建时校验逐字形解压结果。

`ui.c` 保留原厂 Multi 标题。机顶和从属 TTL、M、Multi 顶栏显示 Step，使用原厂 Multi 字体，缺少的 e 和 p 由原厂完整字库补齐。下拉菜单保留中文。

## Multi 主控操作

单击中央功率数字或 OFF 切换当前组，左右加减键仍按步长调节。横滑从当前功率开始，慢滑可微调，快滑可跨多档。与 Gr 共用相对拖动换算函数，Multi 额外按滑动速度加速。功率分母与 OFF 居中，分子和微调值不占用居中宽度。频率和焦距的可见字高为 21 和 19 像素。

主控内容在屏幕层绘制，菜单卡片跟随原生下拉容器。收起菜单后焦点回到组别，按 SET 回到功率条。构建后运行 `python3.11 -B sony-zh/master-ui/test_multi.py` 回放首帧、下拉、回弹、单击、功率微调及反向拖动。

## Multi 主控联调

下拉菜单的群拍、联调、预设和步长采用 30 像素字模。可用的联调和预设保持深底白字，拨轮选中时只加白框。群拍在 Multi 下不可用。

三款灯的 Multi 选组页共用 `picker.h`，沿用 Gr 的选灯规则。选中的组高亮，最后一格 ALL 全选已开启的组，再点取消全选。右下角箭头退出。iT32 和 iT32R 也可用拨轮和 SET 操作。V100 C 口和不提供本机 M 的配置从 A 开始。

勾选后仅勾选组参与试闪。没有勾选时按原有开启组试闪。调值页的 ALL 和选组控制调节范围。联调期间未选组会收到临时关闭值，退出联调后恢复。拍摄全部组前请先退出联调。灰色组表示未开启或当前配置不支持。测试时先用低功率分别勾选 M、A 和 ALL，按 TEST 核对实际出光和退出恢复。

V100 的 Multi 列表沿用 Gr 惯性，限制越界回弹。功率和 Hz 区域直接写入目标底色，避免先填黑再重画。`test_frames.py` 检查绘制完成的帧，不模拟实体屏幕扫描和总线争用。

进入调值页后拨轮直接调值。短按 SET 切换到白框导航，拨轮选择中央数值、应用、复位、ALL、选组或上箭头，按 SET 执行。没有待处理改动时跳过应用和复位。中央数值上按 SET 可选功率、次数、频率和焦距，再按 SET 回到调值。上箭头回选组页，选组页的返回箭头退出联调，未应用的调整会撤销。

构建后运行 `python3.11 -B sony-zh/master-ui/test_link.py` 检查两款固件的联调操作。

## 重建

在源码包的根目录执行以下命令。使用 Python 3.11，保持断言启用。构建工具使用 Zig 0.16.0，可通过环境变量 `IT32_ZIG` 指定可执行文件路径。

```sh
python3.11 -m pip install -r sony-zh/requirements.txt
python3.11 -B sony-zh/rebuild.py
python3.11 -B sony-zh/master-ui/build_master.py
python3.11 -B sony-zh/master-ui/verify_master.py
```

第一步构建脚本会重建并校验八份历史母版，包括历史原厂 X5 对照文件。请从 `sony-zh/master-ui/output/it/` 和 `sony-zh/master-ui/output/v100/` 按型号取用固件。`sony-zh/build/` 为中间产物。最终校验会核对 `expected.json`、变更范围、保护代码、容器校验及 X5 区，结果写入 `output/checks.json`。

## 界面和输入

- `zoom.h` 提供 Gr 和 Multi 共用的焦距列表、组别色标、焦距数值及单位。Gr 向绘制函数传入原生 LVGL 行位置和焦点，Multi 将快选组映射到可见行。两个入口分别保留模式标题。M 为本机，在焦距列表中显示灰色占位。`mm` 使用原厂字库，两个字形宽 52 像素。
- `quick.h`、`gesture.h` 和 `wheel.h` 管理快选、滚动、触摸、SET、拨轮和频闪数据。`presets.h`、`slots.h`、`rslots.h` 保存和恢复可见组。普通款和 R 使用各自的记录格式，建议升级前记下原预设。中文位图已经包含在 `subset.hex` 中，重建无需额外字体。
- `panel.c` 负责 V100 主控三行列表、独立次数和频率页、联调以及原生 Gr 焦距入口。`local.py` 为机顶及从属的原生 Multi 调整读写范围并隔离扩展组功率。`body.S` 只挂接 C、F 机顶频闪回传解析，收到超出原生 20–90 范围的功率字段时保留有效本地值，其他模式和有效值仍走原厂流程。

## 下拉菜单专项回放

运行 `python3.11 -B sony-zh/master-ui/test_drawer.py`。先读取正常刷新得到的 LCD 帧，检查白框位置，再与强制重绘后的卡片区域逐像素比对。`output/drawer/orders.json` 的键依次为机型（0 普通款、1 R）、模式、卡口代码和场景（0 机顶、1 主控、2 从属）。位置按行从 0 到 9 编号，其中 5 为联调、6 为预设、8 为群拍、9 为步长。无末行的配置单独核对首尾循环。此检查不涉及实机通信。

## 离线回放

```sh
python3.11 -B sony-zh/master-ui/regression.py
```

这个命令各执行一次 `testit.py`、`testv.py`、`testrx.py`、`test_pulse.py`、`test_multi.py`、`test_link.py`、`test_ttl10.py`、`test_step.py`、`test_drawer.py` 和 `test_frames.py`，分别在 `output/` 写出同名日志。模拟器以编译后的 ARM 镜像驱动界面、计时和收发逻辑，替代部分外设。它可以验证 LCD 像素、内存值、模拟命令和时序表索引，无法测量实际闪光能量、相机握手或长时间工作的稳定性。C、F 的越界输入为人工构造的回归用例。按键和触摸场景不等同于拍摄实测。

R3 联调页点击三角返回选组，点击中间数值切换参数。V100 主控恢复三行列表，点当前组标切换 OFF，当时的 iT32 系列使用双击，当前 Multi 主控改为单击。V100 机顶和从属 Multi 按键每次 0.1 EV。

V100 R5 未追加固件回放。R5 的 V100 静态样张仅使用绘图函数。预置字库已随源码附带，font.py 和 vfont.py 为可选的字库生成工具。

R4 仅调整 V100。联调上下框高 78 像素，上下边距各 16 像素，中文采用 36 像素字模。复位框宽 92 像素，保留原点击宽度。主控 OFF 的可见高度与 1024 一致。

R5 调整 V100 Multi 主控、机顶和从属功率排版。分母与 OFF 按字形边界独立居中，分子和微调值不参与定位。主控底栏 AUTO 字重 900，字面高 30 像素，与加减号共用垂直中心线。
