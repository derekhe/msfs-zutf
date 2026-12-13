"""Public passenger itineraries. These are illustrative paths, not field surveys.
Z is a floor elevation until export. The viewer shows each line just above its floor.
"""
from piers import *
from envelope import sky_port
import json
def flat(points,z):return xyz(A(points)[:,:2],z).tolist()
def globalize(k,coords):
    p=A(coords)
    return xyz(site(k,p[:,:2]),p[:,2]).round(4).tolist()
def start(k):
    side=-k
    # L4 enters from the bus-side edge of the passenger median.
    y0=41*side if k>0 else 31.
    p=[(190.7,y0),(201,y0),(217,y0),(228,41*side),(232,34*side),(234,26*side),(239,26*side),
       (239,11*side),(248,6*side),(280,6*side),(289,4*side),(298,4*side),(306,4*side),
       (318,4*side),(330,3.87*side),(338,3.87*side)]
    return flat(p,L4)+flat([(350.5,3.87*side),(360,3.87*side),(370,0)],L3)
def at_gate(k,n,z=L3,depart=True):
    p,v,ang,l=anchors(k)[n]
    q=flat([p-12.*v,p-4.*v,p+.25*v],z)
    if z in (L2,L3):
        from jetway import passenger_to_dock
        for x,y,h in passenger_to_dock(n,l,z)[1:]:
            foot=p+v*x+normal(v)*y
            q.append([*foot,h])
    if not depart:q.reverse()
    return q
def define(name,cat,mat,pts,description,steps):
    p=A(pts)
    valid=np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>.03]
    p=p[valid]
    D.paths.append(dict(name=name,group=cat,material=mat,description=description,steps=steps,points=(p+Z*.41).round(4).tolist()))

def egress(k):
    y=51
    return flat([(295,46),(288,51),(241,51),(231,54.9),(222,55),(218,36),(218,6),(209,4)],L2)
def airport_paths():
    dep='01  国内出发 · T2'
    trans='02  跨楼国内 · T2 → T1'
    intl='03  国际与地区 · T1'
    arr='04  国内到达'
    landroute='05  陆侧换乘'
    # Each gate group is directly related to a particular physical pier.
    t=start(1)
    s=start(-1)
    tohub=globalize(1,t)
    p=tohub+globalize(1,flat(NORTH[1:11],L3)+flat([(305,566)],L3)+at_gate(1,'201'))
    define('01   T2 → 201',dep,'routeN',p,'国内出发，朝左进入北指廊。',['T2 L4 · 22 号门','F 岛值机','国内安检','下至 L3','向左进入北指廊','201 登机口'])
    p=tohub+globalize(1,flat(MIDDLE,L3)+at_gate(1,'222'))
    define('02   T2 → 222',dep,'routeN',p,'国内出发，前行至中指廊。',['T2 值机','国内安检','L3 中央商业庭','绕过庭院北侧','222 登机口'])
    south=tohub+globalize(1,flat(SOUTH[1:8],L3))
    p=south+globalize(1,at_gate(1,'233/234'))
    define('03   T2 → 233 / 234',dep,'routeN',p,'国内出发，右转进入南指廊，正对跨楼连廊。',['T2 值机','国内安检','L3 向右','南指廊','233 / 234 登机口'])
    p=tohub+globalize(1,flat([(339,32),(340,51),(328,74),(327,84),(323,84)],L3)+flat([(323,84),(329,84),(340,105),(330,110)],L1))
    define('04   T2 → 46',dep,'routeN',p,'国内远机位，转至 L1 候车。远机位厅按功能区示意。',['T2 L4','国内安检','L3 分流','下至 L1','46–60 区域'])
    cross=south+globalize(1,flat([(234,-315.9),(215,-316.01)],L3))
    cross+=flat([(151,-301.96),(132,-301.96),(-132,-301.96),(-151,-301.96)],L3)
    cross+=globalize(-1,flat([(215,-316),(235,-316),(246,-316)],L3))
    define('05   文化长廊 → 130',trans,'routeC',cross+globalize(-1,flat([(251,-345)],L3)+at_gate(-1,'130')),'由 T2 的 233 号登机口对面进入空侧连廊，平层到 T1 南指廊。',['T2 L4 国内值机安检','T2 L3 南指廊','233 对面','三星堆文化长廊','T1 L3','130 登机口'])
    liftbranch=cross+globalize(-1,flat([(246,-280),(266,-270),(266,-263),(260,-263)],L3))
    p=liftbranch+globalize(-1,flat([(260,-263),(266,-263),(266,-279),(249,-300),(250,-346),(252,-391),(257,-399)],L4)+at_gate(-1,'145',L4))
    p[-1]=globalize(-1,[xyz(anchors(-1)['145'][0]-3.72*anchors(-1)['145'][1],L4)])[0]
    p.pop(-2)
    define('06   文化长廊 → 45',trans,'routeC',p,'连廊进入 T1 后上至 L4 的转换候机区。',['T2 L4','L3 南指廊','233 对面','三星堆文化长廊','T1 L3 → L4','29–45 区域'])
    p=liftbranch+globalize(-1,flat([(260,-263),(265,-263),(261,-251),(253,-247)],L1))
    define('07   文化长廊 → 27',trans,'routeC',p,'远机位跨楼，进 T1 后下到 L1。',['T2 L4','233 对面','三星堆文化长廊','T1 L3 → L1','27–28 区域'])
    train_start=globalize(1,flat([(356,-14),(339,-19),(339,-27),(333,-27)],L3)+flat([(333,-27),(338,-27)],B2))+flat([(341,-22),(341,-6),(277,-5)],B2)
    rail=flat([(277,-5),(270,-9.4),(237,-8),(209,-8.4),(187,-10),(177,-11.3),(-210,-85),(-220,-82)],B2)
    train_end=flat([(-278,-93),(-278,-106)],B2)+globalize(-1,flat([(275,-105),(270,-105)],B2)+flat([(270,-105),(276,-105),(300,-128)],L3))
    apm=tohub+train_start+rail+train_end
    p=apm+globalize(-1,flat([(315,-95),(330,-73),(353,-39),(366,-37.9),(377,-37.86),(385,-39.28),(405,-48),(436,-49),(452,-43),(500,-29)],L3)+at_gate(-1,'126'))
    define('08   APM → 126',trans,'routeC',p,'由 T2 前往 B2 捷运站，在 T1 回到 L3 去中指廊国内侧。',['T2 L4 值机安检','T2 L3','T2 B2 捷运','T1 B2','T1 L3','119–128 区域'])
    p=globalize(-1,s+flat(NORTH[1:10],L3)+flat([(293,511)],L3)+at_gate(-1,'101'))
    define('09   T1 → 101',intl,'routeI',p,'国际及地区出发，北指廊近机位例。',['T1 L4 · 13 号门','B 岛','出境手续','安检','下至 L3','北指廊 101'])
    p=globalize(-1,s+flat(MIDDLE[:4],L3)+at_gate(-1,'118'))
    define('10   T1 → 118',intl,'routeI',p,'国际及地区出发，前往中指廊。',['T1 L4 B 岛','出境手续','安检','下至 L3','中指廊 118'])
    p=globalize(-1,at_gate(-1,'114',L2,False)+flat([(259,359),(248,317),(254,254),(273,188),(304,128),(329,80),(335,37),(337,26),(353,24),(352,0),(314,0),(309,44)],L2)+egress(-1))
    p+=flat([(-172,13),(-125,13),(-68,13),(0,13)],L2)
    define('11   国际到达 → A1',intl,'routeA',p,'国际入境，抵达 T1 L2 后经入境查验、行李厅、海关及 A1 前往交通中心。',['114 廊桥','T1 L2','入境查验','行李提取','海关 · A1','GTC'])
    p=globalize(1,at_gate(1,'222',L2,False)+flat(MIDDLE[::-1],L2)+flat([(325,0),(309,0),(308,47)],L2)+egress(1))
    p+=flat([(169,13),(133,13),(82,13),(0,13)],L2)
    define('12   国内到达 → B2 出口',arr,'routeD',p,'T2 国内到达，L2 行李厅后走 B2 出口。B2 出口与地下二层含义不同。',['222 廊桥','T2 L2','行李提取','B2 出口','GTC'])
    p=globalize(-1,at_gate(-1,'130',L3,False)+flat([(254,-341),(245,-312),(246,-276),(250,-230),(267,-185),(299,-131),(301,-117),(278,-105),(270,-105)],L3))
    p+=train_end[:-3][::-1]+rail[::-1]+train_start[4:][::-1]+globalize(1,flat([(333,-27),(338,-27),(338,-17),(319,-16),(311,-47),(287,-51),(239,-51),(231,-55),(222,-55),(219,-40),(218,-5),(209,-4)],L2))
    p+=flat([(155,11),(96,11),(0,11)],L2)
    define('13   T1 国内到达 → T2',arr,'routeD',p,'T1 的国内到达旅客去 T2 提取行李。APM 站内升降位置示意。',['130 廊桥','T1 L3','APM 至 T2','T2 L2 行李提取','B1 出口','GTC'])
    p=globalize(1,flat([(230,-56),(222,-55),(218,-4),(209,-4)],L2))
    p+=flat([(167,11),(118,11),(0,11),(-118,11),(-167,11)],L2)
    p+=globalize(-1,flat([(209,0),(217,0),(221,43),(221,61),(225.0,69)],L2)+flat([(225.,102),(235,111),(237,88),(241,79),(242,41),(242,27)],L4))
    define('14   陆侧 T2 → GTC → T1',landroute,'routeL',p,'非隔离区换楼示例，行李厅出口经交通中心到 T1 出发大厅。',['T2 L2 迎客厅','GTC 公共区','T1 L2','扶梯上 L4','国际值机'])
    # Ground transfer flows. The stop at L1 and the rail separation are based on
    # the airport guide. Individual ticket barriers and lift positions are indicative.
    m='06  交通中心 · 地铁与高铁'
    def descend(side):
        x=9.*side+1.055
        return flat([(side*124.,13.),(side*48.,13.),(x,13.),(x,23.2)],L2)+flat([(x,36.),(x,45.)],.04)
    p=descend(1)+flat([(12.,56.),(12.,110.),(13.,120.),(13.,126.)],.04)+flat([(13.,139.),(13.,152.)],B1)
    define('15   T2 → 地铁 18 号线',m,'routeL',p,'GTC 连接廊到 L1 换乘大厅，经地铁闸机下到 B1 站台。',['T2 到达层','GTC L2','L1 换乘大厅','地铁入口','B1 地铁站台'])
    p=descend(-1)+flat([(-4.5,65.),(-4.5,110.),(-5.5,120.),(-5.5,126.)],.04)+flat([(-5.5,139.),(-5.5,152.)],B1)
    define('16   T1 → 地铁 19 号线',m,'routeL',p,'从 T1 迎客厅一侧下至换乘大厅，客流向 19 号线站台示例。',['T1 迎客厅','GTC L2','L1 换乘大厅','地铁入口','B1 地铁站台'])
    p=descend(1)+flat([(14.,47.),(31.6,47.),(31.6,238.),(25.3,241.),(25.3,252.),(26.31,259.),(26.31,264.)],.04)+flat([(26.31,287.9),(26.31,290.08),(29.,289.11)],B2)
    define('17   T2 → 高铁天府机场站',m,'routeC',p,'从 L1 东侧公共区前往国铁进站口。高铁进站和出站区分流，站台示意。',['T2 迎客厅','GTC L2','L1 高铁入口','检票区','B2 高铁站台'])
    p=flat([(-18.5,287.9)],B2)+flat([(-18.5,264.),(-25.3,252.),(-25.3,240.),(-31.6,236.),(-31.6,53.),(-24.,53.),(-24.,63.6)],.04)
    define('18   高铁抵达 → J 岛',m,'routeC',p,'从高铁站台另一端出站，沿 L1 前往 J 值机区。',['B2 高铁站台','高铁出站','L1 交通中心','J 自助值机区'])
    p=globalize(-1,s+flat([(337.,31.),(329.,57.),(330.,76.),(328.,85.),(321.,85.)],L3)+flat([(321.,85.),(328.,85.),(328.,107.),(320.,117.)],L1))
    define('19   T1 → 20',intl,'routeI',p,'按国际商业中庭导向牌补充的 20–26 远机位候机分支。具体垂直交通和登机厅范围按建筑空间估计。',['T1 值机','国际出发','商业中庭分流','下至候车区','20 号登机口'])
    p=flat([(-124.,13.),(-49.,13.),(-1.55,13.),(-1.55,-24.),(-1.55,-33.),(-1.55,-47.),(1.28,-54.),(9.824,-54.)],L2)
    define('20   GTC → 酒店托运',landroute,'routeL',p,'经二层南端连廊进酒店。四台自助设备按开业时公开报道复原，实际托运资格与开放情况以现场为准。',['T1 侧到达连廊','GTC 二层','机场酒店入口','左侧托运区'])
    p=flat([(124.,13.),(49.,13.),(1.55,13.),(1.55,-24.),(1.55,-33.),(1.55,-47.),(1.61,-58.),(-2.311,-65.812),(-10.327,-68.804)],L2)
    define('21   GTC → 云享酒店',landroute,'routeL',p,'从 T2 侧进酒店后右转至云享前台。大堂内部位置依据照片推测。',['T2 侧到达连廊','GTC 二层','机场酒店入口','云享前台'])
    from access_routes import extend
    extend()
    # Save a portable manifest including vertical transitions, stations and plan rings.
    table=dict(routes=D.paths,levels=FLOORS,
       legend={'routeN':'#08799e','routeI':'#ca7405','routeA':'#b14864','routeD':'#008165','routeL':'#7b56ba','routeC':'#02847c'},
       outline=[np.round(site(k,p),2).tolist() for k in [-1,1] for p in outlines(building.simplify(.48))],
       anchors={n:np.round(site(k,p),2).tolist() for k in [-1,1] for n,(p,v,ang,l) in anchors(k).items()})
    (ROOT/'docs'/'public_routes.json').write_text(json.dumps(table,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':
    airport_paths()
    for path in D.paths:
        print(path['name'],len(path['points']),round(np.linalg.norm(np.diff(path['points'],axis=0),axis=1).sum()))
