"""Floor plates, transfer voids, baggage reclaim, and vertical transitions."""
from plan import *
from transit import board,guard,escalator,lift
from envelope import anchors,door_data
from urban import trees
from functools import lru_cache
def cores(k):
    a=[(333,-27,[-2,2,3],'APM  捷运'),(323,84,[1,3],'46–60  ↓')] if k>0 else [(270,-105,[-2,3],'APM  捷运'),(260,-263,[1,3,4],'27–45  ↕'),(321,85,[1,3],'20–26  ↓')]
    return a+[(227,-51,[2,4],'出发 / 到达'),(227,51,[2,4],'出发 / 到达')]
def voids(k,l):
    return sh.union_all([rect(x-2,y-2.13,x+2,y+2.13) for x,y,lv,t in cores(k) if min(lv)<l<=max(lv)])
def apron_void(k):
    out=[]
    for v in (-1,1):
        vs=np.linspace(58,102 if k>0 else 78,22)*v
        out.append(Polygon([*zip(wallfront(vs)+1.3,vs),[230.,vs[-1]],[230.,vs[0]]]))
        if k<0:
            # The T1 approach from doors 12 and 15 must pass beside, not
            # through, the escalator well. Keep both moving flights open.
            out.append(rect(223.18,min(77*v,102*v),228.638,max(77*v,102*v)))
    return sh.union_all(out)
@lru_cache(None)
def plates(k):
    # Most wings have L2 arrivals and L3 departure. The T1 south swing gates
    # also have a separate passenger gallery on L4.
    f1=ground.difference(voids(k,1))
    f2=building.difference(voids(k,2))
    f3=building.difference(rect(177,-95,312,95)).difference(voids(k,3))
    if k<0:
        f3=f3.union(rect(251,-112,317,-94)).difference(voids(k,3))
    core=rect(193,-174,340,174).intersection(building)
    core=core.difference(rect(338,-14,365,14)).difference(apron_void(k))
    if k<0:
        # Keep the international core distinct from the domestic upper pier.
        wing=building.intersection(rect(208,-650,376,-178))
        core=core.union(wing).difference(voids(k,4))
    return {1:f1,2:f2,3:f3,4:core.difference(voids(k,4))}
PARKED_SHUTTLES=(22,25,27,48,51,57,59)
@lru_cache(None)
def bus_data(k):
    # Space the exterior portals along the curb. Projecting a set of points
    # from outside to their nearest point would collapse multiple bays.
    row=[(46+i,103.81+9.93*i)for i in range(7)]+[(53+i,-102.83-9.47*i) for i in range(8)] if k>0 else [(27,-247.),(28,-280.)]+[(20+i,105.26+9.87*i)for i in range(7)]
    result=[]
    ring=building.exterior
    for n,y in row:
        p=LineString([(160.,y),(740.,y)]).intersection(building)
        x=p.bounds[0] if n in (27,28) else p.bounds[2]
        door=A([x,y])
        station=ring.project(Point(door))
        axis=unit(normal(A(ring.interpolate(station+2).coords[0])-ring.interpolate(station-2).coords[0]))
        if not building.covers(Point(door+axis*4.)):axis=-axis
        result.append((n,door,axis))
    return result
def floors(k):
    group(k,ARR,'L2 · 进港层楼板')
    P=plates(k)
    D.slab('floor',P[2],L2,.45,'pearl','plaster')
    group(k,BOARD,'L3 · 候机与抵达通道')
    D.slab('floorWarm',P[3],L3,.48,'white','plaster')
    group(k,DEP,'L4 · 办票层与挑台')
    D.slab('floor',P[4],L4,.55,'white','plaster')
    for p in outlines(apron_void(k)):
        for line in sh.get_parts(LineString(p).difference(rect(223,-103.,228.8,103.))):
            if line.length>.1:guard(list(line.coords),L4)
    for side in [-1,1]:
        guard([(340,side*14),(340,side*173)],L4)
        guard([(213,side*174),(340,side*174)],L4)
        guard([(338,side*14),(338,side*10.35)],L4)
    group(k,MOVE,'核心筒 · 客梯')
    for x,y,lv,cap in cores(k):
        lift(x,y,FLOORS[lv[0]],FLOORS[lv[-1]],[FLOORS[l] for l in lv],cap)
    group(k,MOVE,'L4 → L3  ·  办票厅下行')
    for y in [-8.23,-2.85,2.85,8.23]:
        escalator([338,y,L4],[350.5,y,L3],4.23)
    for y1,y2 in [(-14.,-10.35),(-6.11,-4.96),(-.74,.74),(4.96,6.11),(10.35,14.)]:
        guard([(338,y1),(338,y2)],L4)
    # Two escalator banks in the double-height arrivals void, directly into the check-in hall.
    for sign in (-1,1):
        escalator([225.9,sign*69.,L2],[225.9,sign*102.,L4],4.68)
    group(k,ARR,'公共区 · 支柱')
    for u in [230.,268.,303.]:
        vs=[-138,-104,-60,60,104,138] if u!=268 else [-134.,-61.,61.,134.]
        p=[[u,y] for y in vs]
        D.tubes('white',xyz(p,L2),xyz(p,L4-.58),.654,14)
        D.tubes('silver',xyz(p,L2),xyz(p,L2+.24),.71,14)
    for j,g in enumerate([building.exterior,*building.interiors]):
        p=np.asarray(g.coords)
        # Soft cut-off lighting on the arrivals gallery.
        pts=samples(p,4)
        if j==0:
            pt=pts
            keep=np.linalg.norm(pt[1:]-pt[:-1],axis=1)>1.
            D.beams('linear',xyz(pt[1:][keep],L3-.61),xyz(pt[:-1][keep],L3-.61),.097,.067)
    from piers import seating
    from hall import queue
    from ground_service import shuttle
    group(k,CORE,'远机位候机厅 · 功能区')
    # The gates share a column-free circulation strip running parallel to the
    # curb. Recessed luminaires follow the curvature of each individual bay.
    areas=[]
    for n,p,axis in bus_data(k):
        with D.frame([*p,0.],atan2(axis[1],axis[0])):
            width=12.6 if n not in (27,28)else 18.4
            t=normal(axis)
            areas.append(Polygon([p+axis*x+t*y for x,y in ((.6,-10.),(28.,-11.),(28.,11.),(.6,10.))]))
            D.box('metal',[.462,0,3.972],[.453,7.381,1.191])
            D.box('joint',[.59,0,3.463],[.64,7.534,.35])
            D.box('linear',[.814,0,3.282],[.061,6.821,.044])
            board([.984,0,4.053],[1,0],6.323,.907,str(n)+'    登机口  |  Boarding gate','gate')
            D.label([.225,0,3.816],[-1,0],6.384,.979,str(n)+'  摆渡车 |  Shuttle bus','blue')
            D.boxes('silver',[[.488,y,1.662]for y in [-3.393,-1.731,-1.334,1.334,1.73,3.393]],[.153,.108,3.438])
            D.box('silver',[.484,0,3.196],[.152,6.822,.118])
            for sign in (-1,1):
                # Paired open sliding doors with safety bands and a recessed guide track.
                D.box('silver',[.484,sign*2.363,.21],[.152,2.081,.359])
                D.box('jetglass',[.584,sign*2.029,1.649],[.022,1.31,3.065])
                D.box('metal',[.603,sign*1.397,1.649],[.052,.046,3.092])
                D.box('linear',[.613,sign*1.394,2.769],[.041,.059,.422])
                for z in (1.017,1.164):D.box('marker',[.632,sign*2.372,z],[.039,2.067,.036])
                D.boxes('white',[[.653,sign*y,1.09]for y in np.arange(1.42,3.38,.17)],[.03,.09,.037])
            D.box('metal',[.063,0,.005],[1.12,2.667,.056])
            D.boxes('slate',[[x,0,.033] for x in (.438,.57)],[.025,2.582,.013])
            D.box('pearl',[-1.681,0,4.662],[4.71,7.83,.241])
            D.box('linear',[-3.872,0,4.507],[.091,6.584,.089])
            if n in PARKED_SHUTTLES:
                # The vehicle is inside the apron service road, outside the
                # loading bridge footprints. The door faces the passenger curb.
                saved=D.coll,D.part
                group(k,CORE,'静态摆渡示例')
                with D.frame([-4.744,2.264,-.053],pi*.5):
                    shuttle(1400+n,boarding=True)
                    if n==48:
                        D.camera('125   摆渡车内  |  Apron bus',[-4.795,-.174,1.722],[4.795,.205,1.338],18.,clip=.067,ev=.72)
                        D.camera('126   站台接驳  |  Curb boarding',[2.627,-4.184,1.573],[-.657,-1.28,1.442],21.8,clip=.071,ev=.52)
                        D.camera('127   候车区外  |  Gate 48',[-.177,-1.338,1.583],[-2.79,-10.892,2.724],19.1,clip=.099,ev=.51)
                D.group(*saved)
                D.box('marker',[-7.076,2.264,-.025],[.111,15.519,.016])
                D.boxes('marker',[[-4.766,y,-.024]for y in (-5.438,9.962)],[4.62,.108,.015])
            D.box('tile',[2.205,0,.038],[3.481,6.788,.031])
            D.boxes('metal',[[x,0,.054] for x in np.arange(.71,3.922,.083)],[.012,6.745,.006])
            # Document desk with monitor, scanner and a low transaction shelf.
            D.box('blackstone',[5.12,3.12,.172],[.926,2.217,.315])
            D.box('white',[5.12,3.12,.65],[1.04,2.28,.995])
            D.box('slate',[5.604,3.12,.81],[.174,2.305,.666])
            D.box('oak',[5.12,3.12,1.193],[1.19,2.389,.111])
            D.box('linear',[5.669,3.12,1.117],[.027,2.23,.021])
            D.label([5.71,3.12,.84],[1,0],1.597,.448,'GATE   '+str(n),'gate')
            D.box('navy',[5.186,3.52,1.544],[.093,.634,.389])
            D.box('metal',[5.187,3.52,1.357],[.16,.13,.226])
            D.box('metal',[5.173,2.487,1.325],[.405,.325,.158])
            D.box('neon',[5.173,2.487,1.405],[.216,.198,.011])
            D.post('silver',5.05,4.303,.033,2.58,.042,9)
            board([5.05,4.303,2.326],[1,0],.991,.816,str(n),'gold',both=True)
            with D.frame([0.,0.,.045]):queue(4.428,-2.47,6.238,3,1.65)
            # Benches are interrupted by the 4 m cross-aisle at every gate.
            for x in [12.876,15.646,18.412,21.188]:
                for side in (-1,1):
                    with D.frame([x,side*3.542,.032]):seating(4)
            for sign in [-1,1]:
                y=sign*4.103
                D.post('silver',9.522,y,.03,.17,.436,12)
                D.post('pearl',9.522,y,.165,.744,.431,12,.527)
                D.post('soil',9.522,y,.741,.772,.501,12)
                trees([[9.522,y]],.29,.765,333+8*n+sign)
            # Opal baffles and narrow air diffusers, with small spans to
            # prevent overlaps on the inside of the bend.
            D.boxes('soffit',[[x,0,4.934]for x in np.arange(1.231,23.9,.83)],[.789,width-.741,.113])
            for x in [2.11,6.796,11.482,16.168,20.854]:
                D.box('mullion',[x,0,4.75],[.373,width-.98,.256])
                D.box('linear',[x,0,4.593],[.224,width-1.027,.076])
                D.box('bronze',[x+.374,0,4.713],[.101,width-.818,.301])
                D.box('bronze',[x-.374,0,4.713],[.101,width-.818,.301])
            for x in (5.06,17.4):
                D.light(tn(k)+' · 候车厅',[x,0,4.505],[x,0,.24],1065.,8.6,(1.,.931,.845),7.4)
            if n in (21,24,27,28,47,50,54,57,59):
                board([11.561,.02,3.584],[1,0],4.97,.947,
                      '↓    '+str(n)+'    远机位登机口|Bus gate','way',suspend=1.03)
            if n==48:
                D.camera('97   远机位候车口  |  Bus gate',[15.371,-1.603,1.641],[1.123,.722,2.06],29.3,clip=.128,ev=.649)
                D.camera('98   首层候车厅  |  Bus hall',[10.887,-3.68,1.889],[4.021,9.58,2.173],22.2,clip=.12,ev=.556)
                D.camera('99   登机口核验台  |  Desk',[8.712,.75,1.58],[4.491,2.64,1.734],25.6,clip=.1,ev=.564)
            if n==57:
                D.camera('100   末班摆渡车  |  Night transfer',[11.571,-7.152,1.48],[3.391,.124,1.896],25.6,clip=.109,ev=.576)
    D.slab('floor',rect(278.,-85.,351.,111.).union(sh.union_all(areas)).intersection(building.buffer(-.403)).difference(voids(k,1)),.032,.019)
    group(k,MOVE,'轨道轮廓及地下基座')
    for x,y,lv,cap in cores(k):
        if min(lv)<0:
            D.box('floor',[x+2.,y,B2-.22],[11.,9.,.44])
from reclaim import belt as carousel
def reclaim(k):
    group(k,ARR,'行李岛 · 循环带')
    ys=[-102.,-85.,-68.,-34.,-17.,17.,34.,68.,85.,102.]
    for i,v in enumerate(ys):
        carousel(269.,v,i+11 if k==1 else 10-i,47. if abs(v)>60 else 54.)
    from reclaim import desks,welcome
    desks(k)
    if k>0:welcome()
    group(k,ARR,'行李提取 · 导向与顶光')
    for y in [-116.,-51.,0.,51.,116.]:
        for delta in [-4.15,4.15]:
            D.box('linear',[271,y+delta,L2+5.894],[78.,.117,.06])
        D.light(tn(k)+' · 行李厅',[272,y,L2+5.56],[273,y,L2],2137,61,(1,.965,.916),9.)
    # Slatted soffit and a suspended sign visible on the central cross aisle.
    for x in [262.,283.,301.]:
        board([x,0,L2+3.77],[1,0],7.8,1.14,('←  B1   出口  Exit   B2  →|交通中心    GTC' if k>0 else '↗  A1   出口   Exit|海关   Customs'),'way',suspend=4.75)
    for y in [-51,0,51]:
        D.boxes('silk',[[x,y,L2+6.47] for x in np.arange(236.,307.,.37)],[.214,15.45,.22])
    for y in [-19.,19.]:
        board([235.43,y,L2+2.4],[1,0],18.,3.66,'蜀韵     CHENGDU','art','bronze')
        D.box('darkwood',[235.44,y,L2+.34],[.52,19.4,.51])
    for y in [-99,-69,-35,35,69,99]:
        D.box('walnut',[235.3,y,L2+2.52],[.18,12.8,5.04])
        for x in range(-5,6):
            D.box('bronze',[235.414,y+x,L2+2.52],[.036,.066,5.036])
    for v in [-131,131]:
        D.box('walnut',[260,v,L2+2.14],[66.,1.2,4.25])
        D.box('linear',[260,v-np.sign(v),L2+4.1],[65.,.145,.083])
    for x in [227.,303.]:
        for v in [-51,51]:
            if x==227 and k<0 and v<0:continue
            if x==227.:
                code=('B1' if v<0 else 'B2') if k==1 else 'A1'
                cap='↓   '+code+'   出口    交通中心|Exit     Ground Transportation Center'
                if k<0:cap='A1   海关     出口  ↑|Customs      Exit'
                board([236.,v,L2+3.98],[1,0],10.7,1.116,cap,'way',suspend=4.59)
            else:board([304,v,L2+3.68],[1,0],10.6,1.053,'行李提取   ↑|Baggage Claim','way',suspend=4.77)
    for v1,v2 in ([(-136,42),(60,136)] if k<0 else [(-136,-60),(-42,42),(60,136)]):
        D.box('wall',[235,(v1+v2)*.5,L2+2.56],[.51,v2-v1,5.135])
        D.box('walnut',[234.62,(v1+v2)*.5,L2+2.47],[.36,v2-v1,4.94])
    D.box('linear',[234.2,0,L2+5.28],[.16,250.,.073])
    for v in [-28.,28.]:
        board([216,v,L2+3.84],[0,np.sign(v)],8.,1.473,'↑  交通中心   GTC   |   地铁    高铁','metro',suspend=4.81)
    if k<0:
        for x,lab in [(344.,'入境检疫   ↑|Quarantine'),(317.,'边防检查   ↑|Immigration')]:
            board([x,0,L2+3.132],[1.,0.],9.39,1.155,lab,'way',suspend=.51)
            for v in [-15,-10,-5,5,10,15]:
                D.box('white',[x,v,L2+.61],[3.78,1.44,1.22])
                D.box('clear',[x,v,L2+1.81],[3.78,1.44,1.19])
    D.light(tn(k)+' · 到达迎客',[218,0,L2+6.71],[220,0,L2],3924,13,(1,.92,.82),114)
    if k==1:
        D.camera('11   行李提取  |  T2 arrivals',[303.,-8.,L2+1.67],[254.,-16.5,L2+2.28],22.,ev=.612)
def core(k):
    floors(k)
    reclaim(k)
