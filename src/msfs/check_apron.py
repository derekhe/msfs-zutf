"""Reopen the packaged Blender stand viewer and take a few source-model views."""
from pathlib import Path
import bpy,json,sys,os
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from render import gpu
s=bpy.context.scene
shots={m.frame:m.camera for m in s.timeline_markers}
assert len(shots)==457 and s.camera==shots[233]
screens=bpy.data.collections['02  引导屏 · 样本回放']
assert len(screens.objects)==332
imgs=[i for i in bpy.data.images if i.source=='FILE']
assert all(i.packed_file for i in imgs)
night=bpy.data.scenes.get('02  夜景  |  Apron')
assert night and len(bpy.data.scenes) in (2,3) and night.camera==shots[233]
assert shots=={m.frame:m.camera for m in night.timeline_markers}
assert night.world!=s.world and night.world.node_tree!=s.world.node_tree
night_screens=bpy.data.collections['07  夜景 · 引导样本']
assert len(night_screens.objects)==len(screens.objects)
day_models=bpy.data.collections['03  MSFS 工程模型 · 最高细节']
night_models=bpy.data.collections['06  夜景 · SDK 地景']
assert [o.data for o in day_models.objects]==[o.data for o in night_models.objects]
assert all(n.scene==night for n in night.compositing_node_group.nodes if n.type=='R_LAYERS')
assert any('tfu_atlas_LIT' in i.name for i in imgs)
result=dict(airport='ZUTF',source='MSFS XML and authored glTF reconstructed in Blender, not a live session',
            viewpoints=len(shots),stands=208,interactiveGates=83,packedImages=len(imgs),
            matchedDayNightViews=len(shots),sharedSDKObjects=len(night_models.objects),
            nightFixtureObjects=night['灯具'],depthPass=night.view_layers[0].use_pass_z,selected=[])
args=sys.argv[sys.argv.index('--')+1:]
test='--test' in args
renders=[a for a in args if not a.startswith('--')]
width=int(os.getenv('TFU_STAND_WIDTH','1536'))
def change(scene):
    bpy.context.window.scene=scene
    gpu(scene)
    scene.render.use_persistent_data=True
    scene.render.resolution_x=width
    scene.render.resolution_y=round(width*.5625)
    scene.cycles.samples=int(os.getenv('TFU_STAND_SPP','14'))
    scene.view_layers[0].use_pass_z=True
for phase,scene,panels,pre in [('day',s,screens,''),('night',night,night_screens,'n')]:
    change(scene)
    extra=[int(x.lstrip('n')) for x in renders if x.startswith('n')==bool(pre)]
    for f in dict.fromkeys([108,233,4233,2233,6233,204,120,139,262,1108,137,1137]+extra):
        scene.frame_set(f)
        assert scene.camera==shots[f]
        active=[o for o in panels.objects if not o.hide_render]
        assert len(active)==int(scene.camera['视角']!='机坪'),(phase,f,len(active))
        if active:assert active[0].name.startswith('LED · '+scene.camera['机位']+' ')
        result['selected'].append(dict(frame=f,phase=phase,camera=scene.camera.name,
          display=json.loads(active[0]['取样变量']) if active else None))
        if f not in extra:continue
        print('GLTF REVIEW',phase,f,scene.camera.name,flush=True)
        directory=ROOT/('work' if test else 'previews')
        scene.render.filepath=str(directory/('gate_'+pre+str(f)+'.png'))
        bpy.ops.render.render(scene=scene.name,write_still=True)
print('MATCHED',result['matchedDayNightViews'],result['sharedSDKObjects'],result['depthPass'],flush=True)
receipt=ROOT/('work/night_try.json' if test else 'docs/stand_camera_check.json')
receipt.write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf8')
