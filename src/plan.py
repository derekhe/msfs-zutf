"""Terminal setting-out. u points to the middle pier, v along the check-in hall.
Control points fitted to the two as-built outlines and resected aerial views.
"""
from modelkit import *
import modelkit
ANGLE=radians(9.75)
C,S=cos(ANGLE),sin(ANGLE)
ORIGIN=46.
FLOORS={-2:-11.,-1:-5.6,1:0.,2:5.6,3:10.45,4:15.45}
L1,L2,L3,L4=[FLOORS[k] for k in range(1,5)]
B2,B1=FLOORS[-2],FLOORS[-1]
MID=0
def site(k,uv):
    uv=np.asarray(uv)
    return uv@np.array([[k*C,-S],[k*S,C]])+[0.,ORIGIN]
def local(k,p):
    return (np.asarray(p)-[0,ORIGIN])@np.array([[k*C,k*S],[-S,C]])
@contextmanager
def terminal(k):
    with D.frame([0,ORIGIN,0],-k*ANGLE,k):
        yield
def name(k):
    return '01  T1   ·   1 号航站楼' if k<0 else '02  T2   ·   2 号航站楼'
def tn(k):return 'T1' if k<0 else 'T2'
def group(k,layer,desc):
    D.group(name(k)+'/'+layer,tn(k)+'  |  '+desc)
ROOF='01  屋面   ·   金属与天窗'
UNDER='02  吊顶   ·   羽片与檐底'
GLASS='03  表皮   ·   幕墙与雨篷'
CORE='04  基座   ·   L1'
ARR='05  L2   ·   到达与行李厅'
BOARD='06  L3   ·   指廊与候机'
DEP='07  L4   ·   出发与值机'
GATES='08  固定廊桥与登机桥'
GARDEN='09  内庭与景观'
MOVE='10  垂直交通及导向'
SITE='05  站坪与环境'
CITY='04  GTC   ·   陆侧交通'
LINK='03  空侧连接   ·   连廊与捷运'
FLOW='08  公共旅客动线   ·   分组显示'
CAM='09  观察机位'
LIGHT='10  灯光'
gate_points=json.loads((ASSETS/'gates.json').read_text())
def gates(k):
    return {n:local(k,p) for n,p in gate_points.items() if n.startswith('1' if k<0 else '2')}
def interp(data):
    a=A(data);return CubicSpline(a[:,0],a[:,1],bc_type='natural')
# Slightly unequal northern and southern piers. Corners are filleted after fitting.
land=interp([(-642,274),(-565,261.5),(-474,244.5),(-360,219),(-262,195.6),(-195,180.2),(-120,167.6),(-55,161.8),(0,160),(85,165.4),(170,177.8),(255,195.2),(346,216),(448,243.2),(553,275.1),(652,307.6)])
wallfront=interp([(-240,250),(-180,233),(-120,219.5),(-60,211.8),(0,209),(60,211.8),(120,219.5),(180,231),(240,245.5)])
# Two continuous concave curves wrapping the apron, north and south
north=spline([[412,612],[369,555],[338,504],[312,448],[296,386],[293.5,346],[296,302],[307,253],[334,191],[366,144],[405,106],[450,76],[504,53],[556,41],[594,39.7],[640,44],[691,55]],3.2)
south=spline([[691,-53],[645,-43],[593,-39.6],[549,-42],[501,-53],[459,-69],[416,-94],[376,-127],[339,-172],[311,-227],[296,-277],[291.8,-329],[295,-389],[305,-440],[322,-492],[349,-556],[383,-620]],3.2)
def corner(g,r):
    return g.buffer(-r,quad_segs=6,join_style='mitre').buffer(r,quad_segs=6)
def ringdef():
    v=np.linspace(-640,647,434)
    return np.stack([land(v),v],axis=1)
rim=corner(Polygon(np.vstack([ringdef(),north,south])),6.15)
# Six roof apertures per building. The long leading aperture at each pier has a
# second, flush glass section immediately before the small ornamental cap.
patios=[
    [(356,-96),(355,-48),(362,-47),(386,-76)],
    [(355,46),(356,96),(386,76),(362,47)],
    [(420,-18),(436,-44),(470,-26),(507,-15),(507,15),(471,26),(436,44),(420,18)],
    [(578,-6.3),(625,-13.2),(625,12.5),(578,6.3)],
    [(283,-502),(291,-502),(323,-583),(292,-589)],
    [(294,502),(303,502),(343,582),(315,591)]]
patios=[corner(Polygon(p).convex_hull,1.9) for p in patios]
openings=sh.union_all(patios)
roofplan=rim.difference(openings)
# Edge of the road canopy is cantilevered some 49 m past the bow-front facade.
def forecut(extension=0):
    v=np.linspace(-200,200,129)
    return Polygon([(-100,-200),*zip(wallfront(v)+extension,v),(-100,200)])
def footprint(offset):
    g=rim.buffer(-offset,quad_segs=5).difference(forecut(offset-5.6))
    return g.difference(openings.buffer(1.8))
building=footprint(6.5)
ground=footprint(9.2)
# Public floor domains
def corridor(u,v,w):
    return rect(u-w/2,v-w/2,u+w/2,v+w/2)
def pathbuf(p,w):
    return LineString(p).buffer(w/2,cap_style='flat',join_style='round')
def glass_line(k):
    return 314 if k<0 else 315
def edgez(u,v):
    # Continuous metal roof above piers, 19.35–23.75 m eaves with rounded corners.
    u,v=np.broadcast_arrays(np.asarray(u),np.asarray(v))
    a=abs(v)
    wing=np.minimum(1,np.maximum(0,(u-430)/263)+np.maximum(0,(a-390)/250))
    center=np.exp(-((u-365)/135)**2-(v/180)**2)
    h=21.1+2.15*wing**2+4.45*center
    # Local fall towards the apron eaves
    h=h-.95*np.exp(-((a-336)/100)**2)*np.clip((u-222)/75,0,1)
    g=np.minimum(np.clip((a-210)/145,0,1)+np.clip((u-348)/92,0,1),1)
    h+=.42*np.cos((u+v*.075)*.052)*g
    h+=np.clip((365-a)/122,0,1)*np.clip((299-u)/96,0,1)*6.8
    return h
def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
V=243.
def profiles(v):
    v=np.asarray(v,dtype=float)
    t=np.clip(np.abs(v)/V,0,1)
    a=np.maximum(.0,1-t*t)
    x0=land(v)
    # Allowance for taper near the ends of the three glazed ribbons
    x1=209.+20.*t**2.2+1.5*(v/V)
    x2=298.5-56.45*t**1.78+1.5*(v/V)
    x3=350.-53*ease(t**1.65)
    h3=edgez(x3,v)
    h0=edgez(x0,v)
    h1=34.15-7.1*t*t
    h2=37.1-10.5*t*t
    h4=43.45-16.0*t*t
    h5=36.8-10.8*t*t
    h6=32.2-8*t*t
    def blend(h,u,w=1):return (1-ease((t-.91)/.09))*h+ease((t-.91)/.09)*edgez(u,v)
    xl=[x0,x1-4.2,x1,x2,x2+4.1,x3-5.2,x3]
    heights=[h1,h2,h4,h4-.35,h5,h6,h3]
    zz=[blend(z,u) for z,u in zip(heights,xl)]
    return np.stack(xl,axis=-1),np.stack(zz,axis=-1)
vv=np.linspace(-V,V,241)
_x,_z=profiles(vv)
capmask=Polygon([(0,-V),*zip(_x[:,-1],vv),(0,V)])
low=roofplan.difference(capmask)
def ceiling(u,v):
    u,v=np.broadcast_arrays(np.asarray(u),np.asarray(v))
    x,z=profiles(np.clip(v,-V,V))
    a=edgez(u,v)-2.7
    for j in range(6):
        t=(u-x[...,j])/np.maximum(x[...,j+1]-x[...,j],1e-4)
        h=(1-t)*z[...,j]+t*z[...,j+1]-2.85
        if j==2:h=h-1.7+1.5*(1-(t*2-1)**2)
        a=np.where((np.abs(v)<V)&(u>=x[...,j])&(u<x[...,j+1]),h,a)
    return a
def path_data(k):
    pts=gates(k)
    # Common wall contacts of combined boarding positions are handled as a group.
    return sorted(pts.items())
if __name__=='__main__':
    print(rim.area,building.area,len(patios),rim.bounds)
    print('section',profiles(0))
    print('min patch width',np.min(np.diff(_x,axis=1),axis=0))
