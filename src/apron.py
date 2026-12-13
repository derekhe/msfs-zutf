"""Apron detail sharing the simulator layout. For scenery visualization only."""
from plan import *
from envelope import anchors
from urban import RAND,vehicle
def dash(path,width,length,mat='traffic',z=-.027):
    p=samples(path,length)
    D.beams(mat,xyz(p[:-1:2],z),xyz(p[1::2],z),width,.019)
def stand(num,a,v,angle,l):
    n=int(num[:3])
    with D.frame([*(a+(l-.1)*v),0],angle):
        big=('/' in num or n%4==1)
        w=26 if big else 18.4
        # Safe spaces for ground vehicles are chosen separately using all stands.
        # Circular headframe and adjustable lamps. Use one source per mast.
        from service_lanes import mast_local,infill
        extra=infill().get(num)
        if n%2==1 or 141<=n<=145 or extra:
            x,y=extra['local'] if extra else mast_local(num)
            with D.frame([x,y,0]):
                high=(21.42 if 141<=n<=145 else 24.18)+(n%4)*.21
                D.post('concrete',0,0,-.1,.831,.67,10,.58)
                D.post('metal',0,0,.79,high,.243,12,.106)
                D.post('silver',0,0,high-.24,high+.25,.806,12)
                D.post('joint',0,0,high-.151,high+.042,1.79,12)
                D.post('silver',0,0,high+.116,high+3.23,.049,6,.017)
                D.post('amber',0,0,high+.34,high+.69,.12,8)
                for a in np.linspace(0,TAU,12,endpoint=False):
                    with D.frame(angle=a):
                        D.box('metal',[1.73,0,high+.069],[1.29,.1,.144])
                        D.beams('silver',[2.05,-.273,high+.127],[2.05,.273,high+.127],.12)
                        D.beams('joint',[2.041,0,high+.04],[2.43,0,high+.592],.61,.223)
                        D.beams('apronLED',[2.147,0,high-.034],[2.523,0,high+.507],.578,.053)
                D.light('夜景 · 近机位 '+num,[1.89,1.41,high-.37],[32,-y*.79,.1],37921,8.27,(1,.502,.205),8.1)
                D.light('夜景 · 近机位侧照 '+num,[.06,1.711,high-.51],[16,y*.962,.1],20580,7.724,(1.,.584,.313),9.07)
def apron():
    # Concrete joints are part of the continuous pavement shader.
    for k in [-1,1]:
        with terminal(k):
            D.group(SITE+'/01  近机位',tn(k)+' · 机位线与地服')
            for num,data in anchors(k).items():stand(num,*data)
            # The shared service arcs are added in paint_stands.
    paint_stands()
    # Further airfield geometry is shared with the simulator data.
def lanes(g,S):
    from service_lanes import WIDTH,route_graph,report
    roads=route_graph(g,S)
    report(g,S,roads)
    from equipment import equipment
    equipment(g,S,roads)
    for k,p,joins,bays in roads:
        D.group(SITE+'/01  近机位',tn(k)+' · 空侧路缘')
        tracks=[LineString(p).buffer(WIDTH*.5,cap_style=2,quad_segs=5)]
        for i,j in joins:
            tracks.append(LineString([p[i],g.nodes[j]['xy']]).buffer(3.7,cap_style=2))
        for i,q in bays:
            tracks.append(LineString([p[i],q]).buffer(4.1,cap_style=3))
        poly=sh.union_all(tracks).buffer(2.,quad_segs=4).buffer(-2.,quad_segs=4)
        D.poly('asphalt2',poly,-.059)
        for a in outlines(poly.buffer(-.297,quad_segs=4)):D.ribbon('traffic',a,.179,-.029)
        # Twin amber dashes and arrows are shared with MSFS in ramp_paint.
        for i,j in joins:
            a=p[i];b=g.nodes[j]['xy'];v=unit(b-a)
            dash([a+v*6.,b],.133,2.9)
            D.beams('traffic',xyz([a+v*6.51],-.029),xyz([a+v*6.51+normal(v)*3.06],-.029),.38,.019)
        for i,q in bays:
            v=unit(q-p[i]);u=normal(v)
            for h in [-1.,1.]:
                D.ribbon('marker',[q+u*h*2.98-v*7.,q+u*h*2.98+v*3.06],.183,-.025)
        if k==1:
            i=min(range(1,len(p)-2),key=lambda j:np.linalg.norm(p[j]-[235.,-314.]))
            d=unit(p[i+1]-p[i-1])
            D.camera('45   桥下勤务道  |  GSE lane',[*(p[i]+normal(d)*1.73),2.267],[*(p[i]+d*31.),2.493],25,ev=.43)
    import ramp_roads
    ramp_roads.paint(S,roads)
    ramp_roads.scenes()
    from parkview import prepare,selection,views
    prepare(selection(g,S,roads))
    views(S)
    from floodlight import draw as draw_lights
    draw_lights()
def paint_stands():
    import sys
    sys.path.insert(0,str(ROOT/'src/msfs'))
    import airside
    g,S=airside.build_network()
    from field_mesh import draw
    draw(g,S,airside)
    lanes(g,S)
    from ground_service import fleet
    fleet()
    import district
    district.draw(airside)
    from towers import towers
    towers(airside)
    D.group(SITE+'/02  停机位与滑行线','主停机点及接入线')
    D.camera('30   机位衔接  |  T2 south apron',[749,-555,402],[412,-318,0],44,ev=.175)
    D.camera('31   机坪近景  |  T2 gates',[864,-211,129],[621,-58,9],44,ev=.14)
    D.camera('42   141 至 145 号桥  |  South control tower',[-97.971,-312.,14.907],[-142.722,-638.332,35.03],145.2,clip=1,ev=.18)
    D.camera('43   桥头灯箱  |  Gate 145',[-71,-356,16.17],[-118,-402,12.98],52,clip=.22,ev=.16)
    D.camera('44   T2 停机线  |  Stand 233',[328,-319,6.68],[267,-322,9.13],37,clip=.14,ev=.23)
    P=airside.P
    for ref,ii in airside.W['taxiway']:
        a=P[ii]
        if np.min(np.linalg.norm(a,axis=1))>1060:continue
        for w,h,m in [(.61,-.052,'joint'),(.365,-.038,'runyellow')]:
            D.ribbon(m,a,w,h)
    for n,s in S.items():
        if s['kind']!='gate':continue
        q=s['xy'];v=s['axis'];r=s['radius']
        z=1 if s['heavy'] else 0
        a,b,c=s['lead']
        D.group(SITE+'/02  停机位与滑行线','主停机点及接入线')
        # Tangent into the stopping axis.
        l=bez(a,b,.48*b+.52*c,c,13)
        for w,h,m in [(.71,-.046,'joint'),(.416,-.017,'runyellow')]:
            D.ribbon(m,l,w,h)
        D.group(SITE+'/07  机位标线','近机位 · 停机横线')
        with D.frame([*q,0],atan2(v[1],v[0])):
            front=28.45 if z else 19.61
            D.box('joint',[-front*.5,0,-.039],[front,.73,.02])
            D.box('runyellow',[-front*.5,0,-.012],[front,.41,.022])
            # Include the 14.41 metre nose gear offset on stands that can
            # host a narrow body. Other stop bars remain approximate.
            for i in ([-28.45,-25.13,-21.81,-18.49,-14.41] if z else [-19.61,-16.29,-14.41,-10.18]):
                D.box('joint',[i,0,-.018],[.51,4.13,.01])
                D.box('runyellow',[i,0,.009],[.265,3.71,.011])
    from stand_paint import stands
    stands(g,S,airside)
    from dock_display import hardware
    hardware(S)
