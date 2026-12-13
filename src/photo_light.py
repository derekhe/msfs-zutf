"""Light study of the southern elevation and the landside approach, for Cycles only."""
from pathlib import Path
import bpy,sys,math,os,json
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from light_keys import NIGHT,transitions
from render import gpu
s=bpy.context.scene
def key(obj,attr,frame,value):
    setattr(obj,attr,value)
    obj.keyframe_insert(attr,frame=frame)
def dark(o,attr,val):
    prev=getattr(o,attr)
    prev=prev if isinstance(prev,(float,int)) else tuple(prev)
    for f in transitions(21,s.frame_end):key(o,attr,f,val if f in NIGHT else prev)
def bsdf(name):return next(n for n in bpy.data.materials[name].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def daylight(beam=(.002,-.831,-.556),metal=.702,rough=.229):
    s.frame_set(1)
    b=bsdf('shellBright')
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    if 'Anisotropic IOR Level' in b.inputs:b.inputs['Anisotropic IOR Level'].default_value=.56
    sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
    for fr in (105,107):
        s.frame_set(fr)
        for obj,attr in [(sun,'rotation_euler'),(sun.data,'angle'),(sun.data,'energy'),(sun.data,'color')]:obj.keyframe_insert(attr,frame=fr)
    key(sun,'rotation_euler',106,Vector(beam).to_track_quat('-Z','Y').to_euler())
    key(sun.data,'energy',106,5.81)
    key(sun.data,'angle',106,math.radians(2.07))
    key(sun.data,'color',106,(1.,.941,.851))
    s.frame_set(1)
def night():
    s.frame_set(1)
    for name,c,p in [('roof',(.154,.372,.762,1.),.098),('shellBright',(.193,.444,.844,1.),.164),
                     ('roofCool',(.121,.392,.826,1.),.086),('arcRoof',(.162,.398,.795,1.),.105)]:
        b=bsdf(name)
        for prop,val in [('Emission Color',c),('Emission Strength',p)]:dark(b.inputs[prop],'default_value',val)
    counts={}
    for ob in s.objects:
        if ob.type!='LIGHT' or ob.data.type!='AREA':continue
        name=ob.data.name.split('.')[0];counts[name]=counts.get(name,0)+1
        if name in ('夜景 · 高架道灯','夜景 · 道灯'):
            power=ob.data
            dark(power,'energy',6000. if '高架' in name else 1950.)
            power.color=(1.,.646,.358)
            power.spread=math.radians(138.)
    print('Existing approach lights:',sum(v for k,v in counts.items() if '道灯'in k),flush=True)
    s.frame_set(1)
def concrete():
    # Joint-aligned colour variation at 6 m, larger pours at 84 m. Keep the
    # existing packed aggregate detail at 1:1 scale with the structural joints.
    b=bsdf('apron');nt=b.id_data
    def node(tag,x,y):
        n=nt.nodes.new('ShaderNode'+tag)
        n.location=(x,y)
        return n
    def attach(src,dst):nt.links.new(src,dst)
    coord=next(n for n in nt.nodes if n.type=='TEX_COORD')
    joints=next(n for n in nt.nodes if n.type=='TEX_BRICK')
    joints.inputs['Mortar Size'].default_value=.032
    joints.inputs['Mortar'].default_value=(.098,.095,.086,1)
    old=b.inputs['Base Color'].links[0].from_socket
    for i,(pitch,mn,mx) in enumerate(((6.,.819,1.065),(84.,.718,1.028))):
        y=1460+i*365
        mul=node('VectorMath',-1020,y);mul.operation='SCALE'
        mul.inputs['Scale'].default_value=1/pitch;attach(coord.outputs['Object'],mul.inputs[0])
        quant=node('VectorMath',-818,y);quant.operation='FLOOR'
        attach(mul.outputs[0],quant.inputs[0])
        rnd=node('TexWhiteNoise',-601,y)
        attach(quant.outputs[0],rnd.inputs['Vector'])
        adjust=node('Math',-398,y);adjust.operation='MULTIPLY_ADD'
        adjust.inputs[1].default_value=mx-mn;adjust.inputs[2].default_value=mn
        attach(rnd.outputs[0],adjust.inputs[0])
        tint=node('MixRGB',-185+i*188,y);tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1.
        attach(old,tint.inputs[1]);attach(adjust.outputs[0],tint.inputs[2])
        old=tint.outputs[0]
    attach(old,b.inputs['Base Color'])
    raw=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    rough=node('Math',-186,1020);rough.operation='MULTIPLY_ADD'
    rough.inputs[1].default_value=.454;rough.inputs[2].default_value=.445
    attach(raw.outputs['Color'],rough.inputs[0]);attach(rough.outputs[0],b.inputs['Roughness'])
def avenue():
    # Trunk and adjacent public roads are Blender-only context. Distribute the
    # supports along recorded polylines, blanking intersections and duplicate edges.
    paths=json.loads((ROOT/'assets/district.json').read_text('utf8'))['data']['road']
    roads=[]
    for kind,h,pts in paths:
        if kind not in ('trunk','primary','secondary','motorway','residential','tertiary'):continue
        points=np.asarray(pts)
        if np.min(abs(points[:,0]))>1590 or np.max(points[:,1])<950 or np.min(points[:,1])>3030:continue
        w={'trunk':12.3,'primary':10.6,'secondary':10.,'motorway':14.,'tertiary':8.}.get(kind,6.3)
        roads.append((kind,points,w))
    lines=np.array([(k,l)for _,p,w in roads for k,l in zip(p,p[1:])])
    widths=np.array([w for _,p,w in roads for _ in p[1:]])
    dirs=lines[:,1]-lines[:,0]
    lens=np.maximum((dirs**2).sum(1),.001)
    def inside(pt):
        delta=pt-lines[:,0]
        v=np.clip((delta*dirs).sum(1)/lens,0,1)
        return np.any(np.linalg.norm(delta-dirs*v[:,None],axis=1)<widths*.5+.09)
    c=bpy.data.collections.new('进场大道  |  路灯与照明')
    bpy.data.collections['10  灯光'].children.link(c)
    def source(name,power,col,sz):
        a=bpy.data.lights.new(name,'AREA');a.shape='RECTANGLE'
        a.size=sz;a.size_y=sz*.394;a.color=col;a.spread=math.radians(142.)
        a.energy=0.
        dark(a,'energy',power)
        return a
    center=source('道路 · 进场大道',7170.,(1.,.477,.186),6.75)
    side=source('道路 · 辅路',3100.,(1.,.706,.433),5.87)
    lamp=bpy.data.materials.new('白橙色路灯 · 出光面')
    lamp.use_nodes=True
    head=next(n for n in lamp.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    head.inputs['Base Color'].default_value=(.685,.69,.665,1)
    head.inputs['Emission Color'].default_value=(1.,.561,.235,1)
    dark(head.inputs['Emission Strength'],'default_value',87.)
    verts=[];faces=[];ids=[]
    def beam(a,b,w,d,idx=0):
        a,b=Vector(a),Vector(b)
        m=(b-a).to_track_quat('Z','Y').to_matrix()
        old=len(verts)
        for anchor in (a,b):
            for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
                verts.append(tuple(anchor+m@Vector((x*w*.5,y*d*.5,0))))
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            faces.append(tuple(j+old for j in f));ids.append(idx)
    bases=[]
    for typ,p,w in roads:
        central=typ=='trunk'
        if typ not in ('primary','trunk','secondary'):continue
        inter=37.5 if central else 57.6
        dists=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        for pos in np.arange(inter*.54,dists[-1]-4,inter):
            i=np.searchsorted(dists,pos)
            tangent=(p[i]-p[i-1])/(dists[i]-dists[i-1])
            pt=p[i-1]+tangent*(pos-dists[i-1])
            if not (1006.<pt[1]<2950. and abs(pt[0])<1352.):continue
            if not central and abs(pt[0])>620 and abs(tangent[1])>.74:continue
            v=np.array([-tangent[1],tangent[0]])
            if v[0]*pt[0]<0:v=-v
            foot=pt+v*(w/2+.442)
            if inside(foot) or (bases and np.min(np.linalg.norm(np.array(bases)-foot,axis=1))<11.):continue
            bases.append(foot)
            h=11.32 if central else 8.64
            bulb=foot-v*2.1
            beam([*foot,-.55],[*foot,h],.187,.184)
            beam([*foot,h-.3],[*bulb,h+.26],.144,.139)
            beam([*(bulb+v*.45),h+.193],[*(bulb-v*.96),h+.193],.552,.2)
            beam([*(bulb+v*.39),h+.045],[*(bulb-v*.94),h+.045],.471,.13,1)
            obj=bpy.data.objects.new('进场路  |  照明',center if central else side)
            c.objects.link(obj);obj.location=(*bulb,h-.12)
            aim=Vector((*pt,-.31))-obj.location
            obj.rotation_euler=aim.to_track_quat('-Z','Y').to_euler()
    # Perimeter downlights on mapped buildings in the far business district.
    warm=source('工作区 · 暖光',12289.,(1.,.542,.214),8.2)
    cool=source('工作区 · 中性光',9208.,(1.,.819,.621),6.22)
    rng=np.random.default_rng(1242)
    buildings=json.loads((ROOT/'assets/district.json').read_text('utf8'))['data']['building']
    for i,(typ,levels,footprint) in enumerate(buildings):
        poly=np.asarray(footprint)
        p=poly.mean(axis=0)
        if not (1100.<p[1]<2890. and abs(p[0])<1720.):continue
        if abs(p[0])<450 and p[1]<1690:continue
        if i in (39,41,42,43):continue
        r=poly[:-1]-p
        area=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1])*.5
        if not 1580.<abs(area)<90000.:continue
        height=min(9.4,levels*3.87-1.5) if levels else 8.64
        for a,b in zip(poly,poly[1:]):
            d=np.linalg.norm(b-a)
            if d<35.:continue
            t=(b-a)/d
            outward=np.sign(area)*np.array([t[1],-t[0]])
            if outward[1]>.5 or rng.random()<.36:continue
            spacing=int(np.maximum(1,np.round(d/49.)))
            choice=warm if rng.random()<.493 else cool
            for u in (np.arange(spacing)+.5)/spacing:
                if rng.random()<.079:continue
                q=a+(b-a)*u+outward*.65
                light=bpy.data.objects.new('工作区  |  墙面灯',choice);c.objects.link(light)
                light.location=(*(q+outward*2.39),height-.285)
                light.rotation_euler=Vector((*(outward*1.99),-height)).to_track_quat('-Z','Y').to_euler()
                beam([*(q-t*.826),height],[*(q+t*.826),height],.584,.418,1)
    mesh=bpy.data.meshes.new('进场路  |  灯杆、支架和灯头');mesh.from_pydata(verts,[],faces)
    mesh.materials.append(bpy.data.materials['silver']);mesh.materials.append(lamp)
    mesh.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);c.objects.link(obj)
    print('Landside streetlights',len(bases),flush=True)
    s.frame_set(1)
def render(frame,code,width=880,samples=6):
    gpu()
    s.render.resolution_x=width;s.render.resolution_y=round(width*.625);s.render.resolution_percentage=100
    s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.082
    s.render.use_persistent_data=True
    s.frame_set(frame);s.view_settings.exposure=s.camera['EV']
    print('Study',code,frame,tuple(s.camera.location),flush=True)
    s.render.filepath=str(ROOT/'work'/(code+'.png'))
    bpy.ops.render.render(write_still=True)
def finish():
    if '进场大道  |  路灯与照明' in bpy.data.collections:return
    daylight()
    night()
    concrete()
    avenue()
    s.frame_set(1)
if __name__=='__main__':
    finish()
    if 'pair' in sys.argv:
        render(106,'plus106',1280,10)
        render(107,'plus107',1280,10)
    if 'publish' in sys.argv:
        for name in ('使用说明.md','现场对照记录.md','资料与精度.md'):
            doc=bpy.data.texts[name];doc.clear();doc.write((ROOT/'docs'/name).read_text('utf8'));doc.cursor_set(0)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'ZUTF_Tianfu.blend'),compress=True,relative_remap=True)
