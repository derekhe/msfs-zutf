"""Open the saved .blend and check hand-off data in a clean background session."""
from pathlib import Path
import bpy,json,sys
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
s=bpy.context.scene
f=Path(bpy.data.filepath)
views={m.frame:m.camera.name for m in s.timeline_markers if m.camera}
assert sorted(views)==list(range(1,s.frame_end+1)) and all(int(q.split()[0])==i for i,q in views.items())
assert views[1]==s.camera.name
images={t.name:list(t.size) for t in bpy.data.images if t.source=='FILE'}
missing=[i.name for i in bpy.data.images if i.source=='FILE' and (not i.packed_file or min(i.size)<16)]
assert images and not missing,missing
routes=json.loads((base/'docs/public_routes.json').read_text('utf8'))['routes']
for p in routes:
    arc=s.objects[p['name']]
    pts=arc.data.splines[0].points
    assert len(pts)==len(p['points'])
    assert max((pt.co.xyz-Vector(q)).length for pt,q in zip(pts,p['points']))<.002
    assert arc.users_collection[0].hide_render
assert len(routes)==240 and len({r['name']for r in routes})==len(routes)
assert len({r['branch']for r in routes if 'branch' in r})==219
sys.path.insert(0,str(base/'src'))
from show_route import display_route
assert [q['登机口组'] for q in display_route(233,'国内出发')] in (['233/234'],['233'])
assert len(display_route('48'))==1 and len(display_route('主线'))==21
display_route('')
meshes=[m for m in bpy.data.meshes if m.users]
report=dict(master=f.name,bytes=f.stat().st_size,blender=bpy.app.version_string,scale=s.unit_settings.scale_length,
            triangles=sum(len(m.polygons)for m in meshes),vertices=sum(len(m.vertices)for m in meshes),materials=len(bpy.data.materials),
            meshes=len(meshes),lights=len(bpy.data.lights),routes=len(routes),embeddedNotes=[o.name for o in bpy.data.texts],
            packedImages=images,unpacked=missing,cameras=dict(sorted(views.items())))
assert all(m.polygons and m.materials for m in meshes)
(base/'docs/blender_validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
print('MASTER',report['blender'],len(views),'views',len(images),'packed textures',len(routes),'paths',len(meshes),'meshes',report['triangles'],'triangles')
