"""A short, accelerated local WASM replay at 233, sharing the stand viewer's geometry."""
from pathlib import Path
from xml.etree import ElementTree as ET
import sys,bpy,json,math
from mathutils import Vector
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src/msfs'),str(ROOT/'src')]
from cockpit_views import condition,airport,review,pos,yaw,identifier
from render import gpu

def attach(day):
    displayed={identifier(e,'parkingNumber'):e.find('SceneryObject') for e in airport.findall('VDGS')}
    stands={identifier(e):e for e in airport.findall('TaxiwayParking') if e.get('type')!='VEHICLE'}
    states=json.loads((ROOT/'work/dgs_samples.json').read_text('utf8'))
    def basis(key):
        a=yaw(displayed[key])
        v=np.array([math.cos(a),math.sin(a),0.])
        return pos(stands[key]),v,np.array([-v[1],v[0],0.])
    def eye(p,v,w,row):
        h=math.radians(row.get('heading',0.))
        forward=-v*math.cos(h)+w*math.sin(h)
        right=w*math.cos(h)+v*math.sin(h)
        reference=p+v*row['distance']+w*row['offset']
        return reference+forward*14.55-right*.544+[0.,0.,4.14],forward
    # Positive cross-track in the module means right. The notional left
    # seat is independently offset to port of the aircraft centre.
    corrections=[]
    for m in day.timeline_markers:
        key=m.camera['机位']
        if key not in displayed:continue
        sample=states[key][m.frame//2000]
        p,v,w=basis(key)
        pt,_=eye(p,v,w,sample)
        m.camera.location=pt.tolist()
        seat=float((np.array(m.camera.location)-p)@w)+.544
        corrections.append(abs(seat-sample['offset']))
    assert len(corrections)==332 and max(corrections)<.001
    key='233'
    runs=json.loads((ROOT/'work/dgs_run.json').read_text('utf8'))
    screen=displayed[key];heading=yaw(screen)
    root=review.root/'SimObjects/Landmarks/TFU_StandDisplay/model.G233'
    xml=root/(screen.find('SimObject').get('containerTitle')+'.xml')
    codes={e.get('Node'):e.find('.//Code').text for e in ET.parse(xml).findall('Behaviors/Component')}
    assert len(codes)==49 and len(runs)==120
    p,v,w=basis(key)
    r=bpy.data.scenes.new('03  233 进位  |  Docking')
    r.use_fake_user=True
    r.world=day.world;r.render.engine='CYCLES'
    r.frame_start=1;r.frame_end=len(runs);r.render.fps=24
    r.render.resolution_x=1536;r.render.resolution_y=864;r.render.resolution_percentage=100
    r.render.filepath='//previews/233_run_'
    r.render.image_settings.file_format='PNG';r.render.image_settings.color_mode='RGB'
    r.cycles.samples=18;r.cycles.use_denoising=True;r.cycles.max_bounces=5
    r.cycles.glossy_bounces=3;r.cycles.diffuse_bounces=3;r.cycles.transparent_max_bounces=12
    r.view_settings.view_transform=day.view_settings.view_transform
    r.view_settings.look=day.view_settings.look;r.view_settings.exposure=day.view_settings.exposure
    r.view_layers[0].use_pass_mist=True;r.view_layers[0].use_pass_z=True
    if day.compositing_node_group:
        tree=day.compositing_node_group.copy();r.compositing_node_group=tree
        for node in tree.nodes:
            if node.type=='R_LAYERS':node.scene=r;node.layer=r.view_layers[0].name
    gpu(r)
    common=bpy.data.collections.new('08  进位 · 日间场景');r.collection.children.link(common)
    for ob in list(day.objects):
        if ob.type=='CAMERA' or ob.hide_render or ob.name.startswith('LED · '):continue
        if ob.type=='LIGHT' and ob.data.energy<=0:continue
        common.objects.link(ob)
    digits=bpy.data.collections.new('09  进位 · WASM 帧');r.collection.children.link(digits)
    lens=bpy.data.cameras.new('233 · 驾驶舱')
    lens.lens=25.5;lens.sensor_width=36.;lens.clip_start=.11;lens.clip_end=30000.
    cam=bpy.data.objects.new('233 · 进位演示',lens)
    r.collection.objects.link(cam);r.camera=cam
    panels={};sequence=[];brake=None;centred=None
    for i,row in enumerate(runs,1):
        pt,d=eye(p,v,w,row)
        cam.location=pt.tolist()
        d[2]=.039+.073*(1-min(1,row['distance']/17.7))**1.35
        cam.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=i);cam.keyframe_insert('rotation_euler',frame=i)
        lit=tuple(sorted(n for n,c in codes.items() if condition(c,row['values'])))
        if ('Stop' in lit)!=(row['values']['TFU_DGS_STATE']==3):raise ValueError((i,lit))
        if 'Stop' in lit and brake is None:brake=i
        if not row['values']['TFU_DGS_STEER'] and centred is None:centred=i
        if lit not in panels:
            review.unpack(root/'TFU_StandDisplay_LOD00.gltf',digits,pos(screen),heading,lit)
            obj=digits.objects[-1];obj.name='233 · 灯码 %03d'%i
            obj['原始节点']=', '.join(lit)
            panels[lit]=obj
        sequence.append(panels[lit])
    for ob in panels.values():
        last=None
        for i,active in enumerate(sequence,1):
            hidden=active!=ob
            if hidden==last:continue
            ob.hide_viewport=hidden;ob.hide_render=hidden
            ob.keyframe_insert('hide_viewport',frame=i);ob.keyframe_insert('hide_render',frame=i)
            last=hidden
    for i,label in [(1,'进入最后一段'),(centred,'横向修正结束'),(brake,'STOP'),(104,'静止')]:
        r.timeline_markers.new(label,frame=i)
    r['说明']='233 号位的离线合成位置。每秒采样 12 次，24 帧播放。灯码取自本机执行的游戏工程 WASM。'
    r['相机横向误差 m']=max(corrections)
    r.frame_set(1)
    bpy.data.texts['机坪观察 · 阅读我'].write('\n\n03  233 进位场景按空格播放。样机由偏右修正至中心并停止。12 Hz 取样，24 帧播放。屏幕来自模拟输入的离线程序，非游戏实录。\n\n')
    print('REPLAY',len(common.objects),len(panels),len(runs),'poses',brake,centred,max(corrections),flush=True)
    return r
if __name__=='__main__':
    d=bpy.context.scene
    assert d.name.startswith('01') and len(bpy.data.scenes)==2
    d.frame_set(233)
    attach(d)
    for img in bpy.data.images:
        if img.source=='FILE' and not img.packed_file:img.pack()
    d.frame_set(233)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'ZUTF_Apron_Ready.blend'),compress=True,relative_remap=True)
