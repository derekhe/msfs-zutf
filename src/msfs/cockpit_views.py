"""Replay the project's own airside glTF sources, placement file and VDGS channel
conditions. Static visual inspection only. All simulated states are keyed in Blender.
"""
from pathlib import Path
import bpy,sys,re,json,math,operator,csv
from xml.etree import ElementTree as ET
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src/msfs'),str(ROOT/'src')]
from cinematic import freeze
from stand_ids import identifier,span
from stand_view import pos,yaw,airport
import review
s=bpy.context.scene
def condition(expr,data):
    # Only the numeric subset emitted by docking.model_xml. No script evaluation.
    vals=[]
    ops={'==':operator.eq,'>':operator.gt,'<':operator.lt,'>=':operator.ge,'/':operator.truediv,'%':operator.mod,'and':operator.and_}
    for item in re.sub(r'\(L:(\w+), Number\)',r'\1',expr).split():
        if item in data:vals.append(data[item])
        elif item=='flr':vals.append(math.floor(vals.pop()))
        elif item in ops:
            b=vals.pop();a=vals.pop()
            vals.append(ops[item](a,b))
        else:vals.append(float(item))
    assert len(vals)==1
    return bool(vals.pop())
def init():
    freeze(s,1)
    for ob in list(s.objects):
        if ob.type=='CAMERA' or ob.type=='CURVE' or ob.type=='MESH' and ob.hide_render:
            bpy.data.objects.remove(ob,do_unlink=True)
    s.name='01  白天  |  Apron'
    for obj in list(bpy.data.texts):bpy.data.texts.remove(obj)
    for c in list(bpy.data.collections):
        if not c.all_objects:bpy.data.collections.remove(c)
    s.render.resolution_x=1600;s.render.resolution_y=900;s.render.resolution_percentage=100
    s.render.use_persistent_data=False;s.cycles.samples=19;s.cycles.adaptive_threshold=.064
    s.render.filepath='//previews/stand_'
    s.view_settings.exposure=.31
    bpy.data.orphans_purge(do_recursive=True)
def cameras():
    catalog=list(csv.DictReader((ROOT/'docs/msfs_stands.csv').open(encoding='utf-8-sig')))
    lcd={identifier(e,'parkingNumber'):e.find('SceneryObject')for e in airport.findall('VDGS')}
    parking={identifier(e):e for e in airport.findall('TaxiwayParking')if e.get('type')!='VEHICLE'}
    data=json.loads((ROOT/'work/dgs_samples.json').read_text('utf8'))
    views=bpy.data.collections.new('01  驾驶舱视高 · 每个机位')
    s.collection.children.link(views)
    screens=bpy.data.collections.new('02  引导屏 · 样本回放')
    s.collection.children.link(screens)
    result=[];meshes={}
    for row in catalog:
        key=row['MSFS'];stand=parking[key];n=int(stand.get('number'))
        offset=n+int(key.endswith('R'))*1000
        parked=pos(stand)
        angle=yaw(stand)+math.pi/2.
        v=np.array([math.cos(angle),math.sin(angle),0.])
        w=np.array([-v[1],v[0],0.])
        if key in lcd:
            e=lcd[key]
            heading=yaw(e)
            # XML parking headings retain two decimals. Use the more precise
            # local frame of the corresponding display for the camera samples.
            assert math.cos(angle-heading)>math.cos(math.radians(.01))
            v=np.array([math.cos(heading),math.sin(heading),0.])
            w=np.array([-v[1],v[0],0.])
            screen=pos(e)
            name=e.find('SimObject').get('containerTitle')
            base=review.root/'SimObjects/Landmarks/TFU_StandDisplay'/('model.G'+key)
            codes={f.get('Node'):f.find('.//Code').text for f in ET.parse(base/(name+'.xml')).findall('Behaviors/Component')}
            assert len(codes)==49
        for j,run in enumerate(data.get(key,[{'distance':17.7,'offset':0}])):
            frame=offset+j*2000;serif=('进位','横向修正','停止','越位')[j] if key in lcd else '机坪'
            title=f'{key}   |   {serif}'
            ob=None
            if key in lcd:
                bits=tuple(sorted(k for k,code in codes.items()if condition(code,run['values'])))
                if ('Stop'in bits)!=(j==2) or ('Over'in bits)!=(j==3):raise ValueError((title,bits))
                if bits not in meshes:
                    review.unpack(base/'TFU_StandDisplay_LOD00.gltf',screens,screen,heading,bits)
                    ob=screens.objects[-1];meshes[bits]=ob.data
                else:
                    ob=bpy.data.objects.new(title,meshes[bits]);screens.objects.link(ob)
                    ob.location=screen.tolist();ob.rotation_euler[2]=heading
                ob.name='LED · '+title
                ob['来自游戏包的节点']=', '.join(bits);ob['取样变量']=json.dumps(run['values'])
            # All camera positions assume the same notional narrow-body eye point,
            # 14.55 m forward of the author's stand reference.
            eye=parked+v*(run['distance']-14.55)+w*(run['offset']-.544)+[0.,0.,4.14]
            direction=-v+[0.,0.,.039 if j<2 else .112]
            cam=bpy.data.cameras.new(title);cam.lens=25.5;cam.sensor_width=36.
            cam.clip_start=.11;cam.clip_end=30000.
            camera=bpy.data.objects.new(title,cam);views.objects.link(camera)
            camera.location=eye.tolist();camera.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
            camera['机位']=key;camera['模拟距离 m']=run['distance'];camera['视角']=serif
            marker=s.timeline_markers.new(title,frame=frame);marker.camera=camera
            result.append((frame,camera,ob))
    result.sort(key=lambda x:x[0])
    s.frame_start=result[0][0];s.frame_end=result[-1][0]
    assert len(result)==457 and len(set(f for f,_,_ in result))==457
    for i,(f,c,display) in enumerate(result):
        if not display:continue
        for k,hidden in [(f-1,True),(f,False),(result[i+1][0] if i+1<len(result)else f+1,True)]:
            display.hide_viewport=hidden;display.hide_render=hidden
            display.keyframe_insert('hide_viewport',frame=k);display.keyframe_insert('hide_render',frame=k)
    s.camera=next(c for f,c,o in result if f==233)
    print('Cameras',len(result),'LED mesh states',len(meshes),flush=True)
    return result
def save():
    import apron_night
    night=apron_night.capture(s)
    init()
    markers=cameras()
    assets=review.insert(s.camera,'0');assets.name='03  MSFS 工程模型 · 最高细节'
    bpy.context.view_layer.update()
    for f,c,ob in markers:c.hide_set(True)
    s.frame_set(233)
    for frame in (108,1108,137,1137,120,139,204,233,2233,4233,6233,644):
        s.frame_set(frame)
        _,cam,display=next(t for t in markers if t[0]==frame)
        assert s.camera==cam,(frame,cam.name,s.camera.name)
        visible=[o for o in bpy.data.collections['02  引导屏 · 样本回放'].objects if not o.hide_render]
        assert visible==([display] if display else []),(frame,len(visible))
    s.frame_set(233)
    apron_night.populate(s,night,assets,markers)
    for i in bpy.data.images:
        if i.source=='FILE' and not i.packed_file:i.pack()
    for w in bpy.data.screens:
        for area in w.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
                sp.clip_start=.08;sp.clip_end=30000.
                sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
    s['说明']='从机位号跳转。模拟眼位和灯码，非游戏画面。详见同名阅读我。'
    note=bpy.data.texts.new('机坪观察 · 阅读我')
    note.write('本文件用 MSFS 2024 SDK 的地景源模型、XML 放置和自制引导屏程序的样本，在 Blender 中重建静态视图。机坪底面、天气与光照来自 Blender。没有机模自身的风挡，也不模拟实际游戏的车辆、旅客或调度。\n\n输入机位号，按 F12，默认 233。108L / 137L 直接输入 108 / 137，108R / 137R 用 1108 / 1137。近机位的帧号加 2000、4000、6000 分别代表偏移修正、停止与越位。例 233、2233、4233、6233。\n\n灯码来自机场 WASM 模块在本地宿主中的采样。每个视图只点亮对应机位。切换时间轴的标记查看机位，帧与帧之间没有连续驾驶动作。仅用于模拟飞行观察。')
    note.write('\n\n在窗口右上方场景列表切换 01 白天 / 02 夜景。两个场景各自保留选中的帧号，输入相同帧号即可对照。夜景使用 SDK 工程中的自发光贴图、Blender 天空与照明，按 F12 查看。')
    from apron_replay import attach
    attach(s)
    for i in bpy.data.images:
        if i.source=='FILE' and not i.packed_file:i.pack()
    note.cursor_set(0)
    bpy.context.preferences.filepaths.save_version=0
    dest=ROOT/('work/apron_light.blend' if '--candidate' in sys.argv else 'ZUTF_Apron.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
if __name__=='__main__':save()
