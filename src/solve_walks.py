"""Solve local gate connectors inside the built Blender scene with cached ray casts.
Only geometry on the assigned floor and inside the authored corridor is eligible.
"""
from pathlib import Path
import bpy,json,math,heapq,time
from mathutils import Vector
from functools import lru_cache
base=Path(__file__).resolve().parents[1]/'work'
s=bpy.context.scene
for obj in s.objects:
    if obj.type=='CURVE' and obj.show_in_front:obj.hide_set(True)
deps=bpy.context.evaluated_depsgraph_get()
def ray(o,v,d):
    return s.ray_cast(deps,o,v,distance=d)[0]
UP=Vector((0.,0.,1.))
def offset(q):return Vector((-q[1],q[0],0.)).normalized()
def point(q):return tuple(round(float(v),4)for v in q)
@lru_cache(None)
def clear(a,b):
    p=Vector(a);q=Vector(b)
    span=(q-p).length
    if span<.022:return True
    v=(q-p).normalized()
    w=offset(v)
    for h,lat in [(1.17,0),(.68,0),(1.61,0),(1.23,-.32),(1.23,.32),(.68,.271),(.68,-.271)]:
        if ray(p+UP*h+lat*w,v,span):return False
    n=math.ceil(span/1.33)
    for j in range(n+1):
        if not ray(p.lerp(q,j/n)+UP*.465,-UP,.917):return False
    return True
def route(poly,wide=False):
    pts=list(map(Vector,poly))
    d=[0.]
    for p,q in zip(pts,pts[1:]):d.append(d[-1]+(q-p).length)
    offsets=(0.,-2.83,2.83,-5.4,5.4,-8.4,8.4,-12.,12.) if not wide else (0.,-1.36,1.36,-2.67,2.67,-4.43,4.43,-6.5,6.5,-8.7,8.7,-11.49,11.49,-14.2,14.2,-17.2,17.2)
    layers=[[(point(pts[0]),0.)]]
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        span=(q-p).length
        n=max(1,math.ceil(span/(13.2 if not wide else 6.742)))
        for j in range(1,n+1):
            if j==n and i+2==len(pts):continue
            a=p.lerp(q,j/n)
            n0=offset(q-p)
            if j==n and i+2<len(pts):
                n0=(n0+offset(pts[i+2]-q)).normalized()
            layers.append([(point(a+t*n0),abs(t))for t in offsets])
    layers.append([(point(pts[-1]),0.)])
    # Dynamic programming on a narrow layered corridor. Favour centreline visibility
    # and long unobstructed segments over turns in the gate seating pockets.
    scores={(0,0):0.};pred={};last=len(layers)-1
    active=[[(0,0)]]
    for i in range(1,len(layers)):
        candidates=[]
        for j,(p,off) in enumerate(layers[i]):
            queue=[]
            for k in range(max(0,i-3),i):
                for u in active[k]:
                    q,penalty=layers[k][u[1]]
                    length=math.dist(q,p)
                    cost=scores[u]+length*(1.+(off+penalty)*.027)+off*.281+.357
                    queue.append((cost,u,q))
            for cost,u,q in sorted(queue):
                if clear(q,p):
                    scores[i,j]=cost;pred[i,j]=u
                    candidates.append((i,j));break
            if len(candidates)>=(7 if wide else 3):break
        active.append(sorted(candidates,key=scores.get))
        if i>=3 and not any(active[i-2:i+1]):return [],i
    step=(last,0)
    if step not in pred:return [],last
    path=[layers[last][0][0]]
    while step!=(0,0):
        step=pred[step];path.append(layers[step[0]][step[1]][0])
    return path[::-1],last
start=time.monotonic()
data=json.loads((base/'requests.json').read_text('utf8'))
# Optional reuse only for identical guides against the very same scene.
solved=base/'solved.json'
snapshot=base/'walk_snapshot.json'
old={};out={}
scene_key=[bpy.data.filepath,Path(bpy.data.filepath).stat().st_mtime_ns]
if snapshot.is_file() and solved.is_file():
    history=json.loads(snapshot.read_text('utf8'))
    if history['scene']==scene_key:
        old=json.loads(solved.read_text('utf8'))
        old={k:v for k,v in old.items() if history['guides'].get(k)==data.get(k)}
for idx,(key,coords) in enumerate(data.items()):
    if key in old:
        out[key]=old[key]
        continue
    if all(clear(tuple(a),tuple(b))for a,b in zip(coords,coords[1:])):
        out[key]=coords
    else:
        path,stage=route(coords)
        if not path:path,stage=route(coords,True)
        if not path:print('Blocked',key,stage,'of',len(coords),'Waypoints',coords[-2:],flush=True)
        else:out[key]=path
    if idx%30==0:print(idx+1,'routes',round(time.monotonic()-start,2),clear.cache_info(),flush=True)
solved.write_text(json.dumps(out,ensure_ascii=False),'utf8')
snapshot.write_text(json.dumps(dict(scene=scene_key,guides=data)),'utf8')
print('Reachable',len(out),'/',len(data),'time',round(time.monotonic()-start,2),flush=True)
