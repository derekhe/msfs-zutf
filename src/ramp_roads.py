"""Passenger bus roads, paved service inlets and markings for remote aprons."""
from plan import *
from collections import defaultdict
from functools import lru_cache

@lru_cache(None)
def network():
    d=json.loads((ASSETS/'service_routes.json').read_text('utf8'))
    return np.array(d['points']),d['roads'],d['stands']

def pads(stands):
    # Explicit concrete under both remote loading positions. At the buildings
    # cover only the garage bays outside of the already-paved curb.
    p,roads,stops=network()
    ties=defaultdict(list)
    for i,row in stops:
        if row['role']=='GATE':continue
        a=np.array(row['point'])
        u=np.array(row['axis'])
        v=normal(u)
        d=8.641 if row['service']=='BUS' else 6.377
        side=3.163
        parts=[p[i]+v*3.27,p[i]-v*3.27,a+d*u+v*side,a-d*u+v*side,a-d*u-v*side,a+d*u-v*side]
        if row['role']=='PARKING':
            yield sh.MultiPoint(parts).convex_hull
        else:
            label=row['stand']
            s=stands[label]
            front=s['xy']-s['axis']*(s['radius']-1.42)
            ties[label].extend([*parts,front-12.51*normal(s['axis']),front+12.51*normal(s['axis'])])
    assert len(ties)==96
    # Carry the concrete edge through a row of bays. An isolated trapezoid
    # at each nose would leave grass slivers cutting across loading areas.
    for label,parts in ties.items():
        yield sh.MultiPoint(parts).convex_hull
        s=stands[label]
        other=str(int(label)+1)
        if other not in ties:continue
        r=stands[other]
        sep=s['xy']-r['xy']
        if s['axis']@r['axis']<.992 or np.linalg.norm(sep)>114. or abs(sep@s['axis'])>5.12:continue
        yield sh.MultiPoint(parts+ties[other]).convex_hull

def paths():
    points,links,stops=network()
    visible=[points[[a,b]]for a,b,k in links if k]
    # Tracks end at the taxiway crossing. Keep these edges open.
    surf=sh.union_all([LineString(c).buffer(3.22,quad_segs=3)for c in visible]).simplify(.128)
    mid=sh.line_merge(sh.multilinestrings(np.array(visible)))
    return surf,[q for q in sh.get_parts(mid) if q.length>8.]

def paint(network_data,service_arcs):
    D.group(SITE+'/02  停机位与滑行线','地服路面 · 远机坪')
    road,centres=paths()
    # Base and solid shoulders are native Vehicle paths in the simulator.
    D.poly('asphalt2',road,-.073)
    for curve in outlines(road.buffer(-.214,quad_segs=2)):
        D.ribbon('traffic',curve,.13,-.034)
    D.group(SITE+'/07  机位标线','地服路面 · 白色虚线')
    starts=[];ends=[]
    for line in centres:
        span=np.arange(1.44,line.length-2.76,5.764)
        if len(span):
            starts.extend(sh.get_coordinates(sh.line_interpolate_point(line,span)))
            ends.extend(sh.get_coordinates(sh.line_interpolate_point(line,span+2.28)))
    if starts:
        p,q=np.asarray(starts),np.asarray(ends)
        v=normal(unit(q-p))*.075
        D.quads('traffic',xyz(np.stack([p-v,q-v,q+v,p+v],axis=1),-.032))
    markings()
    from ramp_paint import livery
    livery(network_data,service_arcs,centres)

def markings():
    # Vehicle bays sit perpendicular to the nose, with open sides for access.
    # Use broken white corners so the two types of bay are distinct from the
    # yellow stop bars and from the red aircraft envelopes.
    D.group(SITE+'/07  机位标线','地服 · 车位边角及停止线')
    for i,row in network()[2]:
        if row['role']=='GATE':continue
        bus=row['service']=='BUS'
        x=7.23 if bus else 5.51
        y=2.173 if bus else 1.946
        with D.frame([*row['point'],0],atan2(row['axis'][1],row['axis'][0])):
            aa=[];bb=[]
            for s in [-1.,1.]:
                for t in [-1.,1.]:
                    aa.extend([[s*(x-1.672),t*y],[s*x,t*(y-1.046)]])
                    bb.extend([[s*(x-.06),t*y],[s*x,t*(y+.06)]])
                for j in [-1.,1.]:
                    aa.append([s*.915,j*y]);bb.append([s*(x-3.413),j*y])
            aa.append([x-.536,-1.128]);bb.append([x-.536,1.128])
            aa.append([x-1.481,0.]);bb.append([x-.593,0.])
            if row['role']=='PARKING':
                for j in range(6):
                    h=-1.73+j*.575
                    aa.append([-x+.12,h]);bb.append([-x+.87,h+.523])
            a,b=np.array(aa),np.array(bb)
            v=normal(unit(b-a))*.068
            D.quads('traffic',xyz(np.stack([a-v,b-v,b+v,a+v],axis=1),-.018))

def scenes():
    from ground_service import shuttle
    D.group(SITE+'/01  近机位','静态摆渡示例 · 远机坪')
    for i,row in network()[2]:
        if row['role']=='PLANE' and row['stand']in ('262','178','291','167','274'):
            with D.frame([*row['point'],-.046],atan2(row['axis'][1],row['axis'][0])):
                if row['service']=='BUS':shuttle(6500+int(row['stand']))
                else:
                    from passenger_steps import steps
                    steps(7100+int(row['stand']))
    D.camera('135   262 号机位  |  Remote stand 262',[211.31,-941.443,5.69],[191.137,-914.299,4.14],38,ev=.31)
    D.camera('136   南机坪勤务道路  |  Apron road',[135.44,-1006.24,80.659],[290.786,-707.79,6.04],49,ev=.21)
    D.camera('137   远机坪蓝调  |  Remote apron at dusk',[153.735,-954.73,6.086],[209.453,-896.205,5.571],45,ev=.062)
    D.camera('142   南机坪  |  Ground transfer',[213.171,-940.41,3.326],[191.626,-918.105,4.032],38.61,ev=.052)
    D.camera('143   机坪灯带  |  Apron lights',[363.342,-1113.21,134.019],[80.288,-325.648,12.449],47.113,ev=.389)
