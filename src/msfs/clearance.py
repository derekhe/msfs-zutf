"""Evaluate vertical equipment around stands in the local ground plane.
Synthetic footprint check; not certification for real vehicle use.
"""
from airside import *
from plan import site,building,normal
from levels import bus_data,PARKED_SHUTTLES
from shapely import Polygon,box,union_all
from equipment import pads
from service_lanes import route_graph,WIDTH,mast_position
from dock_display import anchor
from itertools import combinations
def masks(g,S,roads):
    nearby=[]
    for k,arc,joins,bays in roads:
        nearby.append(('wall',Polygon(site(k,np.asarray(building.exterior.coords)))))
        nearby.append(('lane',LineString(arc).buffer(WIDTH/2)))
        for i,j in joins:nearby.append(('exit',LineString([arc[i],g.nodes[j]['xy']]).buffer(3.846)))
        for i,q in bays:nearby.append(('bay',LineString([arc[i],q]).buffer(4.12,cap_style=3)))
        for n,(a,v,ang,l) in anchors(k).items():
            nearby.append(('bridge'+n,LineString(site(k,np.array([a,a+v*(l-5.)]))).buffer(3.22)))
    for n,s in S.items():
        nearby.append(('aircraft'+n,Point(s['xy']).buffer(s['radius'],quad_segs=32)))
        if s['kind']=='gate':
            from stand_ids import stowed_axis
            p=s['pivot'];v=stowed_axis(s)
            nearby.append(('pivot'+n,Point(p).buffer(4.86)))
            nearby.append(('arm'+n,LineString([p,p+20.7*v]).buffer(2.43)))
    return nearby
def obstructions(g,S,roads):
    poles=[]
    for k in (-1,1):
        for n,(a,v,ang,l)in anchors(k).items():
            m=int(n[:3])
            if m%2 or 141<=m<=145:
                xy=site(k,mast_position(n,a,v,l))
                poles.append(('mast'+n,Point(xy).buffer(.71)))
    displays=[('dgs'+n,Point(anchor(s)).buffer(1.606))for n,s in S.items()if s['kind']=='gate']
    equipment=[]
    for k,c,a,n in pads(g,S,roads):
        u=np.array([math.cos(a),math.sin(a)])
        equipment.append(('gse'+str(n),LineString([c-8.516*u,c+8.516*u]).buffer(1.582,cap_style=2)))
    for x,y,count in [(695.36,-702.26,13),(623.725,-643.44,9)]:
        equipment.append(('bus',box(x-10,y-count*2.58,x+10,y+count*2.58)))
    for k in [-1,1]:
        for gate,q,d in bus_data(k):
            if gate in PARKED_SHUTTLES:
                a=site(k,[q-4.744*d+normal(d)*u for u in (-4.76,9.29)])
                equipment.append(('shuttle'+str(gate),LineString(a).buffer(1.917,cap_style=2)))
    return poles,displays,equipment
def column_lanes(g,S,roads):
    from ramp_roads import network
    from jetway import layout,pier_stations,arms
    p,edges,stops=network()
    paths=[('service'+str(i),LineString(p[[a,b]]),3.22) for i,(a,b,_) in enumerate(edges)]
    paths.extend(('connection'+str(i),LineString([p[i],r['point']]),2.305)for i,r in stops)
    for k,arc,joins,bays in roads:
        paths.append(('curb'+str(k),LineString(arc),WIDTH*.5))
        paths.extend(('exit'+str(i),LineString([arc[i],g.nodes[j]['xy']]),3.7)for i,j in joins)
        paths.extend(('depot'+str(i),LineString([arc[i],q]),4.1)for i,q in bays)
    tree=STRtree([x[1]for x in paths])
    low=12.;total=0;bad=[]
    for k in (-1,1):
        for label,(c,d,a,l) in anchors(k).items():
            w,b,rot=layout(label,l)
            posts=[('pier '+label+' '+str(i),Point(site(k,c+x*d)).buffer(.714))for i,x in enumerate(pier_stations(label,b))]
            total+=len(posts)
            width=max(w+.91,max(abs(y)for y,_,_ in arms(label))*2+4.13)
            core=Polygon(site(k,[c+(b+1.26+f*2.836)*d+normal(d)*s*(width-.64)*.5 for f,s in [(-1,-1),(-1,1),(1,1),(1,-1)]]))
            for name,obj in posts+[('foundation '+label,core)]:
                for ix in tree.query(obj,predicate='dwithin',distance=9.81):
                    desc,path,r=paths[ix];gap=path.distance(obj)-r
                    low=min(low,gap)
                    if gap<0.:bad.append([name,desc,round(gap,3)])
    return {'columns':total,'laneSegments':len(paths),'leastLateralMarginM':round(low,3),'conflicts':bad}
def evaluate(g,S):
    roads=route_graph(g,S)
    test=masks(g,S,roads)
    poles,displays,equipment=obstructions(g,S,roads)
    columns=column_lanes(g,S,roads)
    bad=columns['conflicts'].copy()
    all_m=test+poles+displays+equipment
    tree=STRtree([a[1]for a in all_m])
    for i in range(len(test),len(all_m)):
        name,s=all_m[i]
        for j in tree.query(s,predicate='intersects'):
            if i<=j:continue
            m,p=all_m[j]
            bad.append((name,m,round(p.intersection(s).area,1)))
    from mast_fit import fixed
    from floodlight import layout
    new=layout()
    blockers=fixed(g,S,roads)
    look=STRtree([s for _,s in blockers])
    for j,p in enumerate(new):
        b=Point(p).buffer(.877)
        for idx in look.query(b,predicate='intersects'):bad.append(('apronMast'+str(j),blockers[idx][0],1))
        if any(np.linalg.norm(np.subtract(p,q))<60. for q in new[:j]):bad.append(('mastSpacing',j,1))
    from service_lanes import infill
    curb_lights=infill()
    for name,item in curb_lights.items():
        b=Point(item['at']).buffer(.774)
        for idx in look.query(b,predicate='intersects'):
            if blockers[idx][0] not in ('central','approach'):bad.append(('mast'+name,blockers[idx][0],1))
        if any(b.distance(Point(p))<1. for p in new):bad.append(('curb_mast',name,1))
    ng=len(poles)+len(curb_lights)
    print('Obstacles',ng+len(new),'masts',len(displays),'displays',len(equipment),'equipment areas','intersections',len(bad),bad[:32])
    (ROOT/'docs/equipment_clearance.json').write_text(json.dumps({'scope':'Approximate ground footprints for the scenery. No aircraft-specific clearance claim.',
        'masts':ng+len(new),'atGates':ng,'remote':len(new),'displays':len(displays),'equipmentAreas':len(equipment),'supportCheck':columns,'crossings':bad},indent=2),'utf8')
    return bad
if __name__=='__main__':evaluate(*build_network())
