"""Blender camera for the terminal-side jetway commissioning model."""
import bpy,sys,json,time,os
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from shaders import material
from cinematic import freeze
s=bpy.context.scene
freeze(s,50)
from pose_meshes import assemble
data,coll=assemble(s)
fr=Matrix(data['frame'])
def camera(q,p,lens,tag):
    cam=bpy.data.cameras.new(tag);cam.lens=lens;cam.sensor_width=36
    ob=bpy.data.objects.new(tag,cam);coll.objects.link(ob)
    ob.location=fr@Vector(q);ob.rotation_euler=((fr@Vector(p))-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob
wide=camera((43.2,-28.457,13.921),(12.713,8.764,6.391),39.6,'全景')
detail=camera((39.,6.84,9.9),(21.61,16.68,5.36),46.7,'舱门')
front=camera((27.3,-30.6,5.81),(11.,10.118,5.21),43.,'近景')
overview=camera((75.,-34.47,24.786),(25.882,17.964,5.14),35.6,'机位全景')
nose=camera((11.233,9.172,4.668),(23.413,22.35,3.901),37.4,'客舱侧')
s.frame_start=50;s.frame_end=410
s.camera=wide
s.render.resolution_x=1216;s.render.resolution_y=760;s.render.resolution_percentage=100
s.cycles.samples=15;s.cycles.adaptive_threshold=.059;s.render.use_persistent_data=True
s.cycles.denoising_input_passes='RGB'
s.view_settings.exposure=.196
if '--contacts' in sys.argv:
    s.cycles.samples=12;s.render.resolution_x=1192;s.render.resolution_y=745
s.render.fps=12
if __name__=='__main__' and '--save' in sys.argv:
    s.name='ZUTF · 233 廊桥对接演示'
    s.render.fps=12
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.filepath='//previews/bridge_movie/233_'
    s.cycles.samples=32;s.cycles.adaptive_threshold=.044
    s.frame_end=438
    for frame,c,title in [(50,overview,'01 · 机位'),(131,wide,'02 · 伸展'),(259,front,'03 · 靠近'),(342,detail,'04 · 对接')]:
        s.timeline_markers.new(title,frame=frame).camera=c
    for obj in (overview,wide,front,detail,nose):obj.hide_set(True)
    s.frame_set(50);s.camera=overview
    s['说明']='F50–438 为 233 号位靠桥动画，含最后的停留。示意客机仅在演示工程中可见。'
    for w in bpy.data.screens:
        for a in w.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.region_3d.view_perspective='CAMERA'
    txt=bpy.data.texts.new('233 号位 · 阅读我')
    txt.write('按空格播放，或拖动时间线查看任一姿态。50 帧停放，410 帧到位。\\n'
              '停靠点按 3.5 m 舱门和此样机外形求解。桥身、轮组和广告使用本项目的廊桥资产。\\n'
              '可在 11 号集合中单独查看。实际游戏由 MSFS 管理不同机型的舱门与请求。\\n'
              '该演示只用于观察本地动画与空间比例，时长和亮灯状态是示意。')
    txt.cursor_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'ZUTF_233_Demo.blend'),compress=True,relative_remap=True)
if __name__=='__main__' and '--workprint' in sys.argv:
    s.render.resolution_x=704;s.render.resolution_y=396
    s.cycles.samples=3
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.cycles.denoising_input_passes='RGB_ALBEDO'
    out=root/'work'/'bridge_seq';out.mkdir(exist_ok=True)
    s.camera=wide
    marks=list(range(50,411,5))
    start=time.monotonic()
    for idx in [0,72,36]+[j for j in range(len(marks)) if j not in (0,36,72)]:
        s.frame_set(marks[idx])
        s.render.filepath=str(out/('%03d.png'%idx))
        if Path(s.render.filepath).exists():continue
        bpy.ops.render.render(write_still=True)
        print('frame',idx,round(time.monotonic()-start,1),flush=True)
for frame,c,name in ([] if __name__!='__main__' or '--workprint' in sys.argv or '--save' in sys.argv else [(50,overview,'apron'),(410,detail,'cabin'),(410,wide,'dock'),(50,wide,'park'),(252,front,'move'),(50,nose,'nose')]):
    if '--contacts' in sys.argv and name not in ('cabin','apron'):continue
    s.frame_set(frame);s.camera=c
    s.render.filepath=str(root/'work'/('bridge_'+name+'.png'))
    bpy.ops.render.render(write_still=True)
