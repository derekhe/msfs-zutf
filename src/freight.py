"""Estimated freight dock details fitted to public warehouse footprints.
Airside trains run along local X. Truck backs meet the dock at y=-4.61.
"""
from plan import *
from ground_service import wheels,yellowlight,plates
from equipment import tractor,dolly
AUX='06  空港建筑/02  维修与配套'
def truck(n):
    # Local +X is cab front. Use a distinct livery on the long vans.
    coat=['carWhite','steelBlue','carWhite','silver','carWhite'][n%5]
    D.box('rubber',[-.041,0,.624],[8.63,2.23,.362])
    D.box('aluminium',[-.993,0,1.02],[6.899,2.5,.217])
    D.box('carWhite',[-.993,0,2.468],[6.808,2.447,2.683])
    D.box('zinc',[-.994,0,3.817],[6.992,2.514,.091])
    D.slab(coat,rounded(3.539,0,2.091,2.491,.183),1.585,1.12)
    D.slab('autoGlass',rounded(3.46,0,1.995,2.477,.18),2.742,1.162)
    D.slab(coat,rounded(3.454,0,2.102,2.53,.195),2.883,.18)
    D.box(coat,[2.864,0,3.038],[.836,2.398,.365])
    D.box('metal',[4.581,0,1.34],[.14,1.691,.465])
    D.box('silver',[4.609,0,.708],[.217,2.361,.234])
    for t in [-1,1]:
        D.box('light',[4.595,t*1.003,.985],[.092,.388,.204])
        D.box('mullion',[4.156,t*1.468,2.116],[.111,.205,.439])
        D.box('silver',[4.042,t*1.282,2.236],[.107,.414,.071])
        D.boxes(coat,[[x,t*1.183,2.134]for x in [2.636,3.228,4.267]],[.137,.139,1.197])
        D.boxes('silver',[[x,t*1.223,2.459]for x in [-4.37,-2.71,-1.028,.66,2.327]],[.067,.061,2.672])
        D.box('steelBlue',[-.993,t*1.236,1.537],[6.798,.061,.28])
        D.boxes('serviceRed',[[x,t*1.265,1.158]for x in np.arange(-4.26,2.42,.599)],[.279,.039,.096])
        D.label([-.981,t*1.28,2.559],[0,t],3.127,.606,'天府航空物流  TFU','vehicle')
    wheels([-3.235,-2.004,3.643],1.094,.493,13)
    plates(4.733,1,.745,73523+n)
    yellowlight(3.567,.675,2.855)
def ramp(x,t):
    # Slope ties the 1.25 m landing to the service yard.
    w=3.602
    a,b=x,x+13.666*t
    D.quads('concrete',[[[a,-4.468,1.256],[b,-4.468,-.019],[b,-4.468+w,-.019],[a,-4.468+w,1.256]]],rev=t<0)
    for k in [-4.468,-4.468+w]:
        D.quads('cement',[[[a,k,-.029],[b,k,-.028],[b,k,-.014],[a,k,1.253]]],rev=(k>-3)==(t>0))
        D.beams('busYellow',[a,k,2.292],[b,k,1.026],.069)
        D.beams('busYellow',[a,k,1.79],[b,k,.52],.054)
        pts=np.linspace([a,k,2.292],[b,k,1.026],8)
        D.beams('busYellow',pts-[0,0,1.1],pts,.077)
def frontage(i,w,H):
    large=i==42
    m={42:22,41:4,39:5,43:13}[i]
    step=(w-(48 if large else 17.))/m
    centers=np.arange(m)*step-step*(m-1)/2
    ee=step*m*.5
    for z in np.arange(.681,H,.954):
        D.box('warmhotel',[0,-.038,z],[w-.35,.089,.035])
    D.boxes('warmhotel',[[x,-.041,H/2] for x in np.arange(-w/2+.41,w/2,4.57)],[.035,.102,H])
    D.box('joint',[0,-2.3,.566],[ee*2,4.66,1.219])
    D.box('concrete',[0,-2.315,1.202],[ee*2,4.714,.143])
    D.box('slot',[0,-4.64,1.129],[ee*2,.112,.262])
    stripes=np.arange(-ee+.18,ee-.11,.544)
    D.beams('busYellow',[[x,-4.706,1.01]for x in stripes],[[x+.154,-4.706,1.245]for x in stripes],.199,.023,[0,1,0])
    D.box('pearl',[0,-4.335,8.27],[2*ee+3.981,8.935,.247])
    D.box('aluminium',[0,-8.738,8.197],[2*ee+4.037,.286,.493])
    D.box('warmhotel',[0,-8.867,8.296],[2*ee+4.081,.172,.167])
    D.boxes('white',[[0,-u,8.091]for u in np.arange(.436,8.77,1.022)],[2*ee+3.831,.077,.134])
    for j,x in enumerate(centers):
        with D.frame([x,0,0]):
            D.box('joint',[0,-.127,3.984],[3.833,.216,5.582])
            D.box('silver',[0,-.255,3.995],[3.482,.13,5.386])
            D.boxes('zinc',[[0,-.325,h]for h in np.arange(1.429,6.66,.189)],[3.482,.033,.043])
            D.box('metal',[0,-.36,1.398],[3.555,.083,.196])
            D.label([-.09,-.372,4.477],[0,-1],1.083,.504,'库门 '+f'{j+1:02d}','blue')
            D.box('slot',[-3.297,-.071,3.362],[1.78,.151,1.168])
            D.box('serviceGlass',[-3.297,-.16,3.353],[1.618,.083,.99])
            D.box('silver',[-3.297,-.21,3.353],[.053,.041,.992])
            D.box('metal',[2.432,-.181,5.426],[.4,.158,.634])
            D.box('cellred' if j%4 else 'dgsGreen',[2.432,-.28,5.563],[.21,.089,.118])
            D.box('rubber',[2.432,-.28,5.284],[.21,.087,.118])
            D.box('slate',[0,-4.691,.672],[2.587,.227,1.005])
            D.box('marker',[0,-4.83,.872],[2.116,.092,.529])
            for t in [-1,1]:
                D.box('rubber',[1.379*t,-4.797,.825],[.316,.359,.919])
                D.post('busYellow',t*2.063,-.851,1.256,2.49,.109,8)
                D.post('rubber',t*2.063,-.851,2.025,2.236,.123,8)
                D.box('metal',[t*2.193,-.219,6.977],[.329,.501,.155])
                D.box('linear',[t*2.193,-.353,6.884],[.233,.154,.067])
            a=-step/2
            D.box('pearl',[a,-4.267,7.918],[.195,8.608,.291])
            D.beams('white',[a,-.243,6.697],[a,-8.4,7.934],.256,.188)
            D.box('silver',[a,-.269,4.752],[.164,.308,6.917])
            D.box('linear',[0,-5.941,7.954],[1.688,.286,.129])
            if j%2==0:D.light('夜景 · 货站雨棚',[0,-5.94,7.823],[0,-6.538,.103],1548.,6.9,(1.,.868,.752),2.84)
            if large and j in [0,1,6,8,13,17,21]:
                with D.frame([0,-9.513,-.027],-pi/2):truck(j)
    if large:
        for t in [-1,1]:ramp(t*ee,t)
        D.box('cream',[0,-.189,11.007],[31.226,.433,3.125])
        D.label([0,-.422,11.012],[0,-1],29.913,2.876,'天府机场国际货运区\nTIANFU AIRPORT INTERNATIONAL FREIGHT ZONE','vehicle')
        for x in [-104.,104.]:
            D.box('cream',[x,-.2,10.792],[8.283,.446,2.688])
            D.label([x,-.446,10.792],[0,-1],7.98,2.624,'航空货运  CARGO','vehicle')
        D.camera('75   货运区  |  Freight dock',[-36.44,-32.51,4.15],[3.569,-3.42,4.686],34.,clip=.16,ev=.18)
        D.camera('76   装卸平台  |  Loading docks',[34.34,-17.126,2.537],[12.54,-1.745,3.716],40.,clip=.16,ev=.21)
        D.camera('77   夜班  |  Night cargo',[-41.853,-37.965,4.813],[4.076,-2.761,5.42],37.,clip=.19,ev=.42)
        D.camera('78   货运区全景  |  Logistics campus',[187.33,-247.,98.383],[-26.,-10.,0.],39.,clip=.36,ev=.126)
        yard(ee,centers,step)
def yard(ee,centers,step):
    D.group(SITE+'/06  机坪服务车道','货运区 · 场地和路面')
    D.poly('asphalt2',Polygon([(-369,15),(-369,-91),(-325,-108),(148,-108),(167,-96),(167,5),(-163,5),(-163,42),(-269,42),(-269,15)]),-.061)
    D.poly('bayTar',rect(-322,-49.,167.,-37.),-.052)
    for k in (-48.57,-37.43):
        D.ribbon('traffic',[[-322.,k],[167.,k]],.202,-.03)
    for x in np.arange(-311,161,7.45):
        D.ribbon('traffic',[[x,-43.],[x+3.613,-43.]],.155,-.022)
    for x in centers:
        for t in [-1,1]:
            D.ribbon('traffic',[[x+t*2.04,-5.17],[x+t*2.04,-15.6],[x+t*1.695,-15.6]],.119,-.019)
    for j,x in enumerate([-121.,-94.,-63.,-31.,24.,46.,83.,117.]):
        y=-24.586 if j%3 else -20.627
        D.group(AUX,'货站 · 拖车 '+str(j))
        with D.frame([x,y,-.034],.04*(j-3) if j%2 else pi):
            tractor(60+j)
            for i in range(1,4): 
                with D.frame([-3.298-2.828*(i-1),0,0]):dolly(65+j*3+i)
    for j,x in enumerate([-216.,-143.,-68.,12.,94.,147.]):
        y=-56.
        D.group(AUX,'货站 · 场灯 '+str(j))
        D.post('cement',x,y,-.876,1.26,.786)
        D.post('aluminium',x,y,1.23,22.592,.236,10,.118)
        D.box('metal',[x,y,22.21],[3.416,.59,.433])
        D.boxes('apronLED',[[x+dx,y-.026,21.915]for dx in (-1.264,-.424,.424,1.264)],[.648,.651,.225])
        D.light('夜景 · 货站场灯',[x,y,21.527],[x,y-9.,0.],34240.,4.867,(.748,.838,1.),3.713)
def warehouse(i,p):
    # The reference footprint provides independent endpoints for each facade.
    ring=sh.orient_polygons(p).exterior.coords[:]
    a,b=min(zip(ring,ring[1:]),key=lambda pair:pair[0][1]+pair[1][1])
    mid=(A(a)+b)/2
    d=A(b)-a;w=np.linalg.norm(d)
    h={39:12.761,41:11.875,42:14.312,43:12.578}[i]
    D.group(AUX,'货站 · 库区 '+str(i))
    D.slab('zinc',p,h,h+1.46,'cream')
    D.slab('aluminium',p.buffer(.424,join_style=2),h+.174,.326,'silver')
    D.poly('roofCool',p.buffer(-.682,join_style=2),h+.211)
    with D.frame([*mid,0],atan2(d[1],d[0])):
        L={39:30.,41:114.,42:118.,43:72.}[i]
        D.boxes('rib',[[x,L*.5,h+.274]for x in np.arange(-w*.5+1,w*.5-1.,1.622)],[.074,L-.74,.138])
        for u in np.arange(11.,L-1.5,22.62):
            xx=np.arange(-w*.5+9.,w*.5-3.8,16.033)
            D.boxes('zincDark',[[x,u,h+.466]for x in xx],[9.519,2.702,.471])
            D.boxes('skylight',[[x,u,h+.782]for x in xx],[9.228,2.454,.293])
            D.boxes('white',[[x+t,u,h+.941]for x in xx for t in (-3.686,-1.842,0.,1.842,3.686)],[.107,2.573,.119])
        frontage(i,w,h)
