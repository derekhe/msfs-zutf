"""Match each cockpit view in a second scene, sharing all geometry and camera transforms.
The emitter material channels use this project's game textures. Sky, ground and light
falloff are from the independent Blender lighting study. No handlers run on load.
"""
import bpy
import review
from render import gpu

def still(item):
    other=item.copy()
    other.animation_data_clear()
    tree=getattr(other,'node_tree',None)
    if tree:tree.animation_data_clear()
    return other

def category(scene,name):
    col=bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col

def capture(source):
    # The night-side bridge photograph has the right mist distance for a pilot view.
    source.frame_set(89)
    night=bpy.data.scenes.new('02  夜景  |  Apron')
    night.use_fake_user=True
    night.render.engine='CYCLES'
    night.render.fps=24
    night.render.resolution_x=1600;night.render.resolution_y=900;night.render.resolution_percentage=100
    night.render.image_settings.file_format='PNG'
    night.render.image_settings.color_mode='RGB'
    night.render.filepath='//previews/stand_night_'
    night.cycles.samples=28;night.cycles.use_denoising=True
    night.cycles.use_adaptive_sampling=True;night.cycles.adaptive_threshold=.049
    for key in ('max_bounces','diffuse_bounces','glossy_bounces','transparent_max_bounces','sample_clamp_indirect'):
        setattr(night.cycles,key,getattr(source.cycles,key))
    gpu(night)
    night.view_settings.view_transform=source.view_settings.view_transform
    night.view_settings.look=source.view_settings.look
    night.view_settings.exposure=.82
    night.world=still(source.world)
    night.world.name='机坪 · 夜空'
    night.view_layers[0].name=source.view_layers[0].name
    night.view_layers[0].use_pass_mist=True
    night.view_layers[0].use_pass_z=True
    if source.compositing_node_group:
        tree=still(source.compositing_node_group)
        tree.name='机坪 · 夜间辉光'
        night.compositing_node_group=tree
        for node in tree.nodes:
            if node.type=='R_LAYERS':
                node.scene=night;node.layer=night.view_layers[0].name
    apron=category(night,'04  夜景 · 原生地面')
    lamps=category(night,'05  夜景 · 机坪照明')
    mats={};sources={}
    for obj in list(source.objects):
        if obj.type not in ('MESH','LIGHT') or obj.hide_render:continue
        if obj.type=='LIGHT' and obj.data.energy<=0:continue
        ob=still(obj)
        if ob.type=='LIGHT':
            if obj.data not in sources:sources[obj.data]=still(obj.data)
            ob.data=sources[obj.data]
            lamps.objects.link(ob)
        else:
            for slot in ob.material_slots:
                m=slot.material
                if not m or not (m.animation_data or (m.node_tree and m.node_tree.animation_data)):continue
                if m not in mats:mats[m]=still(m)
                slot.link='OBJECT'
                slot.material=mats[m]
            apron.objects.link(ob)
    night['灯具']=len(lamps.objects)
    print('NIGHT CONTEXT',len(apron.objects),len(lamps.objects),len(mats),flush=True)
    source.frame_set(1)
    return night

def populate(day,night,assets,markers):
    # Relink cameras, preserve a separate set of display visibility tracks.
    night.collection.children.link(bpy.data.collections['01  驾驶舱视高 · 每个机位'])
    for origins,label in [(assets,'06  夜景 · SDK 地景'),
                          (bpy.data.collections['02  引导屏 · 样本回放'],'07  夜景 · 引导样本')]:
        destination=category(night,label)
        for obj in origins.objects:
            twin=obj.copy()
            for slot in twin.material_slots:
                src=slot.material.get('TFU_SOURCE') if slot.material else None
                if src:
                    slot.link='OBJECT'
                    slot.material=review.shader(src,True)
            assert twin.data==obj.data
            destination.objects.link(twin)
    night.frame_start=day.frame_start;night.frame_end=day.frame_end
    for f,cam,display in markers:
        night.timeline_markers.new(cam.name,frame=f).camera=cam
    night.camera=day.camera
    night.frame_set(233)
    assert night.camera['机位']=='233' and len(night.timeline_markers)==len(markers)
    night['说明']='右上切换昼夜，两个场景使用相同帧号。夜景使用工程发光纹理和 Blender 天空、灯具。'
