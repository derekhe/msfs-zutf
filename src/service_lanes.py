"""Service roads beneath the fixed boarding galleries, shared by Blender and MSFS.
Two independent curb arcs are joined to the simulator's taxi graph through stand gaps.
These are purpose-built simulation routes, not an AIP survey.
"""
from plan import *
from envelope import anchors
from scipy.spatial import cKDTree
from shapely import STRtree
WIDTH=8.4
def infill():
    path=ASSETS/'infill.json'
    return json.loads(path.read_text('utf8')) if path.exists() else {}
def mast_local(num):
    n=int(num[:3])
    w=26 if '/' in num or n%4==1 else 18.4
    return {237:(-4.5,-15.1),251:(-1.81,-13.2)}.get(n,(-7.62,-w+1.34))
def mast_position(num,p,v,span):
    x,y=mast_local(num)
    return p+(span-.1+x)*v+y*normal(v)
def curb():
    path=sh.line_merge(rim.buffer(7.84).exterior.difference(rect(-100,-244,234,245)))
    assert path.geom_type=='LineString'
    return samples(np.asarray(path.coords),9.3)
def route_graph(g,stands):
    # Explicit exclusion around parked aircraft, bridge heads and terminal walls.
    from dock_display import anchor
    blocks=[]
    for s in stands.values():
        blocks.append(Point(s['xy']).buffer(s['radius']+3.64,quad_segs=12))
        if s['kind']=='gate':
            p=s['pivot'];axis=s['axis']
            blocks.append(Point(anchor(s)).buffer(5.701))
            blocks.append(LineString([p-5*axis,p+3.65*axis]).buffer(6.64))
            blocks.append(LineString([p+2*axis,p+19*axis]).buffer(5.84))
    for k in (-1,1):
        blocks.append(Polygon(site(k,np.asarray(ground.exterior.coords))).buffer(4.))
        for n,(a,v,ang,span) in anchors(k).items():
            blocks.append(LineString(site(k,np.array([a,a+v*span]))).buffer(4.4))
            if int(n[:3])%2 or 141<=int(n[:3])<=145:
                blocks.append(Point(site(k,mast_position(n,a,v,span))).buffer(5.63))
    tree=STRtree(blocks)
    nodes=[n for n in g if max(abs(g.nodes[n]['xy']))<1025 and any(e['kind']=='taxiway' for e in g[n].values())]
    points=np.array([g.nodes[n]['xy']for n in nodes])
    kdt=cKDTree(points)
    def clear(p,q):
        return not len(tree.query(LineString([p,q]),predicate='intersects'))
    def spread(candidates,limit,spacing):
        accept=[]
        for score,i,x in sorted(candidates,key=lambda c:c[0]):
            if any(abs(i-j)<spacing for j,y in accept):continue
            accept.append((i,x))
            if len(accept)>=limit:break
        return sorted(accept,key=lambda c:c[0])
    result=[]
    for k in (-1,1):
        p=site(k,curb());u=unit(np.gradient(p,axis=0))
        v=normal(u)
        if Point(p[20]+v[20]*16).within(Polygon(site(k,np.asarray(building.exterior.coords)))):v=-v
        possible=[];bays=[]
        for i,a in enumerate(p):
            if i<2 or i>len(p)-3:continue
            b=a+v[i]*15.
            if clear(a,b):
                bays.append((abs((i+17)%56-28),i,b))
            for n in kdt.query_ball_point(a,176.):
                d=points[n]-a;dist=np.linalg.norm(d)
                if dist<12. or d@v[i]<.65*dist:continue
                if clear(a,points[n]):
                    possible.append((dist+.41*abs(d@u[i]),i,nodes[n]))
        joins=spread(possible,6,38)
        assert joins,('no service link',k)
        bays=spread([b for b in bays if all(abs(b[1]-j)>2 for j,_ in joins)],6,31)
        # A real road's modest straight sections don't require a vertex every 9 m.
        use={0,len(p)-1,*[i for i,b in joins+bays]}
        for i in range(1,len(p)-1):
            if i%3==0 or np.linalg.norm(u[i+1]-u[i-1])>.027:use.add(i)
        keep=sorted(use)
        filtered={old:i for i,old in enumerate(keep)}
        result.append((k,p[keep],[(filtered[i],idx) for i,idx in joins],[(filtered[i],q) for i,q in bays]))
    return result
def report(g,S,lanes):
    for k,p,joins,bays in lanes:
        c=LineString(p)
        minimum=min(c.distance(Point(s['xy']))-s['radius'] for s in S.values())
        print('Service road',k,round(c.length,1),'m',len(p),'points',len(joins),'links',len(bays),'depots. Aircraft margin',round(minimum-WIDTH/2,2))
        assert minimum>WIDTH/2
