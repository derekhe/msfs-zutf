"""Check the full-scale artwork against the closest docking hardware.
Only scenery design assumptions; MSFS chooses its own IK path in flight.
"""
from articulation import b,kit,approach,fit,pier_positions,ROOT
from dock_display import anchor
from stand_ids import STOW_YAW
import numpy as np, math, json, collections
from shapely.geometry import MultiPoint,Polygon
import shapely as sh
from scipy.spatial import ConvexHull
def hulls():
    model=kit.Model();joints=b.rig(model)
    points=collections.defaultdict(list)
    for mesh in model.meshes.values():
        if mesh.name=='FixedPost':continue
        points[mesh.name.split(' · ')[0]].extend(mesh.verts)
    hull={}
    for joint,chunks in points.items():
        a=np.vstack(chunks).astype(float)
        hull[joint]=a[ConvexHull(a).vertices]
    return joints,hull
def rotation(u):return np.array([[u[0],-u[1]],[u[1],u[0]]])
def matrix(n,s):
    v=s['axis'];a=math.radians(STOW_YAW.get((s['number'],s['suffix']),0.))
    transform=np.eye(4);transform[:2,:2]=rotation(v)@rotation((math.cos(a),math.sin(a)))
    transform[:2,3]=s['pivot']
    return transform,a
def sweeps(n,s,joints,hull,frames):
    transform,rest=matrix(n,s)
    cases=[('narrow',12.75,1.926,3.5)]
    if s['heavy']:cases.append(('wide',23.2,2.93,4.86))
    for typ,forward,r,h in cases:
        v,h=approach(s,forward,r,h)
        turn,pitch,sl,strut,valid=fit(v,h)
        assert valid,(n,typ)
        for k,t in enumerate(np.linspace(0.,1.,frames)):
            ext=np.array(sl)*t+np.array(b.SLIDES)*(1.-t)
            slope=b.BANK*(1-t)+pitch*t
            leg=b.MOUNT+math.sin(slope)*(sum(ext)+b.G1)-math.cos(slope)*b.BRACKET-b.TYRE
            a=b.pose(joints,ext,slope,(turn-rest)*t,(math.pi/2-turn)*t,leg)
            assert abs(a['Pavement'][2,3])<.001
            p=[]
            for joint,points in hull.items():
                mat=transform@a[joint]
                xy=points@mat[:2,:3].T+mat[:2,3]
                p.append(sh.convex_hull(sh.multipoints(xy)))
            yield typ,k,sh.union_all(p)
def check():
    S=pier_positions()
    frames=25
    keys=list(S);joints,hull=hulls()
    screens=[];pivots=[]
    for n,s in S.items():
        # Encloses visor and both ends of the 3.19 m face. Include the foot
        # even though the moving upper galleries are well above ground.
        screens.append(Polygon(np.array([[-.63,-1.603],[.77,-1.603],[.77,1.603],[-.63,1.603]])@rotation(s['axis']).T+anchor(s)).union(sh.Point(anchor(s)).buffer(.883)))
        pivots.append(s['pivot'])
    areas={};separation=[];distances=[];samplecount=0
    tree=sh.STRtree(screens)
    for i,(n,s) in enumerate(S.items()):
        tests=list(sweeps(n,s,joints,hull,frames))
        samplecount+=len(tests)
        poses=np.array([r[2]for r in tests])
        areas[n]=(tests,poses)
        nc=tree.query(sh.Point(s['pivot']).buffer(52))
        gap=sh.distance(poses[:,None],tree.geometries[nc][None,:])
        j,k=np.unravel_index(gap.argmin(),gap.shape)
        distances.append((round(float(gap[j,k]),3),n,keys[nc[k]],*tests[j][:2]))
        for t in np.flatnonzero(np.linalg.norm(np.asarray(pivots)-s['pivot'],axis=1)<63):
            if t>=i:continue
            other=keys[t];records,part=areas[other]
            if np.linalg.norm(pivots[t]-pivots[i])>=12 and not sh.intersects(sh.box(*sh.total_bounds(poses)).buffer(1.),sh.box(*sh.total_bounds(part))):continue
            gap=sh.distance(poses[:,None],part[None,:])
            j,k=np.unravel_index(gap.argmin(),gap.shape)
            separation.append((round(float(gap[j,k]),3),n,other,*tests[j][:2],*records[k][:2]))
    distances.sort();separation.sort()
    report=dict(scope='LOD0 moving assemblies, convex XY hull per joint. 25 equally spaced positions, linear interpolation of joint angles and extensions with wheel height corrected, independently paired adjacent bridges. Rectangular VDGS head plus pedestal footprint. No third-party aircraft or runtime IK timing.',
        stands=len(keys),doorCases=samplecount//frames,sampledPoses=samplecount,
        reoriented={k:v for k,s in S.items() if (v:=STOW_YAW.get((s['number'],s['suffix']),0.))},
        minDisplayClearanceM=distances[0][0],minAdjacentBridgeGapM=separation[0][0],
        displayContacts=[r for r in distances if r[0]==0],
        bridgeContacts=[r for r in separation if r[0]==0],
        nearestDisplays=distances[:8],nearestBridgePairs=separation[:8])
    print('Minimum clearances and collisions',distances[:3],separation[:6],flush=True)
    (ROOT/'docs/bridge_sweep.json').write_text(json.dumps(report,indent=2),'utf8')
    return report
if __name__=='__main__':
    r=check()
    if r['displayContacts'] or r['bridgeContacts']:raise SystemExit(1)
