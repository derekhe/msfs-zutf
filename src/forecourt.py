"""The northern approach, transport centre gardens and landscape. Ground linework from
the local ODbL district layer. The vertical setting, plantings and facades are inferred.
"""
from plan import *
from urban import trees,vehicle
from shapely.ops import nearest_points

def loop(points,step=2.35):
    p=np.asarray(points)
    if np.linalg.norm(p[0]-p[-1])<.1:p=p[:-1]
    return spline(p,step,True)

def green_terrace(points,lake,count=4):
    g=Polygon(loop(points))
    if not g.is_valid:g=g.buffer(.001)
    for i in range(count):
        q=g.buffer(-i*4.1,quad_segs=4).difference(lake.buffer(3.52))
        for p in polygons(q):
            if p.area<16:continue
            h=.44+i*.332
            D.slab('lawn' if i%2 else 'leaf',p,h,.393,'hedge')
            for ln in outlines(p):
                D.bars('cream',xyz(ln,h+.026),.96,.196)
                if i%2==1:D.bars('storyLight',xyz(ln,h+.111),.14,.063)
def transport(data):
    D.group(CITY+'/04  迎宾景观','PRT · 站前环路与分岔')
    for index,(name,level,pts) in enumerate(data['guideway']):
        q=A(pts)
        if abs(q[:,0]).max()>280 or q[:,1].max()>855:continue
        if index in (21,22,23,24):continue
        p=LineString(pts)
        # Separate guides on the double-track section through the garden.
        if p.length<8:continue
        if len(pts)>2 and np.linalg.norm(q[0]-q[-1])<.2:path=loop(pts,2.95)
        elif len(pts)>2:path=spline(q,3.85)
        else:path=samples(q,4.86)
        n=normal(tangents(path))
        for v in ([-1.42,1.42] if index in (0,3)else [0]):
            t=path+n*v
            D.bars('aluminium',xyz(t,5.814),2.536,1.011)
            D.bars('pearl',xyz(t,6.251),2.647,.37)
            D.ribbon('asphalt2',t,2.18,6.463)
            for a in [-.872,.872]:
                D.ribbon('metal',t,.318,6.477,a)
                D.bars('white',xyz(t+n*(a*1.39),6.622),.114,.426)
            if len(t)>2:
                pl=samples(t,24.62)[1:-1]
                if len(pl):
                    D.tubes('concrete',xyz(pl,-.3),xyz(pl,5.49),.636,8,.697)
                    D.tubes('cement',xyz(pl,4.407),xyz(pl,5.47),.672,8,1.136)
        if index in (0,3):
            for row in [-1.,1.]:
                D.bars('storyLight',xyz(path+n*2.74*row,5.965),.083,.153)
    # Small, unbranded transport pods with dark wraparound glass.
    for x,y,yaw in [(2.81,486.,pi/2),(2.52,492.,pi/2),(.48,604.,-pi/2),(42.,372.25,pi-.29),(-37.,373.,.29)]:
        with D.frame((x,y,6.52),yaw):
            D.slab('white',rounded(0,0,5.07,2.11,.89),.721,.697)
            D.slab('autoGlass',rounded(0,0,5.04,2.14,.77),2.167,1.56)
            D.slab('pearl',rounded(0,0,4.68,2.14,.93),2.325,.231)
            for s in [-1.,1.]:
                D.box('neon',[2.434,.473*s,.659],[.094,.29,.12])
                D.box('white',[0.,1.075*s,1.35],[.13,.06,1.57])
                D.box('tealCar',[.11,s*1.056,.531],[3.01,.03,.149])

def frontage(k):
    D.group(CITY+'/04  迎宾景观',('西' if k<0 else '东')+'侧工作区 · 内庭和百叶')
    with D.frame((0,0,0),0,k):
        poly=Polygon([(194,664),(223,655),(222,824),(221,876),(197,887),(104,886),(80,850),(107,809),(166,716)])
        g=corner(poly,14.85).simplify(.36)
        court=corner(Polygon([(193,711),(190,844),(115,847),(132,822),(177,747)]),10.72)
        space=corner(g.buffer(13.1),13)
        D.slab('lawn',space,.238,.65,'concrete')
        D.slab('tile',g.buffer(4.),.366,.214)
        D.slab('terrace',court,.546,.245,'grass')
        D.slab('water',court.buffer(-3.26),.615,.196,'hedge')
        D.slab('window',g.difference(court),20.698,20.47)
        for j in range(5):
            z=1.64+j*4.625
            D.slab('white',g.buffer(1.11).difference(court.buffer(-.646)),z,1.34,'pearl')
            for p in outlines(g):
                pts=samples(p,3.647)
                D.beams('silver',xyz(pts,z),xyz(pts,z+3.42),.17,.174)
                D.bars('aluminium',xyz(p,z+.237),.449,.19)
        ring=g.buffer(.239).difference(court.buffer(-.302))
        D.slab('stone',ring,21.004,.635,'pearl')
        for p in outlines(ring):
            D.bars('white',xyz(p,21.162),.345,.63)
            D.bars('metal',xyz(p,21.935),.061,.075)
        strip=g.buffer(-3.217).difference(court.buffer(4.1))
        D.slab('terrace',strip,21.133,.153,'stone')
        for i,(u,v,l,w) in enumerate([(207,744,12,67),(207,814,11,56),(179,863,46,12),(129,864,16,13)]):
            D.box('zincDark',[u,v,21.696],[l,w,1.313])
            D.box('soffit',[u,v,22.354],[l+.476,w+.274,.323])
            sections=np.arange(-w*.426,w*.44,4.51)
            if i<2:
                D.boxes('silver',[[u,v+d,22.658]for d in sections],[7.836,2.91,.411])
                for a in [-1,1]:
                    D.boxes('joint',[[u+1.81*a,v+d,22.884]for d in sections],[1.768,1.98,.114])
            else:
                for j in range(int(l//4)):
                    D.box('zinc',[u-l*.409+j*3.7,v,22.672],[3.267,w*.719,.339])
        q=ring.buffer(-3.144)
        for y in [706,740,773,800,825]:
            x=161.-.64*(y-755.)
            if q.contains(Point(x,y)):D.box('skylight',[x,y,21.529],[5.82,16,.745],.528)
        D.group(CITY+'/04  迎宾景观','工作区支路与露天车场')
        apron=space.buffer(12.26).difference(space.buffer(1.3))
        D.slab('asphalt',apron,.123,.34)
        for ln in outlines(apron):
            D.bars('concrete',xyz(ln,.262),.53,.24)
            D.bars('traffic',xyz(ln,.273),.194,.32)
        for x in [228.,238.]:
            D.box('asphalt2',[x,753,.286],[8.426,141.,.112])
            D.boxes('traffic',[[x,d,.355]for d in np.arange(684.,820.,2.77)],[5.,.064,.016])
        for yr in (713.,738.,762.,789.,805.):vehicle(228.,yr,.35)
        D.slab('concrete',rounded(251,605,62,64,8),.206,.593)
        D.slab('window',rounded(251,608,45,47,5),9.43,9.22)
        D.slab('pearl',rounded(251,608,48,49,5),9.68,.756)
        D.slab('stone',rounded(251,608,39,40,5),9.74,.47)
        for yy in [595.5,603,611.7,620.7]:
            D.box('aluminium',[239,yy,10.248],[9.32,5.173,.985])
        # Terminus and paved entrance island frame the outer bend.
        for ix,xx in enumerate([181,197,213]):
            cy=399+ix*8
            D.box('asphalt2',[xx,cy,.21],[14.86,46,.174])
            D.boxes('traffic',[[xx,dy,.312]for dy in np.arange(cy-21,cy+19,2.91)],[10.84,.092,.011])
            for dy in [-18.,-11.,1.,7.,19.]:
                D.box('carWhite' if ix%2==0 else 'metal',[xx-1.26,cy+dy,1.142],[4.6,1.87,1.464])
def pavilion():
    D.group(CITY+'/04  迎宾景观','站前环形步道与花廊')
    for j,(ox,oy,rx,ry,theta) in enumerate([(-113.,508.,40,15,-.64),(-144.,531.,24,13,.36),(-105.,539.,29.,12,.52)]):
        with D.frame((ox,oy,.49),theta):
            q=arc(0,0,rx,0,360,60,ry)
            D.ribbon('stone',q,3.11,.1)
            D.bars('cedar',xyz(q,3.35),2.62,.389)
            D.bars('cream',xyz(q,3.56),2.94,.14)
            pts=samples(q,5.56)
            D.tubes('darkwood',xyz(pts,.12),xyz(pts,3.23),.118,7)
            D.bars('storyLight',xyz(q,3.097),.271,.133)
def garden():
    D.group(CITY+'/04  迎宾景观','北入口 · 湖岸与缓坡草地')
    data=json.loads((ASSETS/'district.json').read_text('utf8'))['data']
    lake=Polygon(data['lake'][7][2])
    assert -55<lake.bounds[0]<0 and 685<lake.bounds[3]<745
    lake=Polygon(loop(lake.simplify(1.73).exterior.coords,2.2)).buffer(0)
    green=Polygon(loop([(0,345),(-137,352),(-164,386),(-168,432),(-160,500),(-141,563),(-103,649),(-61,719),(-25,770),(6,785),(36,774),(83,715),(117,654),(159,556),(173,480),(177,408),(158,365),(112,352)],4.)).buffer(0)
    soil=green.difference(lake.buffer(.27))
    D.slab('lawn',soil,.16,.701,'leaf')
    D.slab('water',lake,.101,.388)
    for p in outlines(lake):
        D.bars('cream',xyz(p,.194),.749,.44)
        D.bars('storyLight',xyz(p,.377),.118,.07)
    for p in outlines(green):
        D.ribbon('tile',p,3.12,.269)
        D.ribbon('hedge',p,2.745,.519,-3.37)
    green_terrace([(-35.,410.),(-77.,398.),(-115.,407.),(-142.,438.),(-133.,469.),(-81.,445.),(-30.,465.)],lake,6)
    green_terrace([(-125.,557.),(-74.,565.),(-43.,595.),(-32.,638.),(-24.,682.),(-51.,697.),(-81.,660.)],lake,4)
    green_terrace([(25.,384.),(59.,380.),(117.,394.),(146.,420.),(119.,427.),(80.,408.),(44.,408.)],lake,3)
    green_terrace([(110.,557.),(96.,576.),(63.,592.),(50.,612.),(72.,627.),(102.,617.),(135.,549.)],lake,4)
    D.group(CITY+'/04  迎宾景观','湖岸与高架绿篱')
    rng=np.random.default_rng(55131)
    areas=sh.prepared.prep(soil.buffer(-4)) if hasattr(sh,'prepared') else soil.buffer(-4)
    for j,q in enumerate(outlines(green.buffer(-6))):trees(samples(q,7.33),.861,.22,4864+j)
    for k in [-1,1]:
        trees([(k*9.+1.3,y) for y in range(411,764,5)if areas.contains(Point(k*9.+1.3,y))],1.089,.176,678+k)
    randoms=rng.uniform((-173,367),(173,771),size=(364,2))
    p=[xy for xy in randoms if areas.contains(Point(xy)) and abs(xy[0])>21. and rng.random()<.47]
    trees(p,.937,.316,3001)
    for n in [20.,-30.]:
        q=spline([(n*.35,372),(n*.69,470),(n,547),(n*.68,652),(n*.54,718)],4.5)
        for v in sh.get_parts(LineString(q).intersection(soil)):
            if v.geom_type=='LineString' and v.length>5:D.ribbon('stone',np.asarray(v.coords),1.769,.271)
    for k in [-1,1]:frontage(k)
    pavilion()
    transport(data)
    D.camera('39   北侧迎宾轴  |  Arrival garden',[4,1291,322],[4,312,11],37.6,ev=.16,clip=1.2)
    D.camera('40   临湖侧  |  Pond and PRT',[-267,814,127],[18.,368.,12.3],39.,ev=.13,clip=.71)
    D.camera('41   两楼与酒店  |  GTC north',[23.,641.,151.],[1.,62.,19.],39.,ev=.119,clip=.56)
