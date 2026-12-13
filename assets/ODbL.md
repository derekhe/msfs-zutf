# 地图数据说明

本项目的 `airfield.json`、`district.json`、`service_routes.json` 和 `gates.json` 含有 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 的数据库内容。这些数据文件及其中根据 OSM 整理的坐标数据按 [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。

数据源为 [成都天府国际机场附近的 OSM 数据](https://www.openstreetmap.org/#map=15/30.314/104.442)。本地处理选取航站楼、塔台、机位、跑道、滑行线与机坪要素，去除个人编辑信息，将经纬度变换到机场局部米制坐标，保留共享节点关系并重编索引。`src/msfs/survey.py` 可从相同区域的 OSM XML 建立简化数据集。`src/msfs/service_fit.py` 把 OSM 服务道路作为拟合参考，结合机位净空和虚拟摆渡方案生成车辆线路。`src/msfs/georef.py` 内的 ll 函数给出局部坐标到经纬度的变换。

航站楼造型、灯箱画面、材质、场景预览、模拟器雷达和通讯设置各有来源。此数据库声明仅涉及 OSM 数据。所有坐标仅适合模拟与视觉检查。
