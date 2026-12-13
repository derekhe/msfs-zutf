# 成都天府国际机场 · ZUTF（待完成）

**待完成 · MSFS 2024 地景 0.10.4**　[下载预发布文件](https://github.com/derekhe/msfs-zutf/releases/tag/v0.10.4-wip) · [进入机场卡住的修复记录](docs/天府载入修复.md)

目前已完成 T1、T2、六条指廊及部分内饰建模。0.10.4 修正了机位引导模块的加载依赖，83 个机位的 664 项离线测试通过。还需要在自由飞行中确认以下项目。

- [ ] 从世界地图进入 ZUTF，确认能结束俯视过场并操控飞机。
- [ ] 验证近机位的引导屏、廊桥对接和推出，以及远机位摆渡。
- [ ] 在白天和夜间核对航站楼、机坪灯光和地景性能。

仓库包含建模脚本、贴图、MSFS SDK 工程、检查记录和预览。四个独立的 Blender 工程及编译好的地景包在预发布页，可按需下载。项目仅供模拟飞行与建筑观察，不能用于真实导航。

[下载预览影片](https://github.com/derekhe/msfs-zutf/raw/refs/heads/main/previews/ZUTF_Tianfu.mp4)　·　[操作说明](docs/使用说明.md)　·　[实景来源](docs/现场对照记录.md)　·　[资料与精度](docs/资料与精度.md)

![天府双翼 · Blender 南侧夜景](previews/144.png)

[影片分镜](previews/ZUTF_Sequence.jpg)　·　[双楼昼夜航拍](previews/ZUTF_Overflight.mp4)　·　[进位引导](previews/233_Docking.mp4)　·　[233 号桥对接](previews/233_Jetway.mp4)　·　[从廊桥进客舱](previews/233_Boarding.mp4)

## 从这里开始

只想进游戏时，下载下表的地景安装包即可。要看全部预览，请下载或克隆仓库，在本地双击 [打开预览.html](打开预览.html)。影片由 Blender 离线渲染，依次展示日夜航拍、进位、靠桥和登机。“到达换乘”另有 8 个旅客视角，覆盖到达走廊、捷运、摆渡候车口和酒店。

| 用途 | 打开 | 操作 |
|---|---|---|
| 看双楼、指廊和室内 | [ZUTF_Tianfu.blend](https://github.com/derekhe/msfs-zutf/releases/download/v0.10.4-wip/ZUTF_Tianfu.blend) | 输入 144 看上图，106 和 107 对照白天与夜晚，154 与 156 看两座出发厅。按 F12 渲染 |
| 从 T2 走到前舱门 | [ZUTF_Walkthrough.blend](https://github.com/derekhe/msfs-zutf/releases/download/v0.10.4-wip/ZUTF_Walkthrough.blend) | 默认场景 03，按空格播放。第 9481 帧到候机口，10801 帧进入活动桥 |
| 看 233 号廊桥如何对接 | [ZUTF_233_Demo.blend](https://github.com/derekhe/msfs-zutf/releases/download/v0.10.4-wip/ZUTF_233_Demo.blend) | 第 50 帧开始，410 帧就位。拖动时间轴可单独查看动作 |
| 看各个机位的日夜效果 | [ZUTF_Apron.blend](https://github.com/derekhe/msfs-zutf/releases/download/v0.10.4-wip/ZUTF_Apron.blend) | 选择白天或夜景，输入机位号，按 F12。233、2233、4233、6233 对应进位、修正、停止、越位。场景 03 可连续播放进位动作 |
| 在 MSFS 2024 中使用 | [0.10.4 安装包](https://github.com/derekhe/msfs-zutf/releases/download/v0.10.4-wip/ZUTF_MSFS2024_0.10.4.zip) | 完整退出游戏，解压后将 tianfu-airport-zutf-chengdu 文件夹放入 Community 或 Community2024，只保留一份。重启游戏搜索 ZUTF |

所有 Blender 工程按 5.2.1 LTS 制作，单位为米。游戏里的飞机、地服和动态靠桥由模拟器控制。Blender 中的飞机是自制的比例样机，灯光、画面和交互与游戏会有差异。

[游戏机位和通信速查](docs/MSFS机位和通信.md)　·　[下载校验值](SHA256SUMS.txt)　·　[机坪视角验证](docs/stand_camera_check.json)　·　[公开工程重开检查](docs/blender_public.json)

请使用 0.10.4 的地景包，避免从旧工程归档安装 0.10.3。更新范围及复测方法见[天府载入修复](docs/天府载入修复.md)。自由飞行中的靠桥、地服调度和昼夜画面尚未完整实测。引导屏位置取自机场工程，模拟器没有返回有效的屏幕坐标。

## 已验证的范围

| 位置 | 已经验证 | 验证边界 |
|---|---|---|
| 游戏内设施 | 0.10.3 的 SimConnect 记录含 3 条跑道、208 个飞机位、12 个地勤车辆起点、83 座廊桥与 27 条通信记录。0.10.4 沿用相同的机场 BGL | 83 个引导位置的机位编号和停车索引一致，坐标字段无有效结果 |
| 地面网络 | 208 个机位都可通过滑行网络连接到跑道，36 个等待点均已接入 | 使用无向连通性检查，无法代表 AI 调度或实际通行许可 |
| 旅客路线 | 240 条场景路线和 716 种登机路径的取样检查未发现阻挡或无支撑区 | 这些数据描述模型。实际机场的铺位、门洞和部分站内布局有推算 |
| 进位引导 | 83 个机位的三组横移量均已复核，233 号位另有 120 帧[连续回放](docs/dgs_replay.json) | 使用模拟输入，不包含驾驶舱仪表、实时地服或实际机模 |
| 资源文件 | SDK 编译完成，未报告失败项 | 编译中出现一次路径警告。复核 3,499 条可见图像与缓冲区引用，未发现绝对路径或越界路径 |

## 建模范围

- 建筑部分包含 T1、T2、六条指廊、换乘中心、酒店、停车楼、出发厅、候机区、行李厅及部分换乘设施。场景基于不同时期的实拍和地图。未取得施工总图，部分室内间距与陈设经过推算。
- 208 个飞机停机位中，83 个配置原生廊桥，96 个配置摆渡服务，其他位置按用途单独处理。另有 12 个地勤车辆起点。[机位与登机口对照](docs/msfs_stands.csv)列出可选位置、旅客分组、翼展假设及仅作地面标记的子位。
- 跑道、滑行道、通信和停机引导仅用于模拟。实际机场运营、导航和安全判断须另查正式资料。

## 如何继续编辑

[主工程镜头索引](docs/镜头索引.md)按帧号列出 161 个相机视角和预设光线。[复建与移交](docs/复建与移交.md)列出各部分的源文件、构建顺序和验证方式。离线预览右上方“机场速查”支持按登机口和游戏停机位搜索，列出 21 条旅客漫游的换层时间及各类通信频率。

## 检查记录

[游戏包结构](docs/msfs_validation.json) · [模拟器读回](docs/msfs_live_check.json) · [地面网络](docs/ground_readback.json) · [廊桥活动范围](docs/bridge_sweep.json) · [驾驶舱视线](docs/cockpit_view.json) · [233 号位运行状态](docs/msfs_runtime_233.json) · [公共路线](docs/route_check.json) · [旅客登机](docs/passenger_check.json)

工作目录 `work` 存放几何中间文件、游戏读回原始记录及旧版备份。归档中省略了这些临时数据。`research` 仅作个人比对，不在模拟器包内。
