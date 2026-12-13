"""Fit a vehicle network to schematic airside service roads.
Surface traffic for MSFS only. No claims about real operational dispatch.
Vector source © OpenStreetMap contributors, ODbL 1.0, assets/ODbL.md.
"""
from airside import *
from clearance import masks,obstructions
from service_lanes import route_graph
from levels import PARKED_SHUTTLES
from passengers import zone,bus_points
from sdk import ET
from survey import xy
from shapely import box,Polygon,union_all,prepare,intersects,distance,get_parts
from stand_ids import usage
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
from skimage.graph import MCP_Geometric
STEP=2.
O=np.array([-1110.,-1110.])
WID,HEI=1500,1550
CONFIG=ROOT/'assets/service_routes.json'

def grid(x):return np.rint((np.asarray(x)-O)/STEP).astype(int)
def rc(x):return tuple(grid(x)[::-1])
def plane(p):return np.asarray(p)[...,::-1]*STEP+O
def source_ways():
    # Use the public mapped centre-lines, keeping tunnel ends only as
    # directional hints. Underground links are not painted over taxiways.
    root=ET.parse(ROOT/'research/fullfield.osm')
    nodes={e.get('id'):xy(float(e.get('lon')),float(e.get('lat')))for e in root.findall('node')}
    for way in root.findall('way'):
        t={c.get('k'):c.get('v')for c in way.findall('tag')}
        if t.get('highway')!='service' or not t.get('access'):continue
        p=np.array([nodes[d.get('ref')]for d in way.findall('nd')])
        if abs(p[:,0]).min()>1900 or p[:,1].min()>2180 or p[:,1].max()<-1300:continue
        yield p,t.get('tunnel')=='yes'

class Raster:
    def __init__(self):
        self.im=Image.new('L',(WID,HEI))
        self.draw=ImageDraw.Draw(self.im)
    def poly(self,shape):
        for a in get_parts(shape):
            if isinstance(a,Polygon):self.draw.polygon(grid(a.exterior.coords).ravel().tolist(),fill=255)
    def line(self,p,w=1):
        self.draw.line(grid(p).ravel().tolist(),fill=255,width=w)
    def mask(self):
        return np.asarray(self.im)>0
    def dist(self):
        return (STEP*distance_transform_edt(~self.mask())).astype('float32')

def geometry(g,S,roads):
    fixed=masks(g,S,roads)
    fixed.extend(item for group in obstructions(g,S,roads) for item in group)
    hard=[(k,v) for k,v in fixed if k not in ('lane','exit') and not k.startswith('bridge')]
    hard.extend([('access',box(-216.,-711.,216.,804.)),('centre',box(-125.,-935.,126.,862.))])
    from jetway import layout,arms,pier_stations
    for k in (-1,1):
        for name,(p,v,ang,length) in anchors(k).items():
            w,b,c=layout(name,length)
            for i,x in enumerate(pier_stations(name,b)):
                hard.append(('pier'+name+'-'+str(i),Point(site(k,p+x*v)).buffer(.72)))
            d=max(w+.91,max(abs(y)for y,ang,h in arms(name))*2+4.13)
            foot=site(k,[p+(b+1.26+f*2.836)*v+normal(v)*s*(d-.64)*.5 for f,s in [(-1,-1),(-1,1),(1,1),(1,-1)]])
            hard.append(('core'+name,Polygon(foot)))
    for name,index in W['runway']:
        hard.append(('runway'+name,LineString(P[index]).buffer(140.)))
    return hard

def raster(hard):
    ref=Raster();under=Raster();tax=Raster();mask=Raster()
    for p,is_tunnel in source_ways():
        ref.line(p)
        if is_tunnel:under.line(p,14)
    for n,pts in W['taxiway']:tax.line(P[pts])
    for n,shape in hard:mask.poly(shape.buffer(4.8,quad_segs=6))
    d=ref.dist();t=tax.dist()
    cost=1.+.029*d+.0027*d*d+2.45*np.exp(-t*t/245.)
    # Engines cannot follow an underground ramp on an elevated road.
    # Include the crossing in the path network, never in visible pavement.
    cost[mask.mask()|(d>142.)]=-1.
    return d,t,cost,under.mask()

def search(cost,roads):
    # The existing two apron service spines are the only attachment points.
    seeds={}
    for k,p,joins,bays in roads:
        for i,c in enumerate(p):
            if cost[rc(c)]>0:seeds[rc(c)]=(k,i,c)
    m=MCP_Geometric(cost)
    dist,_=m.find_costs(list(seeds))
    return seeds,m,dist

def positions(p,u,length,width):
    return LineString([p-u*length,p+u*length]).buffer(width,cap_style=3)
def yaw(u,d):
    a=np.radians(d)
    return u*np.cos(a)+normal(u)*np.sin(a)
def bay(k,n,vtype,role,p,u,ref=None):
    return dict(k=k,gate=n,service=vtype,role=role,point=p,axis=u,stand=ref)

def loading(S,hard,d,t,dist,m,seeds):
    # Dedicated bus and stair stands share a branch on the nose side.
    # The route optimizer can rotate the short branch if the apron is tight.
    tree=STRtree([s for _,s in hard])
    taxi=STRtree([LineString(P[ii])for _,ii in W['taxiway']])
    results={};occupied=[]
    def valid(foot):
        return not len(tree.query(foot,predicate='intersects')) and all(not foot.intersects(g)for g in occupied)
    for label,s in S.items():
        if usage(label)!='remote':continue
        k=-1 if int(label)<200 else 1
        r=s['radius']
        p=s['xy']
        n=zone(label)
        solutions=[]
        for a in [0,-9,9,-18,18,-29,29,-42,42,-56,56,-69,69,-85,85,-102,102]:
            v=yaw(-s['axis'],a)
            u=normal(v)
            for inc in [7.4,10.7,14.,18.,22.]:
                h=p+v*(r+inc)
                for extra,shift in [(10.,0.),(7.7,0.),(9.6,6.),(9.6,-6.),(14.,0.)]:
                    end=rc(h+v*extra+u*shift)
                    if not np.isfinite(dist[end]):continue
                    score=abs(a)*.52+abs(inc-8.5)*1.12+abs(extra-10.)+abs(shift)*.6
                    score+=.47*d[end]+max(0.,23.-t[end])*1.3
                    solutions.append((score,end,h,u))
        for score,end,h,u in sorted(solutions,key=lambda a:a[0]):
            if seeds[m.traceback(end)[0]][0]!=k:continue
            q=plane(end)
            bus,step=h+6.754*u,h-8.526*u
            strip=positions(h,u,12.98,2.19)
            if not valid(strip):continue
            if len(taxi.query(strip,predicate='dwithin',distance=21.09)):continue
            if any(not valid(LineString([pt,q]).buffer(2.26))for pt in (bus,step)):continue
            results[label]=(end,[bay(k,n,'BUS','PLANE',bus,-u,label),bay(k,n,'RAMP','PLANE',step,u,label)])
            occupied.append(strip)
            break
        if label not in results:print('No bay pair at',label)
    print('Remote stand pairs',len(results))
    return results,occupied

def fit_paths(loading,seeds,m):
    g=nx.Graph();ends=set()
    for label,(dest,bays) in loading.items():
        ends.add(dest)
        way=m.traceback(dest)
        g.add_node(dest)
        g.add_edges_from(zip(way,way[1:]))
    anchors={s for s in g if s in seeds}
    ends.update(anchors)
    ends.update(i for i in g if g.degree[i]!=2)
    assert nx.is_forest(g)
    def pos(i):
        return seeds[i][2] if i in anchors else plane(i)
    visible={};edges=[]
    for src in sorted(ends):
        visible[src]=pos(src)
        for node in g[src]:
            chain=[src,node]
            while chain[-1] not in ends:
                chain.append(next(i for i in g[chain[-1]] if i!=chain[-2]))
            dst=chain[-1]
            if src>dst:continue
            p=np.array([pos(i)for i in chain])
            poly=LineString(p).simplify(1.32)
            points=np.array(poly.coords)
            # Round stair-steps in the discretised path, leaving all
            # intersection nodes unchanged.
            smoothed=[points[0]]
            for a,b,c in zip(points,points[1:],points[2:]):
                start=b+unit(a-b)*min(.35*np.linalg.norm(a-b),4.1)
                end=b+unit(c-b)*min(.35*np.linalg.norm(c-b),4.1)
                if np.linalg.norm(start-end)>6 and unit(a-b)@unit(c-b)>-.911:
                    smoothed.extend([start,.25*start+.5*b+.25*end,end])
                else:smoothed.append(.25*start+.5*b+.25*end)
            smoothed.append(points[-1])
            for j,c in enumerate(smoothed[1:-1]):visible[('turn',src,dst,j)]=c
            ids=[src]+[('turn',src,dst,j)for j in range(len(smoothed)-2)]+[dst]
            edges.extend(zip(ids,ids[1:]))
    nodes=list(visible)
    index={c:i for i,c in enumerate(nodes)}
    points=np.array([visible[i] for i in nodes])
    origin={index[i]:seeds[i][:2] for i in anchors}
    road=[(index[x],index[y]) for x,y in edges]
    pairs=[(index[end],b)for end,bays in loading.values()for b in bays]
    return points,origin,road,pairs

def depot_spurs(roads,hard,occupied,points,origin,road,pairs):
    extra=[];p=points.tolist()
    fixed=STRtree([s for _,s in hard]+occupied)
    avoid=[LineString(points[[a,b]]) for a,b in road]
    avoid.extend(LineString([points[a],obj['point']]) for a,obj in pairs)
    tree=STRtree(avoid)
    lookup={ki:i for i,ki in origin.items()}
    def connect(k,i,q,obj):
        if (k,i)not in lookup:
            idx=len(p);p.append(q.tolist())
            origin[idx]=(k,i)
            lookup[k,i]=idx
        pairs.append((lookup[k,i],obj))
    for n,(k,c,v)in bus_points().items():
        arc=next(row[1] for row in roads if row[0]==k)
        pick=site(k,c-4.744*v+2.264*normal(v))
        hdg=normal(site(k,c+v)-site(k,c))
        ix=np.argsort(np.linalg.norm(arc-pick,axis=1))
        def can_serve(i):
            hits=fixed.query(LineString([arc[i],pick]).buffer(1.74),predicate='intersects')
            return all(j<len(hard) and hard[j][0] in ('shuttle'+str(n),'access') for j in hits)
        i=next((int(i)for i in ix if can_serve(i)),None)
        assert i is not None and np.linalg.norm(arc[i]-pick)<36.,('Gate approach',n)
        connect(k,i,arc[i],bay(k,n,'BUS','GATE',pick,hdg))
        extra.append(LineString([pick,arc[i]]).buffer(2.82))
        for kind in ('BUS','RAMP'):
            for i in ix:
                if i<=1 or i>=len(arc)-2:continue
                u=unit(arc[i+1]-arc[i-1])
                valid=False
                for distance in (14.,17.,21.,11.):
                    for sign in (-1,1):
                        q=arc[i]+distance*sign*normal(u)
                        pad=positions(q,u,5.57 if kind=='BUS'else 4.72,2.25)
                        spur=LineString([q,arc[i]]).buffer(2.1)
                        whole=pad.union(spur)
                        if len(fixed.query(whole,predicate='intersects')):continue
                        if len(tree.query(pad,predicate='dwithin',distance=3.6)):continue
                        if any(whole.distance(e)<2.71 for e in extra):continue
                        if LineString(arc).distance(pad)<4.5:continue
                        valid=True
                        break
                    if valid:break
                if valid:
                    extra.append(whole)
                    connect(k,int(i),arc[i],bay(k,n,kind,'PARKING',q,u))
                    break
            else:raise ValueError(('Depot',n,kind))
    return np.array(p)

def reroute(roads,hard,stops,occupied,cost):
    avoid=Raster()
    for geom in occupied:avoid.poly(geom.buffer(3.64))
    cost[avoid.mask()]=-1.
    seeds,m,dist=search(cost,roads)
    # For a service inlet in a constrained gap, choose a connected approach,
    # staying clear of all other loading areas.
    obstacles=[s for _,s in hard]+occupied
    checks=STRtree(obstacles)
    for j,(label,(end,pair)) in enumerate(stops.items()):
        if np.isfinite(dist[end]) and seeds[m.traceback(end)[0]][0]==pair[0]['k']:continue
        x,y=end
        alt=sorted(((i,j)for i in range(x-21,x+22) for j in range(y-21,y+22)if np.isfinite(dist[i,j])),
                   key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
        for q in alt:
            if seeds[m.traceback(q)[0]][0]!=pair[0]['k']:continue
            if any(set(checks.query(LineString([plane(q),b['point']]),predicate='dwithin',distance=2.14))-{len(hard)+j} for b in pair):continue
            stops[label]=(q,pair);break
        else:raise ValueError(('Branch inaccessible',label,plane(end)))
    return fit_paths(stops,seeds,m)

def write_network(g,S):
    roads=route_graph(g,S)
    hard=geometry(g,S,roads)
    d,t,cost,under=raster(hard)
    seeds,m,dist=search(cost,roads)
    stops,occupied=loading(S,hard,d,t,dist,m,seeds)
    assert len(stops)==96
    points,origin,road,pairs=reroute(roads,hard,stops,occupied,cost)
    points=depot_spurs(roads,hard,occupied,points,origin,road,pairs)
    # A long chord may cross a taxiway only once. Split that section so a
    # protected crossing does not hide the road hundreds of metres away.
    refined=[];pts=points.tolist()
    for a,b in road:
        x,y=points[[a,b]]
        L=np.linalg.norm(y-x)
        segments=max(1,math.ceil(L/16.75))
        A=np.linspace(x,y,segments+1)
        def mark(q):return t[rc(q)]>21. or under[rc(q)]
        if segments>1 and (any(under[rc(q)]for q in A) or not all(mark(q)for q in A)):
            indices=[a,*range(len(pts),len(pts)+segments-1),b]
            pts.extend(A[1:-1].tolist())
            refined.extend(zip(indices,indices[1:]))
        else:refined.append((a,b))
    points=np.array(pts)
    road=refined
    bounds=STRtree([s for _,s in hard]+occupied)
    visible=[]
    length=0.;margin=100.;lengths=[]
    for a,b in road:
        path=LineString(points[[a,b]])
        length+=path.length
        lengths.append(path.length)
        j=bounds.nearest(path)
        safe=path.distance(bounds.geometries[j])
        assert safe>=1.96,(a,b,safe,hard[j][0]if j<len(hard)else list(stops)[j-len(hard)])
        margin=min(margin,safe)
        Q=np.linspace(points[a],points[b],max(2,1+math.ceil(path.length*.25)))
        clear=safe>3.91 and all(t[rc(q)]>20. and not under[rc(q)] for q in Q)
        visible.append((a,b,int(clear)))
    print('Roads',len(road),'nodes',len(points),'ties',len(origin),'stops',len(pairs),'length',round(length,1),
          'min segment',round(min(lengths),2),'min edge',round(margin,2),'painted',sum(x[-1]for x in visible))
    print('Garage distances')
    for a,b in pairs:
        if b['role']!='PARKING':continue
        k,q,v=bus_points()[b['gate']]
        print(b['gate'],b['service'],int(np.linalg.norm(b['point']-site(k,q))),b['point'].round(1))
    data=dict(credit='© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright',
        note='Derived for entertainment only. Approximate airside service routes in aligned metres. Do not use for operations.',
        points=points,origin=origin,roads=visible,stands=pairs)
    CONFIG.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),default=lambda a:a.round(5).tolist() if isinstance(a,np.ndarray)else int(a)),'utf8')
if __name__=='__main__':write_network(*build_network())
