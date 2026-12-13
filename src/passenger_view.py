"""Author a self-contained Blender walk-through using scene selectors.
Use over the master (in memory) after motion_tracks.py. No load-time code.
"""
import bpy,sys,json,math,os
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from cinematic import freeze
out=ROOT/'ZUTF_Walkthrough.blend'
tracks=json.loads((ROOT/'work/walk_keys.json').read_text('utf8'))
world=bpy.context.scene
freeze(world,1)
from pose_meshes import assemble
boarding,collection=assemble(world,boarding=True)
for ob in list(world.objects):
    if ob.type=='CAMERA':bpy.data.objects.remove(ob,do_unlink=True)
for c in list(world.collection.children):
    if c.name.startswith(('08  ','09  ')):world.collection.children.unlink(c)
world.render.use_persistent_data=False
world.render.resolution_x=1600;world.render.resolution_y=900
world.render.resolution_percentage=100;world.render.fps=24
world.cycles.samples=26
world.view_settings.exposure=.481
world.sync_mode='FRAME_DROP'
world.render.use_motion_blur=False
# Copies share geometry, material and lighting data. Each has an independent
# timeline, camera and output. No change is written to the master file.
scenes=[world]+[world.copy()for _ in tracks[1:]]
for s,r in zip(scenes,tracks):
    s.use_fake_user=True  # keep every route, including unassigned scene copies
    title=r['name'];s.name=title
    # Scene.copy shares its compositor. Bind every Render Layers input to
    # this route or a frame change will render the first scene instead.
    nt=world.compositing_node_group if s==world else world.compositing_node_group.copy()
    s.compositing_node_group=nt
    nt.name='旅客视角  ·  '+title
    for node in nt.nodes:
        if node.type=='R_LAYERS':node.scene=s
    s.frame_start=1;s.frame_end=r['end']
    s.render.filepath='//previews/walk/'+title[:2]+'/TFU_'
    s['路线']=r['description']
    s['经过']='   →   '.join(r['steps'])
    s['步行长度 m']=r['walk_m']
    s['说明']='按 1.62 米视高行进。电梯和捷运乘坐段切镜。场景示意，非现场导航。'
    cam=bpy.data.cameras.new(title);cam.lens=20.53;cam.sensor_width=36.
    cam.clip_start=.035;cam.clip_end=15000.
    ob=bpy.data.objects.new(title+' · 旅客视角',cam)
    s.collection.objects.link(ob);s.camera=ob
    ob.rotation_mode='XYZ'
    ob.keyframe_insert(data_path='location',frame=1)
    ob.keyframe_insert(data_path='rotation_euler',frame=1)
    action=ob.animation_data.action;action.name=title+' · 行进'
    curves=action.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves
    f=np.asarray(r['keys'],np.float32)
    for fc in curves:
        i=fc.array_index
        if fc.data_path=='rotation_euler' and i==1:continue
        col=(i+1 if fc.data_path=='location' else 4 if i==0 else 5)
        points=fc.keyframe_points
        points.clear();points.add(len(f))
        points.foreach_set('co',f[:,[0,col]].copy().ravel())
        for key in points:key.interpolation='LINEAR'
        for k in np.flatnonzero(np.diff(f[:,0])==1):
            # Only enforce a cut when the animation jumps floors or buildings.
            if np.linalg.norm(f[k+1,1:4]-f[k,1:4])>1.:points[int(k)].interpolation='CONSTANT'
        fc.update()
    for t,label in r['markers']:s.timeline_markers.new(label,frame=t)
    s.frame_current=1
    ob.location=f[0,1:4].tolist()
    ob.rotation_euler=(float(f[0,4]),0.,float(f[0,5]))
    print(title,'frames',s.frame_end,flush=True)
note=bpy.data.texts.new('00 · 旅客体验.txt')
note.write('成都天府机场 · 旅客视角\n\n在右上角的场景选择器中选择路线，空格播放，数字键盘 0 回到相机。F12 渲染当前画面。每条路线有独立时间线，路径采用模拟场景内可见的楼层和通道。无排队等待，垂直电梯和捷运乘坐处切换镜位。\n\n')
for r in tracks:
    note.write(r['name']+'    '+str(round(r['walk_m']))+' m   '+str(round(r['end']/24))+' s\n'+' → '.join(r['steps'])+'\n\n')
note.cursor_set(0)
bpy.context.window.scene=scenes[2]
scenes[2].frame_set(1)
for screen in bpy.data.screens:
    for ar in screen.areas:
        if ar.type!='VIEW_3D':continue
        view=ar.spaces.active
        view.use_local_camera=False
        view.region_3d.view_perspective='CAMERA'
        view.region_3d.view_camera_zoom=1
        view.overlay.show_overlays=False
        view.clip_start=.035;view.clip_end=15000.
        view.shading.show_cavity=False
        view.shading.show_shadows=False
        view.shading.show_specular_highlight=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('Written',out,flush=True)
