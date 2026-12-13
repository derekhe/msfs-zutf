"""Optional, linked non-operating aircraft for the native Blender scene.
They are excluded from scenery exports so the simulator can supply live traffic.
"""
from plan import *
from collections import Counter
WORK=ROOT/'work'

def envelope():
    # Top-view outline, including winglets, fan cases and tailplanes.
    side=[(-18.76,.172),(-17.81,1.04),(-14.7,1.956),(-5.01,1.952),(-4.59,4.21),
          (-6.727,4.39),(-6.727,7.997),(-2.22,8.05),(1.427,16.24),
          (3.132,17.937),(5.374,17.937),(4.82,2.066),(10.42,1.963),(15.15,6.201),
          (17.49,6.201),(16.056,.886),(18.8,.243)]
    return Polygon(side+[(x,-y)for x,y in side[::-1]]).buffer(.491,quad_segs=3)

def selection(g,S,roads):
    from clearance import masks,obstructions
    from jetway import layout,arms
    from envelope import anchors
    from ramp_roads import network
    from floodlight import layout as lamp_sites
    volumes=[p for name,p in masks(g,S,roads) if not name.startswith(('aircraft','arm'))]
    volumes.extend(p for group in obstructions(g,S,roads)for name,p in group)
    vehicles,edges,locations=network()
    volumes.extend(LineString(vehicles[[i,j]]).buffer(3.23,quad_segs=3)for i,j,_ in edges)
    for i,data in locations:
        if data['role']!='PLANE':continue
        c=A(data['point']);u=A(data['axis'])
        length=7.08 if data['service']=='BUS' else 5.1
        volumes.append(LineString([c+length*u,c-length*u]).buffer(2.201,cap_style=2))
    volumes.extend(Point(q).buffer(.88,quad_segs=3)for q in lamp_sites())
    from service_lanes import infill
    volumes.extend(Point(x['at']).buffer(.86)for x in infill().values())
    for k in [-1,1]:
        for n,(p,v,ang,l) in anchors(k).items():
            root=p+v*layout(n,l)[2]
            for y,t,span in arms(n):
                q=root+normal(v)*y
                tip=q+(v*cos(t)+normal(v)*sin(t))*(span+3.271)
                volumes.append(LineString(site(k,[q,tip])).buffer(2.364,quad_segs=3))
    tree=sh.STRtree(volumes)
    craft=envelope()
    rng=np.random.default_rng(8741)
    priority={'262','167','291','178','274','101','246','143','118','231','120','216','111','179','295','280','612','510'}
    # Preserve close-ups, apron paint reviews and the animated 233 scene.
    reserved={'233','219','221','220','145','144','209','108L','108R','137L','137R','252','107','224','232','235','241','251'}
    choices=[]
    for n,s in S.items():
        if n in reserved:continue
        v=s['axis'];q=s['xy']
        shape=sh.transform(craft,lambda a:a@np.stack([v,normal(v)])+q)
        if len(tree.query(shape,predicate='intersects')):continue
        type_='cargo' if int(n[:3])>=500 else s['kind'];category=type_+('West' if q[0]<0 else 'East')
        score=rng.random()-(2 if n in priority else 0.)
        choices.append((score,n,category,shape))
    limits={'gateWest':14,'gateEast':14,'rampWest':7,'rampEast':10,'cargoWest':4,'cargoEast':8}
    footprints=[];roll=[];stats=Counter()
    print('Candidates',Counter(t for _,_,t,_ in choices))
    for score,n,t,shape in sorted(choices):
        if stats[t]>=limits[t]:continue
        if any(x.distance(shape)<(1.613 if score<0 else 21.81) for x in footprints):continue
        s=S[n];u=s['axis'];p=s['xy']
        roll.append(dict(stand=n,xy=p.tolist(),angle=atan2(u[1],u[0]),zone=t,
              colour=int(rng.integers(0,6))))
        footprints.append(shape)
        stats[t]+=1
    print('Parked',len(roll),stats)
    return roll
def prepare(roll):
    from airliner import airliner
    m=Model()
    airliner(m,'airLivery')
    meshes=[];binary={}
    for i,obj in enumerate(m.meshes.values()):
        meshes.append([obj.name,list(obj.slots.keys()),obj.smooth])
        for prefix,items in zip('vfm',[obj.verts,obj.tris,obj.mids]):binary[prefix+str(i)]=np.concatenate(items)
        assert not obj.uv
    np.savez(WORK/'static_aircraft.npz',**binary)
    data={'models':meshes,'locations':roll}
    (WORK/'static_aircraft.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
    (ROOT/'docs/parked_display.json').write_text(json.dumps(dict(
      scope='Optional visual examples. No static aircraft are shipped in the simulator.',
      uniqueMeshes=len(meshes),aircraft=len(roll),stands=[m['stand']for m in roll]),indent=2),'utf8')
if __name__=='__main__':
    import sys
    sys.path.insert(0,str(ROOT/'src/msfs'))
    from airside import build_network
    from service_lanes import route_graph
    g,S=build_network()
    prepare(selection(g,S,route_graph(g,S)))

def views(S):
    for n in ['262','143','291','612']:
        s=S[n]
        v=s['axis']
        with D.frame([*s['xy'],0],atan2(v[1],v[0])):
            if n=='262':
                D.camera('148   远机位接机  |  Boarding at 262',[-41.384,-24.744,3.115],[-12.341,2.46,4.21],32.1,ev=.247)
                D.camera('149   远机位夜航  |  South side at dusk',[-37.61,-17.1,5.197],[-16.508,3.11,4.442],28.04,ev=.368)
                D.camera('150   南区接驳  |  Aircraft and apron',[-125.,-79.,43.11],[-2.,45.38,3.71],52.4,ev=.186)
            elif n=='143':
                D.camera('151   143 号桥与塔台  |  South pier',[53.175,-23.739,14.296],[-14.,9.77,10.481],42.1,ev=.159)
            elif n=='291':
                D.camera('152   T2 北场  |  North apron',[27.21,-71.59,11.226],[-9.62,.477,5.842],47.15,ev=.221)
            elif n=='612':
                D.camera('153   东机坪  |  Eastern remote stands',[89.13,-22.368,17.44],[-14.,13.42,6.9],43.1,ev=.129)
