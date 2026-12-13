"""Verify the actual animated objects after reopening the pose study."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
meta=json.loads((root/'work/arm_pose.json').read_text('utf8'))
assert s.frame_start==50 and s.frame_end==438
assert [m.frame for m in sorted(s.timeline_markers,key=lambda x:x.frame)]==[50,131,259,342]
assert all(t.packed_file for t in bpy.data.images if t.source=='FILE')
coll=next(c for c in s.collection.children if c.name.startswith('11 '))
targets=[o for o in coll.objects if o.type=='MESH' and o.animation_data]
assert len(targets)>=8
assert not next(o for o in coll.objects if o.name.startswith('样机 · 引导屏')).hide_render
assert all(o.hide_render for o in s.objects if '显示示例 233' in o.name)
maxerr=0
for f in [50,62,131,165,221,261,302,342,375,410,438]:
    s.frame_set(f)
    for o in targets:
        key=o.name.split(' · ')[0].split('.')[0]
        target=Matrix(meta['transforms'][str(min(361,f-49))][key])
        diff=max(abs(v)for row in (o.matrix_world-target)for v in row)
        if diff>.0003:raise ValueError((f,o.name,diff))
        maxerr=max(diff,maxerr)
print('DEMO',len(targets),'moving meshes, max transform error',round(maxerr,7))
file=root/'docs/bridge_demo.json'
r=json.loads(file.read_text('utf8'))
r.update(blender=s.name,movingMeshes=len(targets),maxMatrixDeviation=round(maxerr,7),verifiedFrames=11)
file.write_text(json.dumps(r,indent=2,ensure_ascii=False),'utf8')
