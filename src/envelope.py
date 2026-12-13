"""Raked tension-rod glazing, aluminium louvres, entrance vestibules and air bridges."""
from plan import *
from functools import lru_cache
# Gate head survey positions are not the terminal wall contacts.
@lru_cache(None)
def surveyed_links(k):
    b=building.exterior
    result={}
    pts=path_data(k)
    ar=A([b.project(Point(p)) for num,p in pts])
    for i in range(1,len(ar)):
        if ar[i]<ar[i-1]-b.length/2:ar[i:]+=b.length
    # Distribute a radial fan at each rounded wing tip.
    for _ in range(12):
        for j in range(1,len(ar)):
            delta=max(0.,15.-(ar[j]-ar[j-1]))*.5
            ar[j]+=delta;ar[j-1]-=delta
    for (num,p),d in zip(pts,ar):
        m=A(b.interpolate(d%b.length).coords[0])
        v=unit(p-m);ang=atan2(*v[::-1])
        result[num]=(m,v,ang,max(hypot(*(p-m)),18.))
    return result
# At the small-radius tips the mathematically nearest wall point can land
# right at a corner. Spread the doors across the usable wall whilst preserving
# the apron pivot. Distances are stations on the authored, closed wall curve.
ENTRY_STATIONS={108:1480.2,110:1514.6,120:2351.2,122:2391.4,123:2436.6,124:2471.3,
                202:1373.2,203:1410.3,206:1474.9,208:1505.4,209:1530.5,219:2347.4,221:2382.6}
@lru_cache(None)
def anchors(k):
    result=surveyed_links(k).copy()
    for n,(a,v,ang,l) in list(result.items()):
        station=ENTRY_STATIONS.get(int(n[:3]))
        if station is None:continue
        rotunda=a+v*(l+2.39)
        door=A(building.exterior.interpolate(station).coords[0])
        heading=unit(rotunda-door)
        span=np.linalg.norm(rotunda-door)-2.39
        assert span>18. and building.contains(Point(door-heading*12.))
        result[n]=door,heading,atan2(heading[1],heading[0]),span
    return result
def door_data(k):
    row=(-123.,-41.,41.,123.)if k>0 else (155.,93.,31.,-31.,-93.,-155.)
    return [(v,(21 if k>0 else 11)+j) for j,v in enumerate(row)]
def sky_port(k):
    y=-301.
    p=LineString(site(k,np.asarray(building.exterior.coords)))
    pts=sh.get_coordinates(p.intersection(LineString([(0,y),(550*k,y)])))
    return pts[np.argmin(abs(pts[:,0]))]
def curtain(k):
    group(k,CORE,'首层 · 铝板与设备百叶')
    from levels import voids
    D.slab('stone',building.buffer(-.28).difference(voids(k,1)),.01,.38,'cement')
    line=sh.orient_polygons(building).exterior
    l=sampled=samples(np.array(line.coords),3.0)
    N=-normal(tangents(l,True))
    q=l-.35*N
    from levels import bus_data
    from scipy.spatial import cKDTree
    bus=cKDTree(A([p for _,p,_ in bus_data(k)]))
    near=bus.query((q[1:]+q[:-1])*.5)[0]<6.437
    D.quads('base',np.stack([xyz(q[:-1],0.),xyz(q[1:],0.),xyz(q[1:],L2-.36),xyz(q[:-1],L2-.36)],1)[~near])
    # Recess the door leaves behind the side lights. Cut the real glass and
    # sill as well as the mullions. The transom above each portal is continuous.
    openings=sh.union_all([Polygon([p+d*u+normal(d)*v for u,v in
                     ((-1.6,-1.33),(2.,-1.33),(2.,1.33),(-1.6,1.33))]) for _,p,d in bus_data(k)])
    a=q[:-1][near];b=q[1:][near]
    D.quads('clear',np.stack([xyz(a,3.315),xyz(b,3.315),xyz(b,L2-.36),xyz(a,L2-.36)],1))
    for z,depth in [(3.407,.147),(4.17,1.34)]:
        D.beams('metal' if z<4 else 'soffit',xyz(a,z),xyz(b,z),.135,depth)
    glass=sh.multilinestrings(np.stack([a,b],axis=1)).difference(openings)
    edges=A([np.array(e.coords)[[0,-1]]for e in sh.get_parts(glass) if e.length>.001])
    a,b=edges.transpose(1,0,2)
    D.quads('clear',np.stack([xyz(a,0.),xyz(b,0.),xyz(b,3.316),xyz(a,3.316)],1))
    D.beams('metal',xyz(a,.138),xyz(b,.138),.135,.23)
    D.beams('mullion',xyz(a,.13),xyz(a,3.47),.088,.089)
    select=np.arange(len(l))[::3]
    select=select[bus.query(l[select])[0]>6.82]
    a=l[select]-.28*N[select]
    ang=np.arctan2(N[select,1],N[select,0])
    D.boxes('serviceGlass',xyz(a,2.7),[.16,5.4,3.7],ang)
    for h in [.91,1.44,1.97,2.50,3.03,3.56,4.08,4.55]:
        D.boxes('silver',xyz(a+.12*N[select],h),[.14,5.66,.08],ang)
    posts=l[bus.query(l)[0]>3.713]
    D.beams('white',xyz(posts,.1),xyz(posts,L2),.16,.13)
    D.bars('pearl',xyz(l+.45*N,L2-.05),1.75,1.02)
    D.bars('slot',xyz(l+1.29*N,L2+.27),.16,.18)
    group(k,GLASS,'悬挂式外幕墙 · 水平遮阳板')
    zbase=L2+.26
    h=np.maximum(15.7,ceiling(*l.T)+.32)
    front=(abs(l[:,1])<199)&(l[:,0]<255)
    h[front]=np.minimum(h[front],np.interp(l[front,1],vv,profiles(vv)[1][:,1])-1.18)
    N[front]*=.96
    def section(z):return l+N*np.maximum(0,np.asarray(z)-zbase)[...,None]*.144
    # Centre widths are 3 m, horizontal rails at about 1.9 m with a taller bottom lite.
    def facade_at(z,off=0):
        z=np.minimum(z,h)
        return xyz(section(z)+off*N,z)
    bot=facade_at(zbase)
    top=facade_at(h)
    gatexy=A([p[0] for p in anchors(k).values()])
    mid=(l[1:]+l[:-1])/2
    heads=cKDTree(gatexy).query(mid)[0]<3.7
    road=((mid[:,0]<255)&(abs(mid[:,1])<198))
    door=road&np.any(abs(mid[:,1,None]-A([v for v,_ in door_data(k)]))<5.6,axis=1)
    arrivals=road&(abs(mid[:,1])<12.2)
    linkarea=np.linalg.norm(mid-local(k,sky_port(k)),axis=1)<6.
    clear=heads|door|arrivals|linkarea
    # Selective gaps through the public portals.
    def tiles(z0,z1,mask):
        low,high=facade_at(z0),facade_at(z1)
        mask=mask&(h[1:]>z0+.01)&(h[:-1]>z0+.01)
        D.quads('facade',np.stack([low[:-1],low[1:],high[1:],high[:-1]],axis=1)[mask])
    tiles(zbase,37,~clear)
    tiles(zbase,10.40,clear&~(heads|arrivals))
    tiles(10.40,L4-.1,clear&~(heads|linkarea))
    tiles(L4-.1,L4+4.7,clear&~door)
    tiles(L4+4.7,37,clear)
    D.beams('mullion',bot[:-1][~clear],top[:-1][~clear],.065,.119)
    fil=~clear
    for j,z in enumerate(np.r_[zbase+2.45:36.9:1.9]):
        q=facade_at(z,.12)
        ok=(h[1:]>z+.2)&(h[:-1]>z+.2)&(fil|(z>20.1))
        shade=~road&ok
        D.beams('silver',q[:-1][ok],q[1:][ok],.25,.155)
        ends=facade_at(z,.396)
        D.beams('pearl',ends[:-1][shade],ends[1:][shade],.73,.086)
        D.beams('aluminium',q[:-1][road&ok],q[1:][road&ok],.32,.073)
    D.bars('joint',top,.65,.48)
    T=np.flatnonzero(fil&(np.arange(len(fil))%6==2))
    D.tubes('white',bot[T]-xyz(N[T],0)*.69,top[T]-xyz(N[T],0)*.69,.315,12,.25)
    D.beams('silver',top[T]-xyz(N[T],0)*1.1,top[T],.43,.58)
    D.bars('aluminium',top-.35*Z,.68,.38)
    # White tubular structural columns on the apron and within the roof line.
    support=l[T]-N[T]*2.6
    base=np.where(bus.query(support)[0]<4.87,L2-.52,.021)
    D.tubes('white',xyz(support,base),xyz(support,h[T]-.08),.56,16,.44)
    D.tubes('metal',xyz(support,base),xyz(support,base+.5),.61,16)
    group(k,GLASS,'中庭 · 垂直玻璃')
    for idx,p in enumerate(patios):
        a=samples(A(p.buffer(1.8).exterior.coords),2.82)
        end=ceiling(*a.T)+.24
        D.wall('courtglass',a,.03,end)
        D.beams('silver',xyz(a,.2),xyz(a,end),.113,.129)
        for z in np.arange(1.6,26,2.15):
            good=(end[1:]>z)&(end[:-1]>z)
            if np.any(good):D.beams('white',xyz(a[:-1][good],z),xyz(a[1:][good],z),.27,.115)
        q=xyz(a,end)
        D.bars('pearl',q,.74,.49)
        D.bars('aluminium',xyz(a,L2),1.08,.74)
        D.bars('aluminium',xyz(a,L3),.93,.62)
def vestibule(k,v,no):
    theta=-np.arctan(float(wallfront(v,1)))
    u=float(wallfront(v))-.53
    with D.frame([u,v,L4],theta):
        D.box('pearl',[-2.2,0,4.94],[9.35,15.1,.57])
        D.box('metal',[-2.25,0,4.59],[9.46,15.3,.19])
        D.box('linear',[-6.78,0,4.545],[.08,14.85,.055])
        for y in [-6.8,6.8]:
            D.box('courtglass',[-1.95,y,2.24],[7.48,.15,4.47])
            D.box('silver',[-2.12,y,2.24],[.15,.15,4.48])
        for x in [-5.7,1.7]:
            D.box('navy',[x,0,4.05],[.31,13.71,.89])
            D.label([x-.163,0,4.08],[-1,0],8.1,.77,'↑   '+('国内出发   Domestic Departures    'if k>0 else '国际及地区出发   International Departures    ')+str(no),'gate')
            D.label([x+.163,0,4.08],[1,0],7.84,.754,'↑   出口    Exit     '+str(no),'way')
            for y in [-6.8,-4.5,-2.6,2.6,4.5,6.8]:
                D.box('metal',[x,y,1.83],[.16,.18,3.66])
            for y in [-4.7,4.7]:
                D.box('courtglass',[x,y,1.8],[.075,4.1,3.56])
                for h in [1.1,1.39]:D.box('silver',[x,y,h],[.14,4.25,.09])
                D.box('marker',[x,y,1.24],[.155,4.1,.095])
        D.box('metal',[-6.13,0,6.08],[.21,2.71,1.886])
        D.label([-6.242,0,6.08],[-1,0],2.68,1.856,str(no),'gold')
        D.label([-6.013,0,6.08],[1,0],2.68,1.856,str(no),'gold')
        D.box('white',[-6.799,0,4.731],[.214,15.144,.39])
        D.boxes('silver',[[-2.126,y,4.403]for y in np.arange(-6.73,6.82,1.218)],[8.913,.037,.17])
        D.boxes('linear',[[x,0,4.341]for x in (-4.287,-.013)],[.091,12.936,.058])
        D.light('门厅 · 门斗',[-2.173,0,4.205],[-2.173,0,.163],492,6.,(1.,.87,.704),3.)
        for side in [-1.,1.]:
            D.box('silver',[-2.055,side*6.915,1.83],[7.296,.038,.055])
            D.box('silver',[-2.074,side*6.813,.255],[7.534,.169,.36])
            D.box('linear',[-2.074,side*6.862,4.164],[7.534,.13,.061])
        for y in np.arange(-8,8.1,1.6):
            if abs(y)<3.2:continue
            D.post('metal',-9.25,y,0,1.02,.154,12)
            D.post('marker',-9.25,y,.705,.791,.16,12)
        D.boxes('slot',[[-7.98,y,.138] for y in [-3.,0,3.]],[2.49,2.98,.04])
def entries(k):
    group(k,GLASS,'L4 · 双道门斗与门号')
    for v,no in door_data(k):vestibule(k,v,no)
    a=np.arange(-180,181,36.)
    q=A([[float(wallfront(v))-9.8,v] for v in a if not np.any([abs(v-j)<8. for j,_ in door_data(k)])])
    if len(q):
        h=np.interp(q[:,1],vv,profiles(vv)[1][:,1])-1.38
        D.tubes('white',xyz(q,L4),xyz(q,h),.809,24,.812)
        D.tubes('zincDark',xyz(q,L4),xyz(q,L4+.35),.84,24)
    D.box('silver',[208,0,L2+4.56],[3.8,24.4,.68])
    D.label([206,0,L2+4.43],[-1,0],14.4,.89,('A1   国际到达  Arrivals' if k<0 else 'B1    国内到达    B2    Arrivals'),'way')
from jetway import bridge
def envelope(k):
    curtain(k)
    entries(k)
    for n,args in anchors(k).items():bridge(k,n,*args)
