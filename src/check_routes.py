"""Blender geometry review: sample paths at passenger height and check supporting surfaces.
Reports are for editing, never for real-world wayfinding or safety certification.
"""
import json,math,bpy,sys
from mathutils import Vector
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
probe='--probe' in sys.argv
boarding='--boarding' in sys.argv
cabin='--cabin' in sys.argv
source=root/('work/door_probe.json' if cabin else 'work/passenger_probe.json' if boarding else 'work/access_probe.json'if probe else 'docs/public_routes.json')
d=json.loads(source.read_text(encoding='utf8'))
deps=bpy.context.evaluated_depsgraph_get()
scene=bpy.context.scene
def ray(o,v,dist):
    return scene.ray_cast(deps,o,v,distance=dist)
def local(p):
    a=math.radians(9.75);u=abs(p.x);v=p.y-46
    return (1 if p.x>0 else -1,round(math.cos(a)*u-math.sin(a)*v,1),round(math.sin(a)*u+math.cos(a)*v,1),round(p.z,1))
def hits(a,b):
    direction=(b-a).normalized();p=a.copy();prev=None
    for j in range(16):
        if (b-p).dot(direction)<.01:break
        yes,loc,n,i,ob,_=ray(p,direction,(b-p).length)
        if not yes:break
        p=loc+.126*direction
        key=ob.name,ob.data.materials[ob.data.polygons[i].material_index].name
        if key!=prev:
            yield key,loc
        prev=key
error={}
miss={}
stats=[]
for obj in scene.objects:
    if obj.type=='CURVE' and obj.show_in_front and obj.users_collection[0].name.startswith('08  '):
        obj.hide_set(True)
for i,route in enumerate(d['routes']):
    pts=[Vector(p)-Vector([0.,0.,.41]) for p in route['points']]
    walk=0.;transit=0.;lift=0.;samples=0
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        # Skip only the inter-station train ride and the vertical cabin interiors.
        length=(a-b).length
        if abs(b.z-a.z)>4 and (a.xy-b.xy).length<.1:
            lift+=length
            continue
        if max(a.z,b.z)<-10. and max(a.y,b.y)<1. and min(a.x,b.x)>=-220.01 and max(a.x,b.x)<=277.01:
            transit+=length
            continue
        walk+=length
        sideways=Vector([b.y-a.y,a.x-b.x,0.]).normalized()
        for z,lateral in [(.68,0),(1.61,0),(1.23,.32),(1.23,-.32)]:
            up=Vector([0.,0.,z])+lateral*sideways
            for (name,m),p in hits(a+up,b+up):
                k=name,m,*[round(x/1.55) for x in p[:2]]
                error.setdefault(k,[local(p),set()])[1].add(i+1)
        n=math.ceil((a-b).length/(.123 if cabin else 1.35))
        samples+=n
        for t in range(1,n+1):
            p=a.lerp(b,t/n)
            yes,pos,norm,idx,ob,mt=ray(p+Vector((.0,.0,.48)),Vector([0,0,-1]),.97)
            if not yes:
                key=tuple(round(x/6) for x in p)
                miss.setdefault(key,[local(p),set()])[1].add(i+1)
    stats.append(dict(route=route['name'],walk_m=round(walk,2),apm_m=round(transit,2),lift_m=round(lift,2),samples=samples,
                      obstructionZones=sum(i+1 in s[1] for s in error.values()),unsupportedZones=sum(i+1 in s[1] for s in miss.values())))
report=dict(note='233 boarding exhibit in ZUTF_Walkthrough.blend. Four rays per segment, floor samples every 0.123 m or less from fixed gallery to the forward door.' if cabin else 'Illustrative paths in the Blender master. Four rays per segment, floor samples at <=1.35 m. APM ride and vertical lift motion excluded from pedestrian tests.',routes=stats)
(root/('docs/walk_boarding_check.json' if cabin else 'docs/passenger_check.json' if boarding else 'work/access_results.json'if probe else 'docs/route_check.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('PATH BLOCKS:',len(error),'FLOOR GAPS:',len(miss),'SAMPLES:',sum(s['samples'] for s in stats))
for k,(p,ids) in error.items():
    print('HIT',k[0],k[1],p,*sorted(ids))
for k,(p,ids) in miss.items():
    print('GAP',p,*sorted(ids))
