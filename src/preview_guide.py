"""Offline portfolio. Copies only first-party Blender renders, never reference imagery."""
from pathlib import Path
import json,shutil,struct,csv,re
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'previews'
WORK=ROOT/'work'
VIEWS=[
 ('航站楼',[
 ('144','天府双翼','从机场南侧望向两座航站楼。左侧为 T1，右侧为 T2，环形酒店围合在中间。'),
 ('106:107','同机位 · 昼与夜','拖动中间的分界线，对照银色屋顶和夜间照明。'),
 ('01','航站区全貌','主楼和三条指廊随屋面一起展开。机坪中的样机只在 Blender 工程内展示。'),
 ('132','落日余光','从空侧看双曲屋面与交通中心。'),
 ('108','西侧主楼','从 T1 的上空望向中轴，能看到采光带的弧度和指廊交接。'),
 ('134','立边与天窗','银灰金属板、压边和通长采光带。'),
 ('128','三角庭院','屋顶开口与室内庭院的交界。'),
 ('111','北侧进场','沿站前道路和水景进入航站区，停车楼分列中轴两侧。'),
 ('146','站前夜色','从北侧回望两个航站楼，车道灯带沿交通中心展开。'),
 ('05','出发车道','大挑檐下的出租车、落客岛与玻璃门厅。'),
 ('24','落客层入夜','从 T2 的出发车道看 21 号门，挑檐下的灯带和门厅照明。'),
 ('145','天府之眼','交通中心两侧的酒店和连廊。')]),
 ('机坪',[
 ('151','143 与 144 号位','T1 南指廊。前景的自制样机停在 143 号位，右侧为 144 号廊桥。'),
 ('152','T2 北侧机坪','291 号位与北指廊。'),
 ('140','219 号桥','前景为 219 号位的双桥，后方可见 221 和 222 号桥。'),
 ('87','登机桥侧面','看护栏、外置楼梯与桥下空调机组。'),
 ('148','远机位接驳','262 号机位，摆渡车与客梯车。'),
 ('141','桥下车道','沿航站楼一侧看廊桥下方的服务车道、支柱和标线。'),
 ('137','机坪入夜','泛光灯下的设备和地面标线。'),
 ('153','东侧远机坪','从 612 号清洗位看远机坪边缘。')]),
 ('航站楼内',[
 ('124','G 岛值机','值机台、双语岛号与上方折面吊顶。'),
 ('156','天府巷','T1 国际、港澳台出发。上方的木饰面和立体字参照现场照片。'),
 ('154','国内出发','T2 风景灯箱，画面为 ImageGen 重新绘制的四幅四川风景。'),
 ('13','中央商业庭','从扶梯一侧望向环形照明、巨幕和两层商铺。'),
 ('159','熊猫书屋','按熊猫主题和木色陈列架设计的示意店面。'),
 ('160','南指廊入口','T2 候机层，朝 230 至 252 号登机口方向。'),
 ('119','成都欢迎您','到达层的熊猫装置与行李传送带。'),
 ('66','空铁换乘','在交通中心换乘的公共空间。地铁和高铁站台局部为推测。')]),
 ('走到舱门',[
 ('w1','22 号门','漫游工程 03 号路线，模拟视高约 1.62 米。'),
 ('w876','走向值机岛','从出发层门厅走向值机区。'),
 ('w2254','出发通道','从值机大厅经过国内出发标识。'),
 ('w3009','扶梯下行','从 4 层到达 3 层，南指廊在右侧。'),
 ('w4288','向右分流','经过中央商业庭，沿吊牌继续走。'),
 ('w7455','南指廊','沿玻璃幕墙与自动步道继续前行。'),
 ('w9481','233 / 234 号口','到达共用固定端入口，选择 233 号位登机。'),
 ('w10366','固定段','沿玻璃廊桥坡道下行。'),
 ('w10938','玻璃活动段','233 号桥已按对接演示的最终姿态伸出。'),
 ('w11363','桥头转弯','对准样机的前舱门。'),
 ('w11406','客舱入口','体验在样机舱门处结束，更多路线见独立漫游工程。')]),
 ('到达换乘',[
 ('r11_1850','T1 · 国际到达','从 114 号桥进入二层到达通道。前方吊牌指向入境和行李提取区。'),
 ('r12_10316','T2 · 前往交通中心','在到达层沿绿色导向牌前往综合交通中心。'),
 ('r08_5540','捷运 · T2 站台','由 T2 转入地下捷运层。站台屏蔽门与柱距为示意，乘车过程在漫游中切换至对侧车站。'),
 ('r13_7825','国内到达 · 捷运换楼','从 T1 国内到达通道转入捷运，画面取自到达 T2 后前往行李厅的路径。'),
 ('r14_9470','陆侧 · 转入 T1','从交通中心向 T1 出发厅上行，透过扶梯井看向上方的菱形吊顶。'),
 ('r04_6568','46 号口 · 摆渡出发','旅客从 T2 三层换乘电梯到一层，前往 46 号候车口。'),
 ('r20_3020','酒店入口 · 托运区','由交通中心二层到酒店公共入口，左侧可见自助托运区。柜台和前台的位置按照片估计。'),
 ('r21_3180','云享酒店 · 前台','由 T2 一侧通往酒店，透过入口可见内院。前台和木饰面为近似复原。')]),
 ('进位视角',[
 ('g108','108L · 分叉桥','原本相邻桥挡住了进位视线。调整收拢角度、轴距和屏幕位置后，在 Blender 中重新装入游戏源模型查看。'),
 ('g233','233 · 进位','模拟左座眼位，距停车点 17.7 米。灯码由本机执行机场 WASM 模块所得。'),
 ('g2233','233 · 横向修正','给模块输入偏移 1 米的模拟位置，检查屏幕方向和距离。'),
 ('g4233','233 · 停止','停车点附近的停止指示。视图使用虚构机模的参考眼位。'),
 ('g6233','233 · 越位','模拟超过停车点 2 米。此图仅验证引导屏的逻辑与造型。'),
 ('g120','120 · T1 中指廊','驾驶舱高度看向共用固定端。廊桥保持收拢。'),
 ('g139','139 · T1 南指廊','139 和 140 的两座桥向不同方向展开，固定端已加宽。'),
 ('g204','204 · T2 北指廊','从停机引导线看两座桥的初始姿态。机坪底面和天空由 Blender 提供。'),
 ('g262','262 · 摆渡机位','驾驶舱高度看远机位标线，车辆与旅客由模拟器调度。')])]
def source(key):
    if key.startswith('g'):
        name='gate_'+key[1:]+'.png'
        return name if (DEST/name).is_file() else None
    if key.startswith('r'):name='walk_'+key[1:]+'.png'
    elif key.startswith('w'):name='walk_03_'+key[1:]+'.png'
    else:name=key+'.png'
    f=DEST/name
    select=WORK/name
    if not f.exists() and not select.exists():
        archive=DEST/'views'/name
        return archive.relative_to(DEST).as_posix() if archive.exists() else None
    if f.exists():
        with f.open('rb')as pf:
            if not select.exists() or struct.unpack('>I',pf.read(24)[16:20])[0]>=1720:return name
    f=DEST/'views'/name;f.parent.mkdir(exist_ok=True)
    if not f.is_file() or f.stat().st_mtime<select.stat().st_mtime:shutil.copy2(select,f)
    return f.relative_to(DEST).as_posix()

def lookup_data():
    base=ROOT/'docs'
    if not (base/'msfs_stands.csv').exists():return None
    with (base/'msfs_stands.csv').open(encoding='utf-8-sig')as f:
        catalog=list(csv.DictReader(f))
    rows=[];frames=set()
    for row in catalog:
        label=row['MSFS']
        f=int(label.rstrip('RL'))+1000*int(label.endswith('R'))
        assert f not in frames
        frames.add(f)
        if row['Jetway']:
            assert row['Model_use']=='bridge'
            frames.update(f+x for x in (2000,4000,6000))
        rows.append(dict(id=label,group=row['Passenger_group'],kind=row['Model_use'],
                         marks=row['Alternates_paint_only'],span=float(row['Reference_span_m']),frame=f))
    record=json.loads((base/'stand_camera_check.json').read_text('utf8'))
    assert len(rows)==record['stands'] and len(frames)==record['viewpoints']
    frequencies=[]
    for line in (base/'MSFS机位和通信.md').read_text('utf8').splitlines():
        m=re.fullmatch(r'\| ([^|]+ · [A-Z]+) \| (\d+) \| ([^|]+) \|',line)
        if m:
            numbers=m[3].split()
            assert len(numbers)==int(m[2])
            frequencies.append([m[1],numbers])
    receipt=json.loads((base/'radio_check.json').read_text('utf8'))
    channels=[x for _,nums in frequencies for x in nums]
    assert len(channels)==receipt['matchedTypeAndHz'] and len(set(channels))==receipt['channelValues']
    tracks=json.loads((base/'walkthrough.json').read_text('utf8'))
    assert len(tracks)==21 and all(x['markers'][-1][0]==x['end'] for x in tracks)
    build=json.loads((base/'msfs_validation.json').read_text('utf8'))['build']
    return dict(stands=rows,freqs=frequencies,version=build['version'],radioVersion=receipt['version'],routes=tracks)
def view_index(groups):
    # Read the original Blender camera names, including views not pre-rendered.
    from light_keys import NIGHT,EVENING
    meta=WORK/'scene.json'
    if not meta.is_file():return
    cameras=json.loads(meta.read_text('utf8'))['cameras']
    refs={}
    for _,entries in groups:
        for code,_,_,*names in entries:
            if not code[:1].isdigit():continue
            for k,name in zip(code.split(':'),names):refs[int(k)]=name
    lines=['# 航站楼主工程 · '+str(len(cameras))+' 个镜头','',
        '在 ZUTF_Tianfu.blend 的时间轴输入第一列的帧号，数字小键盘 0 切换相机，F12 渲染。此处的帧号属于航站楼主工程。模拟飞行机位号在 ZUTF_Apron.blend 中使用。','',
        '用 Ctrl+F 搜索位置或设施。表内的“原图”可直接打开已经生成的渲染图。光线一栏是场景的预设，室内也会受局部灯具影响。','',
        '| 帧号 | 镜头 | 英文名 | 光线 | 查看 |','|---:|---|---|---|---|']
    ids=[]
    for label in sorted(cameras,key=lambda v:int(v.split()[0])):
        num,rest=label.split(maxsplit=1)
        title,_,alias=rest.partition('|');i=int(num);ids.append(i)
        angle='夜间' if i in NIGHT else '落日' if i==EVENING else '白天'
        target='[原图](../previews/'+refs[i]+')' if i in refs else 'F12'
        lines.append(f'| {i} | {title.strip()} | {alias.strip().replace("|","/")} | {angle} | {target} |')
    assert ids==list(range(1,162))
    (ROOT/'docs/镜头索引.md').write_text('\n'.join(lines)+'\n','utf8')
def build():
    groups=[]
    for cat,rows in VIEWS:
        pics=[]
        for code,title,text in rows:
            files=[source(k)for k in code.split(':')]
            if None in files:print('Missing',code);continue
            if code.startswith('g'):
                n='gate_n'+code[1:]+'.png'
                if (DEST/n).is_file():
                    code+=':n'+code[1:]
                    files.append(n)
                    text+=' 拖动对照昼夜。'
            pics.append([code,title,text,*files])
        if pics:groups.append([cat,pics])
    view_index(groups)
    films=[]
    for code,name,title,caption,poster in [
        ('m0','ZUTF_Tianfu.mp4','天府 · 从双翼到舱门','Blender 三维镜头，包含双楼日夜切换、进位引导、活动桥和旅客登机。','144'),
        ('m4','233_Docking.mp4','233 号位 · 进位','模拟输入偏右 0.89 米后逐步回到中线。灯码取自本机运行的机场 WASM，画面以两倍速度播放。','g233'),
        ('m1','233_Jetway.mp4','233 号位 · 靠桥','自制样机，桥头姿态和接触点依据离线求解。动画时间经过压缩。','140'),
        ('m2','ZUTF_Overflight.mp4','双楼 · 日夜航拍','同一条三维相机轨迹，白天与蓝调时刻在重合帧中交替。','106'),
        ('m3','233_Boarding.mp4','233 号位 · 登机','从旅客视高沿活动桥走向前舱。','w10938')]:
        if not (DEST/name).is_file():continue
        stills={'m0':'flydark/0072','m1':'board233/0219','m2':'flyday/0014','m3':'walk233/0065','m4':'dock233/0018'}
        frame=WORK/'film'/(stills[code]+'.png')
        target=DEST/'views'/(Path(name).stem+'_poster.png')
        if frame.is_file() and (not target.exists() or frame.stat().st_mtime>target.stat().st_mtime):
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(frame,target)
        cover=target.relative_to(DEST).as_posix() if target.is_file() else source(poster)
        films.append([code,title,caption,name,cover])
    if films:groups.append(['影片',films])
    tpl=(ROOT/'src/portfolio.html').read_text('utf8')
    html=tpl.replace('/*ITEMS*/[]',json.dumps(groups,ensure_ascii=False,separators=(',',':')))
    dataset=lookup_data()
    extra=''
    if dataset:
        extra=(ROOT/'src/lookup.html').read_text('utf8').replace('/*LOOKUP*/null',json.dumps(dataset,ensure_ascii=False,separators=(',',':')))
    html=html.replace('<!--STAND_LOOKUP-->',extra)
    (DEST/'天府机场.html').write_text(html,'utf8')
    print(sum(len(c)for _,c in groups),'views',len(groups),'sections')
if __name__=='__main__':build()
