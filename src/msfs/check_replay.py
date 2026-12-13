"""Read back the saved camera, lateral offsets and animated game-display objects."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
day=bpy.context.scene;night=next(s for s in bpy.data.scenes if s.name.startswith('02'))
scene=next(s for s in bpy.data.scenes if s.name.startswith('03'))
assert len(day.timeline_markers)==len(night.timeline_markers)==457
assert night.view_layers[0].use_pass_z
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
cams={m.frame:m.camera for m in day.timeline_markers}
assert cams=={m.frame:m.camera for m in night.timeline_markers}
errors=[]
for f,c in cams.items():
    if f>=2000 or f+2000 not in cams:continue
    # Image-right is the orthogonal x-axis of the pilot camera.
    right=c.rotation_euler.to_matrix().col[0].normalized()
    for extra,delta in [(2000,1.),(4000,.057),(6000,0.)]:
        off=(cams[f+extra].location-c.location).dot(right)
        errors.append(abs(off-delta))
assert len(errors)==249 and max(errors)<.001,(len(errors),max(errors))
samples=json.loads((ROOT/'work/dgs_run.json').read_text('utf8'))
bpy.context.window.scene=scene
panels=bpy.data.collections['09  进位 · WASM 帧']
assert len(samples)==scene.frame_end==120
assert not any(o.name.startswith('LED · ') for o in scene.objects)
stops=[];mats=set();coords=[]
for f,row in enumerate(samples,1):
    scene.frame_set(f)
    vis=[obj for obj in panels.objects if not obj.hide_render]
    assert len(vis)==1,(f,len(vis))
    display=vis[0]
    mats.add(display.name)
    lit=display['原始节点'].split(', ')
    assert ('Stop'in lit)==(row['values']['TFU_DGS_STATE']==3)
    if 'Stop'in lit:stops.append(f)
    coords.append(scene.camera.location.copy())
assert stops and stops==list(range(stops[0],121))
assert len(mats)>40 and max((b-a).length for a,b in zip(coords,coords[1:]))<.5
assert (coords[-1]-coords[103]).length<.001
report=dict(scene=scene.name,views=len(cams),screenSideChecks=len(errors),maxLateralErrorM=round(max(errors),6),
    frames=len(samples),distinctStates=len(mats),stopAtFrame=stops[0],atRest=104,
    programHz=12,animationFps=24,sideAtStartM=samples[0]['offset'],distanceAtStartM=samples[0]['distance'],
    note='Local WebAssembly with simulated input, XML visibility and glTF screen geometry. Not captured in the simulator.')
(ROOT/'docs/dgs_replay.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
print('PILOT TRACK',report,flush=True)
