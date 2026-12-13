"""A simulator-only reference. Compare categories as well as MHz, including duplicates."""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
from datetime import datetime,timedelta,timezone
import json,csv
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'docs'
def read(name):return json.loads((D/name).read_text('utf8'))
def build():
    metrics=read('msfs_validation.json')
    live=read('msfs_live_check.json')
    v=metrics['build']['version']
    assert v==live['installedVersion']
    document=ET.parse(ROOT/'MSFS2024/PackageSources/Scene/zutf-airport.xml').find('Airport')
    records=json.loads((ROOT/'work/live_samples.json').read_text('utf8'))
    lookup={'ATIS':(1,'机场通播'),'CLEARANCE':(7,'放行'),'GROUND':(5,'地面'),'TOWER':(6,'塔台'),'APPROACH':(8,'进近')}
    source=Counter((lookup[c.get('type')][0],round(float(c.get('frequency'))*1_000_000))for c in document.findall('Com'))
    actual=Counter(map(tuple,records['frequencies']))
    assert source==actual and len(source)==27,(source-actual,actual-source)
    labels=Counter(k for c,k in source)
    rows=[]
    for code,(idx,zh)in lookup.items():
        freqs=[str(f'{h/1e6:.3f}') for (kind,h)in actual if kind==idx]
        rows.append(f'| {zh} · {code} | {len(freqs)} | {"　".join(freqs)} |')
    stamp=datetime.fromisoformat(live['checkedUTC']).astimezone(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
    lines='\n'.join(rows)
    repeated='、'.join(f'{k/1e6:.3f}' for k,v in labels.items() if v>1)
    verified=dict(version=v,simulatorRecords=sum(actual.values()),matchedTypeAndHz=sum((actual&source).values()),
                  channelValues=len(labels),sharedMHz=repeated,checkedUTC=live['checkedUTC'])
    (D/'radio_check.json').write_text(json.dumps(verified,indent=2),'utf8')
    print(verified)
    note=f"""# ZUTF · MSFS 2024 机位和通信速查

**仅供游戏，本页不能用于真实飞行。** 对应本机 0.10.3 地景，游戏数据读回时间为北京时间 {stamp}。其他插件、导航周期和机模可能影响菜单与地服功能。

## 在自由飞行里

1. 在出发位置搜索 **ZUTF**。先选机场，再在机场平面上选具体停机位。停机坪体验建议从 T2 的 **233** 开始。
2. 使用支持原生地面服务的客机，停稳并设置停留刹车，按机模要求完成地面准备，在地勤菜单请求登机桥。不同机模的参考点、舱门位置和自带地勤插件会影响停靠结果。
3. 要体验进位引导，可从其他机位进入目标位的最后一段引导线。直接出生在机位时，可能已经处于停止状态。引导屏使用机场自带的 WASM 模块。
4. 要看昼夜差异，可在自由飞行中更改模拟时间。雨天反光、航空器灯光、地勤和旅客由引擎和机模控制。

| 游戏内选位 | 适合查看 | 说明 |
|---|---|---|
| 233 | T2 南指廊、廊桥、引导屏 | 旅客组为 233/234，停机主位为 233。233L、233R 是地面标记 |
| 108L、108R | T1 双桥分叉口 | 两个独立停位，137L、137R 同理 |
| 120、139、204 | 相邻廊桥与视线 | 本版修订了屏位和相邻桥的收拢朝向 |
| 143、219 | 塔台一侧、广告桥体 | 可与主工程 151、140 号镜头对照 |
| 106、135、241 | 大翼展场景 | 建模采用 80 米翼展参考，实际对接效果取决于舱门和停位 |
| 262 | 远机位摆渡 | 远机位使用客梯和摆渡逻辑，按游戏条件调度 |

[全部 208 个飞机位](msfs_stands.csv)包含 83 个近机位、96 个旅客远机位、15 个货运位及 14 个其他位置。用途标签描述地景布局，部分专用位置只有标线和停位。游戏还会读到 12 个地勤车辆起点。三条跑道有五个起点，01、19、02、20、11。地景配置中 11 端仅设起飞，29 端无起点。

## 游戏通信频率

| 游戏通信类别 | 条目数 | MHz |
|---|---:|---|
{lines}

按通信类别和赫兹值逐条比对 [SimConnect 的频率类型定义](https://docs.flightsimulator.com/msfs2024/flighting/programming-apis/simconnect/api-reference/facilities/simconnect_addtofacilitydefinition/)及本机实际读取结果，共 {sum(actual.values())} 条记录、{len(labels)} 个不同频率。{repeated} MHz 在本包中同时列入放行和地面。[比对记录](radio_check.json)不涉及实际 ATC 分配或语音收发测试。

## 已验范围

已核对安装文件、设施记录、静态模型、旅客路径及自制引导屏的模拟输入。游戏窗口未能取得操作焦点，尚未在飞行中观察靠桥、推出、摆渡和画面效果。可查[设施读回](msfs_live_check.json)、[引导屏关联](screen_readback.json)及[233 号位实时测试记录](msfs_runtime_233.json)。[操作说明](使用说明.md)列出离线视角和预览方法。
"""
    (D/'MSFS机位和通信.md').write_text(note.replace('本机 0.10.3 地景','本机 '+v+' 地景'),'utf8')
if __name__=='__main__':build()
