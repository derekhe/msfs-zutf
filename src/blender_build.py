"""blender -b --factory-startup --python-exit-code 1 -P src/blender_build.py"""
import sys,json,os,time,warnings
import bpy,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion
from math import radians,sin,cos
warnings.filterwarnings('ignore',category=DeprecationWarning)
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from shaders import material,daylight
WORK=ROOT/'work'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
preview='draft' in args
meta=json.loads((WORK/'scene.json').read_text('utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='ZUTF  ·  成都天府国际机场'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
scene.unit_settings.scale_length=1
scene.render.engine='CYCLES'
scene.render.resolution_x=2000;scene.render.resolution_y=1250;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.fps=24
scene.render.filepath='//previews/TFU_'
scene.render.film_transparent=False
scene.cycles.samples=40;scene.cycles.use_denoising=True;scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.transparent_max_bounces=12
scene.cycles.sample_clamp_indirect=7.
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.035
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except:pass
scene.view_settings.exposure=0
colls={'':scene.collection}
def coll(path):
    if path in colls:return colls[path]
    up,_,part=path.rpartition('/')
    if up.startswith('01  '):part='T1  '+part
    elif up.startswith('02  '):part='T2  '+part
    b=bpy.data.collections.new(part)
    coll(up).children.link(b)
    colls[path]=b
    if not up:b.color_tag={'01':'COLOR_04','02':'COLOR_05','03':'COLOR_02','04':'COLOR_03','05':'COLOR_08','08':'COLOR_01','09':'COLOR_06','10':'COLOR_07'}.get(part[:2],'NONE')
    return b
def obj(path,name,data):
    ob=bpy.data.objects.new(name,data);coll(path).objects.link(ob)
    return ob
def meshdata(v,f,mid,slots,name,smooth,uv):
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co",v.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index",f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start",np.arange(len(f),dtype=np.int32)*3)
    for key in slots:me.materials.append(material(key))
    me.polygons.foreach_set("material_index",mid.astype(np.int32))
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),np.bool_))
    if uv is not None:
        lyr=me.uv_layers.new(name="TFU · Signs")
        lyr.uv.foreach_set('vector',uv[f.ravel()].ravel())
    me.update(calc_edges=True)
    return me
with open(WORK/'geometry.bin','rb') as fp:
    for i,(path,name,sm,slots,n,m,hasuv) in enumerate(meta['meshes']):
        v=np.fromfile(fp,np.float32,3*n).reshape(n,3);f=np.fromfile(fp,np.int32,3*m).reshape(m,3)
        mid=np.fromfile(fp,np.uint16,m);uv=np.fromfile(fp,'f',n*2).reshape(n,2) if hasuv else None
        if name.startswith('原生廊桥轮位') and not name.endswith(' 233'):continue
        # An origin close to each part allows sensible rotation and snapping.
        center=(v.max(0)+v.min(0))*.5
        me=meshdata(v-center,f,mid,slots,name,sm,uv)
        o=obj(path,name,me);o.location=center.tolist()
        if name.startswith('原生廊桥轮位'):
            o.hide_render=True;o.hide_set(True)
        if name.startswith('桥头') or '桥头 ' in name:o['Source']='OSM gate group + estimated articulated bridge'
    assert fp.read(1)==b''
print('Built meshes:',len(meta['meshes']),flush=True)
def parked_fleet():
    # One copy of each airframe mesh. All parked examples link mesh data,
    # while engine/fin paint is a per-instance object material.
    path=WORK/'static_aircraft.json'
    if not path.is_file():return
    spec=json.loads(path.read_text('utf8'))
    paint=['airLivery','sapphire','cranberry','lagoon','sunbird','peacock']
    meshes=[]
    with np.load(WORK/'static_aircraft.npz')as db:
        for j,(name,slots,smooth)in enumerate(spec['models']):
            k=str(j)
            me=meshdata(db['v'+k],db['f'+k],db['m'+k],slots,name,smooth,None)
            meshes.append((me,name,slots.index('airLivery') if 'airLivery'in slots else -1))
    for row in spec['locations']:
        name='展示客机 '+row['stand']
        path='07  机坪静态展示   ·   可隐藏/'+('西侧' if row['xy'][0]<0 else '东侧')
        parent=obj(path,name,None)
        parent.location=(*row['xy'],-.074)
        parent.rotation_euler[2]=row['angle'];parent.empty_display_size=1.
        parent['机位']=row['stand'];parent['说明']='虚构比例样机。游戏机位保留给运行中的飞机。'
        for me,n,i in meshes:
            part=obj(path,name+' · '+n.split('·')[-1].strip(),me)
            part.parent=parent
            if i>=0:
                part.material_slots[i].link='OBJECT'
                part.material_slots[i].material=material(paint[row['colour']])
parked_fleet()

def point(o,at):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def newcam(key,spec):
    d=bpy.data.cameras.new(key)
    c=obj('09  观察机位',key,d);c.location=spec['pos'];point(c,spec['look'])
    d.lens=spec['lens'];d.sensor_width=36;d.shift_y=spec['shift']
    d.clip_start=spec['clip'];d.clip_end=25000.;d.display_size=.9
    d.passepartout_alpha=1.
    if spec['ortho']:d.type='ORTHO';d.ortho_scale=spec['ortho']
    c['EV']=spec['ev']
    return c
cams={k:newcam(k,a) for k,a in sorted(meta['cameras'].items(),key=lambda r:int(r[0].split()[0]))}
scene.camera=next(iter(cams.values()))
scene.frame_start=1;scene.frame_end=len(cams)
for f,(nam,cam) in enumerate(cams.items(),1):
    marker=scene.timeline_markers.new(nam,frame=f);marker.camera=cam
    scene.view_settings.exposure=cam['EV']
    scene.view_settings.keyframe_insert('exposure',frame=f)
scene.frame_set(1)
sun=obj('10  灯光','01   |   日照',daylight(scene));sun.location=(-1020,-450,630)
point(sun,(0,0,0))
for i,(key,p,t,e,s,c,w) in enumerate(meta['lights']):
    light=bpy.data.lights.new(key,'AREA');light.energy=e;light.color=c;light.size=s
    if w:light.shape='RECTANGLE';light.size_y=w
    light.spread=radians(158)
    path='10  灯光/蓝调时刻' if key.startswith('夜景') else '10  灯光/大厅补光'
    o=obj(path,key,light);o.location=p;point(o,t)
if '10  灯光/蓝调时刻' in colls:
    import twilight
    twilight.setup(scene,sun,colls['10  灯光/蓝调时刻'],21,scene.frame_end)
    import photo_light
    photo_light.finish()
# Optional named 3D curves, disabled in the beauty presentation.
for path in meta['paths']:
    p=path['points'];d=bpy.data.curves.new(path['name'],'CURVE')
    d.dimensions='3D';d.resolution_u=1;d.bevel_depth=.46;d.bevel_resolution=2;d.use_fill_caps=True
    sp=d.splines.new('POLY');sp.points.add(len(p)-1)
    sp.points.foreach_set('co',np.column_stack([p,np.ones(len(p))]).astype('f').ravel())
    d.materials.append(material(path['material']))
    co=obj('08  公共旅客动线   ·   分组显示/'+path['group'],path['name'],d)
    co.show_in_front=True
    if 'gate' in path:
        co['登机口组']=path['gate']
        co['分支编号']=path['branch']
        co.hide_set(True)
    co['说明']=path['description']
    co['路线示意长度 m']=round(np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),1)
    co.color=material(path['material']).diffuse_color
for k,col in colls.items():
    if k.startswith('08  '):
        col.hide_render=True
        if '/' not in k:bpy.context.view_layer.layer_collection.children[col.name].hide_viewport=True
    if k.startswith('09  ') or k.startswith('10  '):
        for o in col.objects:o.hide_set(True)
for fname in ['使用说明.md','现场对照记录.md','资料与精度.md']:
    fn=ROOT/'docs'/fname
    if fn.exists():
        doc=bpy.data.texts.new(fname);doc.write(fn.read_text('utf8'));doc.cursor_set(0)
tool=bpy.data.texts.new('查看单条路线.py')
tool.write((ROOT/'src/show_route.py').read_text('utf8'));tool.cursor_set(5)
scene['单位']='1 BU = 1 m'
scene['方向']='局部 +Y 朝北偏东约 22°，+X 从 T1 指向 T2。非测绘坐标。'
scene['数据来源']='中建西南院公开建筑照片、工程图、机场旅客图及 © OpenStreetMap contributors (ODbL). See text editor.'
for screen in bpy.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            v=ar.spaces.active
            v.clip_end=30000.;v.clip_start=.12
            v.region_3d.view_distance=1650;v.region_3d.view_location=(0.,0.,5.)
            v.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=-3
            v.overlay.show_overlays=False
            sh=v.shading;sh.type='SOLID';sh.color_type='MATERIAL'
            sh.light='STUDIO';sh.studio_light='paint.sl' if 'paint.sl' in [s.name for s in bpy.context.preferences.studio_lights] else sh.studio_light
            sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.18;sh.curvature_valley_factor=1.05
            sh.show_shadows=True;sh.show_specular_highlight=True
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
from arrival_soffit import finish as finish_arrivals
finish_arrivals()
fn=WORK/'draft.blend' if preview else ROOT/'ZUTF_Tianfu.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(fn),compress=not preview,relative_remap=True)
print('TFU saved',fn,flush=True)
