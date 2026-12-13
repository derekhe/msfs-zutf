"""Ground transport centre. Public-route study, not a surveyed station plan.
Metro alignment from open map centre lines. CR station angle from public project coverage.
"""
from plan import *
from transit import escalator,guard,board,lift
F=.04
MET=[(-4.5,'19'),(12.,'18')]
def gallery_void():
    return rounded(0.,146.6,76.,246.8,3.2)
def holes():
    return sh.union_all([rect(x-2.14,a,x+2.14,a+13.24) for x,_ in MET for a in (126.,182.)]+
        [rect(23.16,263.78,27.44,288.1),rect(-21.64,263.8,-17.36,288.1)])
def floor_trim():
    # Exposed porcelain joints and terrazzo guide strips.
    for x in (-34.,-28.8,-20.1,20.1,28.8,34.):
        D.box('blackstone',[x,151.,F+.006],[.145,236.8,.009])
    for y in (45.,89.,106.,119.,156.,172.,209.,229.,243.):
        D.box('blackstone',[0.,y,F+.009],[73.2,.137,.012])
    for s in (-1,1):
        D.box('granite',[s*32.,149.,F+.007],[5.3,227.84,.012])
        D.boxes('stone',[[s*32.,y,F+.019]for y in np.arange(36.,262.,2.54)],[5.3,.061,.009])
        D.boxes('brass',[[s*31.6+a,149.,F+.019]for a in [-.094,0,.094]],[.052,227.84,.012])
        for y in np.arange(38.,267.,12.25):
            for x in (19.45,35.85):
                D.post('plaster',s*x,y,F,12.5,.744,22,.804)
                D.post('silver',s*x,y,F+.006,F+.218,.788,22)
                D.post('white',s*x,y,11.46,12.51,.79,22,1.69)
                D.post('linear',s*x,y,11.65,11.713,1.028,22,1.114)
        D.box('wall',[s*28.,151.,12.308],[19.89,244.,.4])
        D.boxes('linear',[[s*x,150.,12.061] for x in (22.,23.4,30.,34.05)],[.21,238.,.112])
        for y in (108.,205.):
            for dx in range(5):
                D.box('oak',[s*(27.+dx*1.784),y,11.94],[.238,146.,.284])
        for x in [4.6,12.,19.2]:
            for y,l in [(56.,65.),(260.,21.)]:
                D.box('linear',[s*x,y,12.415],[.331,l,.134])
        for y in np.arange(48.,252.,45.5):
            D.light('GTC · 柱廊',[s*28.5,y,11.6],[s*27.87,y,0],3350,32.,(.94,.96,1.),9.4)
def turnstiles(x,y,n=9,rail=False):
    # Gate leaves are shown open on the walking axis.
    for j in range(n+1):
        u=x+(j-n*.5)*1.19
        z=F
        D.box('metal',[u,y,z+.506],[.23,1.64,1.011])
        D.box('aluminium',[u,y,z+.508],[.276,1.39,.925])
        D.box('navy',[u,y,z+.998],[.287,1.681,.083])
        D.box('silver',[u,y,z+1.067],[.263,1.551,.044])
        for a in (-1,1):
            D.box('joint',[u,y+a*.545,z+1.111],[.217,.26,.061])
            D.box('glowIce',[u,y+a*.547,z+1.148],[.153,.19,.013])
            D.box('neon',[u,y+a*.831,z+.841],[.118,.024,.076])
            D.box('silver',[u,y+a*.836,z+.407],[.17,.032,.57])
        if rail:
            D.box('navy',[u,y,F+1.392],[.213,.164,.714])
            D.box('glowIce',[u,y-.09,F+1.591],[.172,.041,.252])
def kiosk(x,y,front):
    with D.frame([x,y,F],pi if front==1 else 0):
        D.box('blackstone',[0,0,.093],[.722,.759,.163])
        D.box('white',[0,0,.707],[.66,.727,1.166])
        D.box('slate',[0,-.374,.801],[.49,.04,.288])
        D.box('slot',[0,-.396,.843],[.386,.029,.072])
        D.box('jade',[0,-.412,.832],[.267,.017,.024])
        D.box('navy',[0,-.215,1.429],[.658,.129,.568])
        D.label([0,-.286,1.439],[0,-1],.608,.471,'自助值机|Self check-in','blue')
        D.box('ice',[0,-.24,1.748],[.65,.074,.049])
        D.box('glowIce',[0,-.289,1.748],[.577,.031,.029])
        D.box('pearl',[0,-.401,1.063],[.736,.319,.058])
def checkin():
    D.group(CITY+'/02  GTC','J · K   |   陆侧自助值机')
    for s,mark in [(-1,'J'),(1,'K')]:
        x=s*23.7
        for y in (65.,78.):
            for i in range(-3,4):kiosk(x+i*1.13,y,-1)
            board([x,y-.54,3.1],[0,-1],7.47,.711,mark+'    自助值机   |   Self Check-in','gate',suspend=8.44,both=True)
        for i in range(-3,4):
            u=x+i*1.23
            D.box('metal',[u,90.,F+.288],[1.14,4.47,.55])
            D.box('rubber',[u,90.,F+.602],[1.038,4.34,.131])
            D.box('pearl',[u,91.,F+1.455],[1.213,.332,1.681])
            D.box('navy',[u,90.8,F+1.779],[1.124,.1,.89])
            D.label([u,90.724,F+1.77],[0,-1],1.041,.71,'GTC  '+mark+str(i+4),'desk')
        D.box('walnut',[x,92.21,F+1.34],[9.05,2.3,2.66])
        board([x,91.,3.78],[0,-1],8.56,.953,mark+'    自助行李托运|Self Bag Drop','gold',suspend=7.95)
        for y in [65.,88.]:
            D.box('white',[s*17.643,y,F+2.016],[.75,1.02,4.01])
            D.box('navy',[s*17.643,y,F+3.23],[1.24,1.28,1.76])
            for a in (-1,1):D.label([s*17.643,y+a*.657,F+3.236],[0,a],1.14,1.53,mark,'gold')
        for x0 in [x-4.62,x+4.62]:
            yy=np.arange(56.8,65.,2.06)
            D.tubes('silver',xyz(np.column_stack((yy*0+x0,yy)),F),xyz(np.column_stack((yy*0+x0,yy)),F+.94),.038,6)
            D.box('blue',[x0,yy.mean(),F+.875],[.042,float(np.ptp(yy)),.091])
def platforms():
    D.group(CITY+'/02  GTC','B1  |  地铁 18、19 号线')
    for x,n in MET:
        D.slab('floor',rect(x-3.68,56.,x+3.68,256.),B1,.47,'stone')
        D.box('asphalt',[x,156.,B1-1.01],[15.7,201.,.39])
        for s in [-1,1]:
            D.box('wall',[x+s*7.87,156.,B1+1.976],[.2,201.,6.92])
            D.box('jetglass',[x+s*3.52,156.,B1+1.749],[.081,199.,3.5])
            D.box('pearl',[x+s*3.53,156.,B1+4.016],[.41,199.,1.972])
            D.box('navy',[x+s*3.46,156.,B1+3.027],[.32,199.,.74])
            D.box('gold',[x+s*2.97,156.,B1+.018],[.177,199.,.028])
            D.box('jade' if n=='18' else 'ice',[x+s*3.26,156.,B1+3.472],[.13,199.,.17])
            D.boxes('metal',[[x+s*3.52,y,B1+1.44]for y in np.arange(57.,256.,2.113)],[.135,.118,2.86])
            for y in range(66,251,16):
                D.label([x+s*3.286,y,B1+3.03],[-s,0],9.73,.662,n+'号线   天府机场1号2号航站楼|Terminal 1 & 2 of Tianfu International Airport','gate')
            D.box('linear',[x+s*2.56,156.,-1.12],[.27,199.,.115])
            D.box('pearl',[x+s*3.,156.,-.977],[1.73,199.,.19])
            for a in [-.7175,.7175]:
                D.box('joint',[x+s*5.49+a,156.,B1-.754],[.13,201.,.166])
        top=rect(x-2.17,56.,x+2.17,256.)-holes()
        D.slab('pearl',top,-.867,.189,'plaster')
        for y in (86.,111.,158.,212.,241.):
            D.light('地铁 · 柱间照明',[x,y,-1.21],[x,y,B1],2960,5.7,(.89,.964,1.),26.)
            if y in (111.,158.,212.):
                board([x,y,B1+3.437],[0,-1],5.6,.783,'↑  出口   Exit   |  交通中心   GTC','way',suspend=1.089,both=True)
        for y in (126.,182.):
            escalator([x,y,F],[x,y+13.,B1],4.02)
            for side in (-1,1):guard([(x+side*2.13,y),(x+side*2.13,y+13.17)],F)
            guard([(x-2.14,y+13.19),(x+2.14,y+13.19)],F)
            board([x,y-.56,F+3.52],[0,-1],5.47,.849,'↓  '+n+' 号线|Line '+n,'metro',suspend=8.6,both=True)
        for y in (110.,210.):
            turnstiles(x,y)
            board([x,y,3.54],[0,-1],10.74,1.021,'地铁  '+n+' 号线  |  Metro    Line '+n,'metro',suspend=8.35,both=True)
        for s in [-1,1]:
            guard([(x+s*5.445,110.),(x+s*5.445,210.)],F)
        if n=='18':
            D.camera('65   地铁站台  |  Line 18',[x+1.35,146.,B1+1.66],[x+1.2,159.,B1+2.52],21.,clip=.08,ev=.41)
    # The underground railway crosses the metro at about 55 degrees. Only the public
    # portion of the station, not a model of its full line or service spaces.
    D.group(CITY+'/02  GTC','B2  |  高铁站台与候车区')
    ang=radians(-35.)
    with D.frame([3.,286.,B2],ang):
        D.box('metal',[0,0,-1.2],[438.,52.,.47])
        for y in [-14.,14.]:
            D.box('granite',[0,y,-.267],[433.,12.6,.534])
            # Omit the roof only at the descending stair voids.
            openings=[]
            for s in (-1.,1.):
                cx=25.3 if s>0 else -19.5
                pts=np.asarray(rect(cx-2.27,263.76,cx+2.27,288.23).exterior.coords)
                openings.append(Polygon((pts-[3.,286.])@np.array([[cos(ang),-sin(ang)],[sin(ang),cos(ang)]])))
            D.slab('wall',rect(-215.5,y-8.5,215.5,y+8.5)-sh.union_all(openings),5.,.399)
            for side in [-1,1]:
                D.box('silver',[0,y+side*6.14,3.75],[433.,.31,1.39])
                D.box('jetglass',[0,y+side*6.14,1.55],[433.,.117,3.1])
                D.box('marker',[0,y+side*5.51,.031],[433.,.166,.055])
                D.box('linear',[0,y+side*4.01,4.52],[431.,.27,.094])
                D.boxes('aluminium',[[u,y+side*6.11,1.54]for u in np.arange(-215.,216.,2.024)],[.138,.18,3.101])
                for u in range(-203,210,19):
                    D.label([u,y+side*5.936,3.623],[0,-side],8.9,.796,'天府机场  |  Tianfu Airport','blue')
            for u in [-133.,-46.,46.,133.]:
                D.light('高铁 · 站台',[u,y,4.4],[u,y,.1],3350,84.,(.88,.947,1.),10.)
            for u in range(-190,207,25):D.post('plaster',u,y,0.,4.69,.46,12)
    # Two distinct directions for trains and exiting travellers.
    for side in (-1,1):
        x=25.3 if side>0 else -19.5
        escalator([x,264.,F],[x,287.9,B2],4.006)
        for sign in (-1,1):guard([(x+2.133*sign,264.),(x+2.133*sign,288.)],F)
        guard([(x-2.133,288.),(x+2.133,288.)],F)
        x=side*25.3
        turnstiles(x,245.5,7,True)
        board([x,245.25,3.79],[0,-1],9.5,1.086,'进站口  |  Entrance' if side>0 else '出站口  |  Exit','blue',suspend=7.9,both=True)
    D.box('pearl',[0,245.,2.65],[39.,.33,5.38])
    D.box('blue',[0,244.8,4.61],[39.1,.33,1.36])
    D.label([0,244.596,4.64],[0,-1],15.4,1.19,'天府机场站    Tianfu Airport Railway Station','blue')
    for x in np.arange(-15.,17.,3.64):
        D.box('serviceGlass',[x,244.752,2.166],[3.57,.27,2.69])
        D.box('stone',[x,244.175,.77],[3.57,1.08,1.05])
        D.label([x,244.552,3.262],[0,-1],3.31,.434,'铁路服务    Railway','blue')
def entrance(base):
    D.group(CITY+'/02  GTC','换乘大厅  |  GTC  L1')
    upper=gallery_void()
    D.slab('floor',base-upper,L2,.65,'pearl','plaster')
    D.slab('floor',base-holes(),F,.38,'cement')
    for p in outlines(upper):
        for q in sh.get_parts(LineString(p).difference(rect(-14.8,19.,14.8,25.5))):
            if q.length>.1:guard(list(q.coords),L2)
    for p in [[(-14.8,23.18),(-11.19,23.18)],[(-6.82,23.18),(6.82,23.18)],[(11.19,23.18),(14.8,23.18)]]:guard(p,L2)
    for s in (-1,1):
        x=s*9.
        escalator([x,23.2,L2],[x,36.,F],4.22)
        board([x,21.92,L2+3.33],[0,-1],7.22,1.06,'↓   地铁    高铁   |   Metro    ·    Railway','way',suspend=2.44)
        board([x,36.51,F+3.69],[0,1],7.76,1.04,'↑  航站楼   T1  ·  T2  |  Terminals   ·   Arrivals','way',suspend=8.193)
        D.label([x,36.42,F+3.69],[0,-1],7.76,1.04,'↑  地铁    高铁    国内值机   |   Metro   ·   Railway   ·   Check-in','way')
        for x0 in (-2.081,2.081):D.beams('pearl',[x+x0,23.2,L2-.17],[x+x0,36.,F-.17],.14,.51)
        D.box('plaster',[s*42.,150.,4.58],[8.,228.,.48])
        for y in range(42,265,17):
            D.box('walnut',[s*41.01,y,2.012],[.18,15.876,4.01])
            D.box('window',[s*40.78,y,1.72],[.313,15.238,3.33])
            D.box('linear',[s*40.35,y,3.91],[.083,15.52,.124])
        for y in (54.,102.,188.,230.):
            board([s*30.9,y,3.816],[0,-1],9.73,1.069,'↑   高铁    Railway    ·   P'+str(1 if s<0 else 2)+'   停车楼|Metro    地铁 18 · 19 号线','way',suspend=7.68)
    floor_trim()
    checkin()
    platforms()
    for y in (54.,91.,155.,209.,243.):
        D.light('GTC · 中轴',[0,y,11.82],[0,y,F],4480,28.,(.92,.96,1.),31.)
    D.camera('62   换乘大厅  |  GTC mezzanine',[3.22,21.93,L2+1.73],[2.54,74.8,3.92],25.,ev=.87)
    D.camera('63   地铁换乘  |  Metro concourse',[.53,91.67,1.72],[1.94,131.,5.27],23.,ev=.68)
    D.camera('64   自助值机  |  GTC K island',[16.54,54.22,1.714],[23.11,68.,2.402],24.11,ev=.97)
    D.camera('66   空铁换乘  |  Railway foyer',[20.49,228.9,1.721],[7.37,245.75,2.94],20.,ev=.86)
