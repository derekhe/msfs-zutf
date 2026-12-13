"""Towing tractors, baggage dollies and belt loaders. No static vehicles on live stands."""
from plan import *
from ground_service import wheels,yellowlight,plates,van
from envelope import anchors
from service_lanes import WIDTH,mast_position
from dock_display import anchor
def tractor(n):
    D.box('rubber',[0,0,.328],[3.224,1.42,.264])
    D.slab('carWhite',rounded(0,0,3.221,1.658,.169),.977,.554)
    D.slab('marker',rounded(-.847,0,1.483,1.664,.107),1.064,.251)
    D.box('steelBlue',[-1.599,0,.639],[.12,1.494,.129])
    D.slab('autoGlass',rounded(.464,0,1.367,1.597,.137),2.099,1.163)
    D.slab('white',rounded(.453,0,1.553,1.756,.111),2.201,.126)
    D.boxes('carWhite',[[x,t,1.55]for x in (-.171,1.096)for t in [-.761,.761]],[.082,.112,1.277])
    D.box('rubber',[1.576,0,.582],[.189,1.58,.193])
    D.box('mullion',[1.608,0,.846],[.058,.852,.183])
    D.boxes('light',[[1.607,t,.856] for t in [-.624,.624]],[.105,.216,.134])
    D.boxes('tailLamp',[[-1.649,t,.759] for t in [-.624,.624]],[.083,.194,.154])
    D.boxes('mirror',[[1.096,t,1.627]for t in[-.997,.997]],[.107,.134,.197])
    D.boxes('metal',[[1.02,t,1.59]for t in[-.844,.844]],[.127,.266,.063])
    for t in (-1,1):
        D.label([.257,t*.837,.843],[0,t],.87,.227,'TFU '+str(n),'vehicle')
        D.box('rubber',[-.056,t*.806,1.209],[.148,.065,.065])
    wheels([-1.016,1.014],.803,.312,12)
    yellowlight(.21,.25,2.186);plates(1.662,1,.569,32174+n)
def dolly(n):
    D.box('metal',[0,0,.403],[2.086,1.693,.195])
    for y in (-.851,.851):
        D.box('marker',[0,y,.417],[2.121,.037,.108])
        D.boxes('slot',[[x,y*1.034,.417]for x in [-.961,-.792,.789,.967]],[.073,.039,.112])
    D.beams('metal',[[.855,.675,.409],[.855,-.675,.409]],[[1.655,0,.372],[1.655,0,.372]],.067,.095)
    D.box('slot',[1.636,0,.387],[.484,.128,.086])
    for t in (-1,1):
        D.tubes('rubber',[[x,t*.551,.212]for x in [-.716,.716]],[[x,t*.776,.212]for x in[-.716,.716]],.207,9)
        D.tubes('silver',[[x,t*.776,.212]for x in[-.716,.716]],[[x,t*.796,.212]for x in[-.716,.716]],.097,8)
    if n%5==0:
        D.boxes('aluminium',[[x,0,.534]for x in np.linspace(-.907,.907,12)],[.082,1.507,.082])
        return
    D.box('aluminium',[0,0,1.187],[1.941,1.562,1.362])
    D.box('pearl',[0,0,1.897],[1.964,1.596,.076])
    D.box('zincDark',[0,0,.551],[1.987,1.603,.136])
    for y in [-1,1]:
        D.boxes('silver',[[x,y*.773,1.224]for x in np.arange(-.79,.81,.199)],[.064,.049,1.194])
        D.boxes('white',[[x,y*.787,1.224]for x in (-.924,.924)],[.068,.069,1.29])
        D.box('busYellow',[0,y*.814,1.619],[1.903,.063,.077])
        D.label([.016,y*.842,1.29],[0,y],1.159,.318,'AKE '+str(6300+n),'vehicle')
    D.box('steelBlue' if n%2 else 'serviceGlass',[-.983,0,1.205],[.041,1.412,1.155])
    D.boxes('metal',[[-1.021,y,1.22]for y in [-.59,.031,.59]],[.043,.063,1.11])
def belt(n):
    wheels([-2.163,1.459],.936,.353,12)
    D.box('slate',[0,0,.532],[6.012,1.89,.482])
    D.box('white',[.11,0,.916],[5.859,1.98,.467])
    D.box('marker',[-1.78,0,1.238],[1.58,1.996,.241])
    D.box('autoGlass',[1.791,.522,1.557],[1.217,.831,.92])
    D.box('white',[1.786,.522,2.064],[1.316,.927,.103])
    for t in [-1,1]:
        D.beams('zincDark',[-1.84,-.438+t*.412,.911],[3.397,-.438+t*.412,1.653],.119,.14)
        D.beams('serviceRed',[-4.354,-.438+t*.612,.781],[4.486,-.438+t*.612,1.908],.096,.232)
        D.beams('metal',[.672,-.438+t*.592,1.849],[4.477,-.438+t*.592,2.338],.045,.081)
        D.boxes('metal',[[x,-.438+t*.592,1.542+.127*x] for x in [.79,1.971,3.161,4.416]],[.059,.062,.539])
    D.beams('rubber',[-4.354,-.438,.8],[4.48,-.438,1.925],1.176,.167)
    D.boxes('zincDark',[[x,-.438,.868+.127*x+.107]for x in np.arange(-4.16,4.51,.583)],[.061,1.14,.032])
    D.boxes('light',[[3.009,y,.84] for y in (-.776,.776)],[.097,.211,.126])
    yellowlight(1.696,.688,2.085)
    D.label([-1.023,1.006,.926],[0,1],1.315,.313,'TFU  '+str(n),'vehicle')
def cones(pos):
    for z1,z2,r1,r2,m in [(0,.073,.227,.227,'rubber'),(.073,.311,.166,.116,'serviceRed'),(.311,.485,.118,.078,'traffic'),(.485,.702,.078,.031,'serviceRed')]:
        D.tubes(m,xyz(pos,z1),xyz(pos,z2),r1,7,r2)
def pads(g,stands,lanes):
    blocks=[]
    for s in stands.values():
        blocks.extend([Point(s['xy']).buffer(s['radius']+1.42),LineString(s['lead']).buffer(11.24)])
        if s['kind']=='gate':
            from stand_ids import stowed_axis
            q=s['pivot'];d=stowed_axis(s)
            blocks.append(Point(anchor(s)).buffer(2.27))
            blocks.append(LineString([q-7*d,q+4*d]).buffer(8.314))
            blocks.append(LineString([q,q+19*d]).buffer(6.97))
    for k,p,joins,bays in lanes:
        blocks.append(LineString(p).buffer(WIDTH/2+.731))
        for i,j in joins:blocks.append(LineString([p[i],g.nodes[j]['xy']]).buffer(5.1))
        for i,q in bays:blocks.append(LineString([p[i],q]).buffer(5.1))
        for n,(a,v,ang,l) in anchors(k).items():
            blocks.append(LineString(site(k,A([a,a+l*v]))).buffer(4.37))
            if int(n[:3])%2 or 141<=int(n[:3])<=145:
                blocks.append(Point(site(k,mast_position(n,a,v,l))).buffer(1.52))
    tree=sh.STRtree(blocks)
    pts=[]
    for k,p,joins,bays in lanes:
        arc=samples(p,4.06);u=unit(np.gradient(arc,axis=0));v=normal(u)
        if Point(arc[32]+v[32]*19).within(Polygon(site(k,np.asarray(ground.exterior.coords)))):v=-v
        for i in range(3,len(arc)-4):
            q=arc[i]+v[i]*9.64
            if pts and min(np.linalg.norm(q-c)for c in pts)<73.:continue
            shape=LineString([q-9.44*u[i],q+9.44*u[i]]).buffer(2.53,cap_style=3)
            if len(tree.query(shape,predicate='intersects')):continue
            if Point(q).within(Polygon(site(k,np.asarray(ground.exterior.coords)))):continue
            pts.append(q)
            yield k,q,atan2(u[i,1],u[i,0]),len(pts)
def equipment(g,S,roads):
    spaces=list(pads(g,S,roads))
    print(len(spaces),'GSE pads')
    primary=min((e for e in spaces if e[-1]%4==1),key=lambda a:np.linalg.norm(a[1]-[271.,-283.]))
    for k,q,a,n in spaces:
        with D.frame([*q,-.053],a):
            D.group(SITE+'/06  设备区地面','地服车位标线')
            D.slab('apron',rounded(0,0,20.724,5.464,.637),-.002,.156)
            for t in (-1,1):
                D.ribbon('traffic',[[-9.32,t*2.116],[9.32,t*2.116]],.141,.015)
                D.ribbon('stop',[[-9.32,t*2.39],[9.32,t*2.39]],.195,.016)
                D.ribbon('traffic',[[t*9.24,-2.15],[t*9.24,2.15]],.14,.018)
            # White staging corners on the vehicle side, with the diagonal
            # end panels picked out against the concrete.
            for t in (-1,1):
                for i in range(5):
                    x=t*(9.174-.37*i)
                    D.ribbon('traffic',[[x,-2.051],[x-.516*t,-1.427]],.129,.021)
            if n%4==3:
                D.ribbon('traffic',[[4.23,-2.07],[4.23,2.07]],.111,.022)
                D.ribbon('traffic',[[-4.23,-2.07],[-4.23,2.07]],.111,.022)
            D.group(SITE+'/01  近机位',tn(k)+' · 地服保障车列')
            cones([[8.38,-1.58],[8.38,1.58],[-8.62,1.58]])
            if n%4 in (0,1):
                with D.frame([5.337,0,0]):tractor(n)
                for r in range(4):
                    with D.frame([2.532-r*2.887,0,0]):dolly(n*4+r)
            elif n%4==2:
                with D.frame([2.338,0,0]):belt(n)
                with D.frame([-5.361,0,0],pi):tractor(n)
            else:van(61650+n)
            if n==primary[-1]:
                D.camera('48   行李牵引车  |  Baggage train',[11.79,-10.76,3.16],[.977,0,1.165],29.7,clip=.13,ev=.31)
                D.camera('49   桥头作业位  |  Service stands',[23.2,32.78,16.91],[-5,0,4.336],35.7,clip=.15,ev=.23)
