"""Lay out area lights for the remote aprons, with one shared lamp asset.
The luminaire types follow photographs. Locations are an indicative scenery fit.
"""
from clearance import *
from ramp_roads import network as buslanes
import shapely as sh
from scipy.spatial.distance import cdist
def fixed(g,S,roads):
    vols=masks(g,S,roads)
    vols.extend(x for group in obstructions(g,S,roads) for x in group)
    # Terminal service entries, roads and passenger equipment bays.
    p,segments,stops=buslanes()
    vols.extend(('vehicle',LineString(p[[i,j]]).buffer(5.2,quad_segs=3))for i,j,_ in segments)
    for i,row in stops:
        q=np.array(row['point']);v=np.array(row['axis'])
        size=7.47 if row['service']=='BUS' else 5.77
        vols.append(('spur',LineString([p[i],q]).buffer(3.39)))
        vols.append(('vehicleBay',LineString([q-size*v,q+size*v]).buffer(3.81)))
    vols.extend(('taxi',LineString(P[idx]).buffer(32.7,quad_segs=3))for n,idx in W['taxiway'])
    vols.extend(('runway',LineString(P[idx]).buffer(185.2,quad_segs=4))for n,idx in W['runway'])
    vols.extend(('lead',LineString(s['lead']).buffer(23.85))for s in S.values())
    for typ,level,q in json.loads((ROOT/'assets/district.json').read_text('utf8'))['data']['building']:
        h=Polygon(q).buffer(0)
        if 40<h.area<95500:vols.append(('aux',h.buffer(2.,quad_segs=2)))
    vols.extend([('central',box(-222,-708,222,825)),('approach',box(-128,-938,125,894)),
                 ('south',Point(-211,-1251).buffer(109)),('north',Point(173,1493).buffer(121))])
    return vols
def fit(g,S):
    roads=route_graph(g,S)
    vol=fixed(g,S,roads)
    tree=STRtree([p for _,p in vol])
    prior=np.array([np.array(p.centroid.coords)[0]for name,p in vol if name.startswith('mast')])
    pts={n:s for n,s in S.items()if s['kind']!='gate'}
    # A few classes of regular setback behind the stand nose and lateral
    # offsets corresponding to the space between neighbouring aircraft.
    cand=[];pen=[]
    for n,s in pts.items():
        r=s['radius'];q=s['xy'];v=s['axis'];u=normal(v)
        for d in (21.,15.,10.,27.,33.,39.,6.,-5.93):
            for t in (r+2.6,-r-2.6,r+.4,-r-.4,r*.74,-r*.74,0.,r*.32,-r*.32):
                cand.append(q-v*(r+d)+u*t);pen.append(abs(d-18.)*.019+abs(r+2.6-abs(t))*.013)
    cand=np.array(cand);pen=np.array(pen)
    hit=tree.query(sh.points(cand),predicate='dwithin',distance=2.35)[0]
    ok=cdist(cand,prior).min(axis=1)>66.
    ok[hit]=False
    cand=cand[ok];pen=pen[ok]
    centers=np.array([s['xy'] for s in pts.values()])
    d=cdist(cand,centers)
    need=cdist(centers,prior).min(axis=1)
    used=[]
    for radius,space in [(68.,78.),(94.,63.)]:
        while True:
            scores=(np.clip(1.-(d/radius)**3,0.,1.)*(need>radius)).sum(axis=1)-pen*.23
            if used:scores[cdist(cand,np.array(used)).min(axis=1)<space]=-10.
            i=scores.argmax()
            if scores[i]<.097:break
            used.append(cand[i]);need=np.minimum(need,d[i])
    out=np.array(used).round(3).tolist()
    out.sort(key=lambda a:(round(a[1]/100.),a[0]))
    print(len(out),'masts;',round(need.mean(),1),'mean distance;',[(n,round(r,1))for n,r in zip(pts,need)if r>94])
    (ROOT/'assets/floods.json').write_text(json.dumps(out,indent=1),'utf8')
if __name__=='__main__':fit(*build_network())
