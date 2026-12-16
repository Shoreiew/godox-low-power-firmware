# iT32 V1.18 与 iT32R V1.02 X5 联动版 · 下拉菜单焦点修复

本次以本地 Master UI 为基础，发布 `sony-zh/master-ui/output/it/iT32/` 和 `sony-zh/master-ui/output/it/iT32R/` 的两份固件。V100 五卡口仍为 R5，原厂 X5 存档不变。

`live.c` 让拨轮按可见行从左到右移动，识别 Gr 的虚拟步长和 Multi 的触摸入口。iT32 在 Multi 用灰显群拍的原生位置承载步长，白框和 SET 都指向右侧步长。iT32R 使用独立的步长对象。机顶和从属沿用各自的可用项。新增白框只绘制边框，使用原生圆角和线宽。`build_master.py` 额外无损压缩普通款的三个字模区，构建时校验逐字形解压结果。

`ui.c` 保留原厂 Multi 标题。机顶和从属 Multi 顶栏显示 Step，使用原厂 Multi 字体，缺少的 e 和 p 由原厂完整字库补齐。下拉菜单保留中文。

## 重建

在源码包的根目录执行以下命令。使用 Python 3.11，保持断言启用。构建工具使用 Zig 0.16.0，可通过环境变量 `IT32_ZIG` 指定可执行文件路径。

```sh
python3.11 -m pip install -r sony-zh/requirements.txt
python3.11 -B sony-zh/rebuild.py
python3.11 -B sony-zh/master-ui/build_master.py
python3.11 -B sony-zh/master-ui/verify_master.py
```

第一步构建脚本会重建并校验八份历史母版，包括历史原厂 X5 对照文件。请从 `sony-zh/master-ui/output/it/` 按型号取用固件。`sony-zh/build/` 为中间产物。最终校验会核对 `expected.json`、变更范围、保护代码、容器校验及 X5 区，结果写入 `output/checks.json`。

## 界面和输入

- `zoom.h` 提供 Gr 和 Multi 共用的焦距列表、组别色标、焦距数值及单位。Gr 向绘制函数传入原生 LVGL 行位置和焦点，Multi 将快选组映射到可见行。两个入口分别保留模式标题。M 为本机，在焦距列表中显示灰色占位。`mm` 使用原厂字库，两个字形宽 52 像素。
- `quick.h`、`gesture.h` 和 `wheel.h` 管理快选、滚动、触摸、SET、拨轮和频闪数据。`presets.h`、`slots.h`、`rslots.h` 保存和恢复可见组。普通款和 R 使用各自的记录格式，建议升级前记下原预设。中文位图已经包含在 `subset.hex` 中，重建无需额外字体。
- `panel.c` 负责 V100 主控三行列表、独立次数和频率页、联调以及原生 Gr 焦距入口。`local.py` 为机顶及从属的原生 Multi 调整读写范围并隔离扩展组功率。`body.S` 只挂接 C、F 机顶频闪回传解析，收到超出原生 20–90 范围的功率字段时保留有效本地值，其他模式和有效值仍走原厂流程。

## 下拉菜单专项回放

运行 `python3.11 -B sony-zh/master-ui/test_drawer.py`。先读取正常刷新得到的 LCD 帧，检查白框位置，再与强制重绘后的卡片区域逐像素比对。`output/drawer/orders.json` 的键依次为机型（0 普通款、1 R）、模式、卡口代码和场景（0 机顶、1 主控、2 从属）。位置按行从 0 到 9 编号，其中 5 为联调、6 为预设、8 为群拍、9 为步长。无末行的配置单独核对首尾循环。此检查不涉及实机通信。

## 历史全套离线回放

```sh
python3.11 -B sony-zh/master-ui/regression.py
```

这个命令各执行一次 `testit.py`、`testv.py` 和 `testrx.py`，分别在 `output/` 写出同名日志。模拟器以编译后的 ARM 镜像驱动界面、计时和收发逻辑，替代部分外设。它可以验证 LCD 像素、内存值、模拟命令和时序表索引，无法测量实际闪光能量、相机握手或长时间工作的稳定性。C、F 的越界输入为人工构造的回归用例。按键和触摸场景不等同于拍摄实测。

R3 联调页点击三角返回选组，点击中间数值切换参数。V100 主控恢复三行列表，点当前组标切换 OFF，iT32 系列继续双击。V100 机顶和从属 Multi 按键每次 0.1 EV。

V100 R5 未追加固件回放。R5 的 V100 静态样张仅使用绘图函数。预置字库已随源码附带，font.py 和 vfont.py 为可选的字库生成工具。

R4 仅调整 V100。联调上下框高 78 像素，上下边距各 16 像素，中文采用 36 像素字模。复位框宽 92 像素，保留原点击宽度。主控 OFF 的可见高度与 1024 一致。

R5 调整 V100 Multi 主控、机顶和从属功率排版。分母与 OFF 按字形边界独立居中，分子和微调值不参与定位。主控底栏 AUTO 字重 900，字面高 30 像素，与加减号共用垂直中心线。
