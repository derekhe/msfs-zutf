"""Offline inspection of the actual glTFs, UVs and placements in a Blender ground context.
Example: blender -b work/draft.blend --python-exit-code 1 -P src/msfs/review.py -- 30:auto 25:0
This is NOT a MSFS screenshot. Engine lighting and streamed scenery differ.
"""
from pathlib import Path
import bpy,sys,json,math,warnings
import numpy as np
from functools import lru_cache
from xml.etree import ElementTree as ET
BASE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE/'src'))
from render import gpu
from light_keys import NIGHT
gpu()
warnings.filterwarnings('ignore',category=DeprecationWarning)
s=bpy.context.scene
root=BASE/'MSFS2024/PackageSources'
lib=root/'ZUTF_ModelLib'
scene=ET.parse(root/'Scene/tfu-placement.xml')
rooflight={}
for file in lib.glob('TFU_Wing*/TFU_Wing*_LOD00.gltf'):
    for m in json.loads(file.read_text('utf8'))['materials']:
        if m['name'] in ('TFU_shell','TFU_skin') and 'emissiveFactor'in m:
            rooflight[m['name'][4:]]=m['emissiveFactor']
sys.path.insert(0,str(BASE/'src/msfs'))
from georef import xy,local_yaw
from mathutils import Matrix,Quaternion,Vector
def location(el):
    lat,lon=float(el.get('lat')),float(el.get('lon'))
    return np.array([*xy(lat,lon),0.]),local_yaw(float(el.get('heading')),lon)
from collections import defaultdict
positions=defaultdict(list)
for a in scene.findall('SceneryObject'):positions[a.find('LibraryObject').get('name')].append(location(a))
airport=ET.parse(root/'Scene/zutf-airport.xml')
stands=airport.findall('Airport/Jetway')
for p in airport.findall('Airport/ProjectedMesh'):
    obj=p.find('SceneryObject')
    pos,yaw=location(obj)
    pos[2]=-.068+.022*int(p.get('priority'))
    positions[obj.find('LibraryObject').get('name')].append((pos,yaw))
def gatecam():
    ref=next(a for a in stands if a.get('parkingNumber')=='233')
    p,yaw=location(ref.find('SceneryObject'))
    frame=Matrix.Translation(Vector(p))@Matrix.Rotation(yaw,4,'Z')
    cam=bpy.data.cameras.new('Gate 233');cam.lens=42.6;cam.sensor_width=36
    ob=bpy.data.objects.new('Stand 233',cam);s.collection.objects.link(ob)
    ob.location=frame@Vector((43,-27,13.58))
    ob.rotation_euler=((frame@Vector((10.86,9.,6.99)))-ob.location).to_track_quat('-Z','Y').to_euler()
    ob['EV']=.2
    return ob
using_apron=s.name.endswith('  |  Apron')
gate=None if using_apron else gatecam()
for o in ([] if using_apron else list(s.objects)):
    if o.type!='MESH':continue
    # Keep the Blender terrain and markings for context. Bridge files are read from the SDK project.
    if '地服路面 · 远机坪' in o.name:continue  # native VEHICLE surfacing approximation
    if not any(q.name.startswith(('05  站坪','03  跑道','01  近机位','02  停机位','04  场界','05  工作区'))for q in o.users_collection) or '地服' in o.name or '静态摆渡示例' in o.name or '展示轮位' in o.name:
        o.hide_render=True
def texture(m,img,linear=False,x=-400,y=0):
    t=m.node_tree.nodes.new('ShaderNodeTexImage')
    t.location=x,y
    t.image=bpy.data.images.load(str(lib/'texture'/img),check_existing=True)
    if linear:t.image.colorspace_settings.name='Non-Color'
    return t.outputs[0]
@lru_cache(None)
def shader(name,night):
    m=bpy.data.materials.new(name)
    m['TFU_SOURCE']=name
    m.use_nodes=True
    ns=m.node_tree.nodes;link=m.node_tree.links.new
    bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    t=name[4:]
    ground=t.startswith('ground_')
    if ground:t=t[7:]
    if t in ('beacon','dgsRed','dgsGreen','dgsDim','dgsAmber'):
        c,p={'dgsRed':((1.,.016,.008,1.),5.2),'beacon':((1.,.337,.011,1.),6.),
             'dgsGreen':((.041,1.,.12,1.),3.8),'dgsDim':((.06,.049,.035,1.),.085),
             'dgsAmber':((1.,.52,.015,1.),4.9)}[t]
        bs.inputs['Base Color'].default_value=c
        bs.inputs['Emission Color'].default_value=c;bs.inputs['Emission Strength'].default_value=p
        bs.inputs['Roughness'].default_value=.47
        m.diffuse_color=c
        return m
    if t in ('tyres','cover'):
        tex=texture(m,'tfu_'+t+'.png')
        factor=ns.new('ShaderNodeMath');factor.operation='MULTIPLY';factor.inputs[1].default_value=.413 if t=='tyres' else 1.
        link(tex.node.outputs['Alpha'],factor.inputs[0]);link(factor.outputs[0],bs.inputs['Alpha'])
        bs.inputs['Roughness'].default_value=.84
        link(tex,bs.inputs['Base Color'])
        return m
    if t in ('roomGlow','roomDark'):
        tex=texture(m,'tfu_guestroom.png')
        if night and t=='roomGlow':
            link(tex,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.
        bs.inputs['Roughness'].default_value=.56
    elif t in ('canopy','taxi_panda'):
        tex=texture(m,'tfu_'+t+'.png')
        clip=ns.new('ShaderNodeMath');clip.operation='GREATER_THAN';clip.inputs[1].default_value=.374
        link(tex.node.outputs['Alpha'],clip.inputs[0]);link(clip.outputs[0],bs.inputs['Alpha'])
        bs.inputs['Roughness'].default_value=.823
    elif t.startswith('ink_'):
        tex=texture(m,'tfu_'+t[4:]+'.png')
        bs.inputs['Roughness'].default_value=.37;bs.inputs['Metallic'].default_value=.029
    elif t=='granite':
        tex=texture(m,'tfu_granite.png');bs.inputs['Roughness'].default_value=.106
        bs.inputs['Metallic'].default_value=.189
    elif t=='tarmac':
        tex=texture(m,'tfu_tarmac.png');bs.inputs['Roughness'].default_value=.771
        bs.inputs['Metallic'].default_value=.06
    elif t=='sedum':
        tex=texture(m,'tfu_sedum.png');bs.inputs['Roughness'].default_value=.855
    elif t in ('skin','shell','paving'):
        p=t=='paving'
        tex=texture(m,'tfu_'+('paving'if p else 'roof')+'.png')
        bs.inputs['Metallic'].default_value=.07 if p else .52
        bs.inputs['Roughness'].default_value=.68 if p else .435
        if night and not p:
            # Read the actual day/night trim from the material library without
            # attempting to simulate MSFS's exposure or temporal bloom.
            amt=rooflight.get(t)
            if amt:
                mask=ns.new('ShaderNodeVectorMath');mask.operation='MULTIPLY'
                link(tex,mask.inputs[0]);mask.inputs[1].default_value=amt
                link(mask.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.
        if not p and (lib/'texture/tfu_roof_NORM.png').exists():
            n=texture(m,'tfu_roof_NORM.png',True,-785,-288)
            ctrl=texture(m,'tfu_roof_COMP.png',True,-785,-689)
            sep=ns.new('ShaderNodeSeparateColor');link(ctrl,sep.inputs[0])
            link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
            normal=ns.new('ShaderNodeNormalMap')
            normal.inputs['Strength'].default_value=.718
            # A transverse seam has no signed green component.
            link(n,normal.inputs['Color']);link(normal.outputs[0],bs.inputs['Normal'])
        if t=='skin':
            mix=ns.new('ShaderNodeMixRGB')
            mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
            link(tex,mix.inputs[1]);mix.inputs[2].default_value=(.78,.83,.858,1.)
            tex=mix.outputs[0]
    elif t in ('atlas','lamps','glazed','clear'):
        tex=texture(m,'tfu_atlas.png')
        packed=texture(m,'tfu_atlas_COMP.png',True,-690,-610)
        sep=ns.new('ShaderNodeSeparateColor');link(packed,sep.inputs[0])
        link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
        if t in ('glazed','clear'):bs.inputs['Alpha'].default_value=.51 if t=='glazed' else .29
        if night:
            radiance=texture(m,'tfu_atlas_LIT.png',False,-670,-933)
            link(radiance,bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value=1. if t=='lamps' else .44 if t in ('glazed','clear') else .53
    else:
        tex=texture(m,'tfu_'+t+'.png')
        link(tex,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.365 if t=='display_shu' else .47
    if ground:
        bs.inputs['Emission Strength'].default_value=0.
        bs.inputs['Roughness'].default_value=.84
    link(tex,bs.inputs['Base Color'])
    return m
def unpack(file,col,loc,angle=0.,visible=None):
    gltf=json.loads(file.read_text(encoding='utf8'))
    buf=file.with_suffix('.bin').read_bytes()
    def get(i,width):
        a=gltf['accessors'][i];v=gltf['bufferViews'][a['bufferView']]
        return np.frombuffer(buf,{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*width,v['byteOffset']).reshape(-1,width)
    vv=[];nn=[];ff=[];mm=[];uu=[];offset=0
    def walk(i,parent):
        node=gltf['nodes'][i]
        x,y,z,w=node.get('rotation',(0.,0.,0.,1.))
        rigid=Matrix.Translation(node.get('translation',(0.,0.,0.)))@Quaternion((w,x,y,z)).to_matrix().to_4x4()
        world=parent@rigid
        if 'mesh' in node:
            for el in gltf['meshes'][node['mesh']]['primitives']:yield el,np.asarray(world,np.float32)
        for child in node.get('children',[]):yield from walk(child,world)
    from itertools import chain
    roots=[i for i in gltf['scenes'][gltf.get('scene',0)]['nodes']
           if visible is None or gltf['nodes'][i].get('name') in visible]
    if not roots:raise ValueError('No visible nodes '+file.stem)
    for el,tr in chain.from_iterable(walk(i,Matrix.Identity(4))for i in roots):
        attr=el['attributes']
        v=get(attr['POSITION'],3)
        n=get(attr['NORMAL'],3)
        if len(gltf['meshes'])>1:
            v=np.einsum('ij,kj->ik',v,tr[:3,:3])+tr[:3,3]
            n=np.einsum('ij,kj->ik',n,tr[:3,:3])
        nn.append(n)
        f=get(el['indices'],1).reshape(-1,3).astype(np.int32)
        vv.append(v);ff.append(f+offset);offset+=len(v)
        mm.append(np.full(len(f),el['material'],np.int32));uu.append(get(attr['TEXCOORD_0'],2))
    v=np.vstack(vv)[:,[0,2,1]].copy();v[:,1]*=-1.
    f=np.vstack(ff);m=np.concatenate(mm)
    uv=np.vstack(uu);uv[:,1]=1.-uv[:,1]
    mesh=bpy.data.meshes.new(file.stem)
    mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.add(f.size);mesh.loops.foreach_set('vertex_index',f.ravel())
    mesh.polygons.add(len(f));mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3)
    for material in gltf['materials']:mesh.materials.append(shader(material['name'],s.frame_current in NIGHT))
    mesh.polygons.foreach_set('material_index',m)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),np.bool_))
    mesh.uv_layers.new(name='TEXCOORD_0').uv.foreach_set('vector',uv[f.ravel()].ravel())
    mesh.update()
    n=np.vstack(nn)[:,[0,2,1]].copy();n[:,1]*=-1.
    mesh.normals_split_custom_set_from_vertices(n)
    o=bpy.data.objects.new(file.stem,mesh);o.location=loc.tolist();o.rotation_euler[2]=angle;col.objects.link(o)
    return len(f)
def insert(cam,k):
    col=bpy.data.collections.new('MSFS check');s.collection.children.link(col)
    total=0;counts={}
    # SDK vertex-count limit for High, in addition to hand-authored switches.
    def min_size(lod):
        f=path.parent/lod.get('ModelFile')
        data=gltf if f==highest else json.loads(f.read_text('utf8'))
        n=sum(q['count']for q in data['accessors'] if 'min' in q)
        bound=0. if n<=1000 else n*.0004 if n<=250000 else 100.*math.sqrt(n/250000.)
        return max(float(lod.get('minSize')),bound)
    for path in sorted(lib.glob('*/TFU_*.xml')):
        doc=ET.parse(path).getroot();instances=positions.get(doc.get('guid'))
        if not instances:continue
        lods=doc.findall('LODS/LOD')
        highest=path.parent/lods[0].get('ModelFile')
        gltf=json.loads(highest.read_text(encoding='utf8'))
        p=[x for x in gltf['accessors']if 'min'in x]
        mx=np.max([e['max']for e in p],0);mn=np.min([e['min']for e in p],0)
        for pos,angle in instances:
            center=(mx+mn)[[0,2,1]]*[.5,-.5,.5]+pos
            ratio=100*np.linalg.norm(mx-mn)*cam.data.lens/(36*.625*max(1,np.linalg.norm(center-np.array(cam.location))))
            index=next((i for i,x in enumerate(lods) if min_size(x)<=ratio),len(lods)-1)
            if k!='auto':index=min(len(lods)-1,int(k))
            counts[index]=counts.get(index,0)+1
            total+=unpack(path.parent/lods[index].get('ModelFile'),col,pos,angle)
    bridge={}
    for ref in stands:
        obj=ref.find('SceneryObject')
        title=obj.find('SimObject').get('containerTitle')
        folder=root/'SimObjects/Landmarks'/title/'model'
        if not folder.is_dir():continue
        pos,angle=location(obj)
        ratio=100*23*cam.data.lens/(36*.625*max(1,np.linalg.norm(pos-np.array(cam.location))))
        index=next((i for i,t in enumerate([48,18,5,0]) if t<=ratio),3)
        if k!='auto':index=min(3,int(k))
        if index not in bridge:
            total+=unpack(folder/(title+f'_LOD{index:02d}.gltf'),col,pos,angle)
            bridge[index]=col.objects[-1].data
        else:
            ob=bpy.data.objects.new('Bridge '+ref.get('parkingNumber'),bridge[index])
            ob.location=pos.tolist();ob.rotation_euler[2]=angle;col.objects.link(ob)
    print(total,'triangles',counts,flush=True)
    return col
import os
s.cycles.samples=int(os.getenv('TFU_REVIEW_SPP','14'))
s.render.resolution_x=int(os.getenv('TFU_REVIEW_W','1536'))
s.render.resolution_y=round(s.render.resolution_x*.625);s.render.resolution_percentage=100
s.cycles.use_denoising=True
for item in (sys.argv[sys.argv.index('--')+1:] if __name__=='__main__' else []):
    name,mode=item.split(':')
    mk=next(q for q in s.timeline_markers if q.frame==1)
    original=mk.camera
    if name=='G1':mk.camera=gate
    s.frame_set(1 if name=='G1' else int(name))
    cam=gate if name=='G1' else s.camera;s.camera=cam;s.view_settings.exposure=cam['EV']
    c=insert(cam,mode)
    s.render.filepath=str(BASE/'work'/('sim'+name+mode+'.png'))
    bpy.ops.render.render(write_still=True)
    mk.camera=original
    for o in list(c.objects):
        mesh=o.data;bpy.data.objects.remove(o,do_unlink=True)
        if not mesh.users:bpy.data.meshes.remove(mesh)
    bpy.data.collections.remove(c)
