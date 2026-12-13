"""Export TFU's own glass jetway to a native, articulated SimObject.
Three IK chains per stand. No dependency on third-party binaries or custom gauges.
"""
from scenery import Part,pack
from materials import *
from collections import defaultdict
import boarding as b
import modelkit as kit
from airside import pier_positions
from math import degrees,radians,sin,cos,atan2
ID='Tianfu_GlassBridge'
SUBDIR=r'SimObjects\Landmarks\Tianfu_GlassBridge'
GROUP=('ZUTF-Jetway','SimObject',SUBDIR,SUBDIR)
SIZES=[48,18,5,0]
def structure(out):
    root=Element('ModelInfo',version='1.1',guid=guid(ID))
    lods=sub(root,'LODS')
    for i,value in enumerate(SIZES):
        sub(lods,'LOD',MinSize=str(value),ModelFile=ID+f'_LOD{i:02d}.gltf')
    for name,a,z,advance,rate in [('IK_MainHandle','Turntable','HeadPivot',.401,3.45),
              ('IK_SecondaryHandle','Cabin','CabinSeal',.457,23.),
              ('IK_WheelsGroundLock','LegAxis','Pavement',8.01,79.)]:
        chain=sub(root,'IKChain',Name=name)
        for key,text in [('Start',a),('End',z),('TranslationSpeed',advance),('RotationSpeed',rate)]:
            sub(chain,key).text=str(text)
    rules={'Turntable':{'Bank':(-14.1,9.57),'Heading':None}}
    for i in range(3):rules['Slide'+str(i+1)]={'X':(b.MINX[i],b.MAXX[i])}
    rules.update({'Cabin':{'Pitch':None,'Bank':None,'Heading':None},'LegAxis':{},
                'RunningGear':{'X':(1.015,6.8)},'Pavement':{}})
    for name,dofs in rules.items():
        con=sub(root,'IKConstraint')
        sub(con,'Node').text=name
        for axis,interval in dofs.items():
            prop=sub(con,axis)
            if interval:prop.attrib.update(min=str(interval[0]),max=str(interval[1]))
    xml(root,out/(ID+'.xml'))

def batches(model,level):
    parts=defaultdict(list)
    for m in model.meshes.values():
        v=np.concatenate(m.verts);f=np.concatenate(m.tris);mat=np.concatenate(m.mids)
        uv=np.vstack(m.uv).astype(np.float32) if m.uv else None
        if uv is not None:assert len(uv)==len(v)
        for slot,index in m.slots.items():
            faces=f[mat==index]
            a=np.linalg.norm(face_normals(v,faces),axis=1)*.5
            q=Part('rig',slot,v,faces,m.smooth,smooth_normals(v,faces)if m.smooth else None,uv,a)
            threshold=(.000001,.006,.033,.512)[level]
            g=q.subset(a>=threshold)
            if g:parts[m.name.split(' · ')[0]].append(g)
    return parts

def gltf(out,level):
    source=kit.Model()
    chain=b.rig(source,level)
    groups=batches(source,level)
    data=SceneryModel(ID+f'_LOD{level:02d}')
    nodes=[];meshes=[];idx={}
    data.data['nodes']=nodes
    data.data['meshes']=meshes
    for j in chain:
        node=dict(name=j.name,translation=y_up(np.array([j.offset]))[0].astype(float).tolist())
        if j.bank:node['rotation']=[0.,0.,sin(j.bank*.5),cos(j.bank*.5)]
        if j.parent:nodes[idx[j.parent]].setdefault('children',[]).append(len(nodes))
        idx[j.name]=len(nodes)
        nodes.append(node)
        parts=groups[j.name]
        if not parts:continue
        node['mesh']=len(meshes)
        data.prims=[]
        meshes.append(dict(name=j.name+'_Body',primitives=data.prims))
        pack(data,parts,np.zeros(3),max(1,level),'bridge')
    assert data.data['nodes'][0]['name']=='Foundation'
    assert set(['Turntable','HeadPivot','Cabin','CabinSeal','LegAxis','RunningGear','Pavement'])<=idx.keys()
    info=data.write(out)
    return info,len(meshes),{e['uri']for e in data.images}

def export_bridge(src):
    folder=src/Path(SUBDIR)
    target=folder/'model';target.mkdir(parents=True,exist_ok=True)
    (folder/'sim.cfg').write_text('[fltsim.0]\ntitle='+ID+'\nmodel=\ntexture=\n\n[General]\ncategory=StaticObject\nDistanceToNotAnimate=1600\n\n[Surface]\nIgnoreObjectsCollision=1\n',encoding='ascii')
    (target/'model.cfg').write_text('[models]\nnormal='+ID+'.xml\n',encoding='ascii')
    structure(target)
    images=set()
    for i in range(4):
        stats,meshes,refs=gltf(target,i)
        print('TFU bridge',i,stats,'mesh nodes',meshes,flush=True)
        images.update(refs)
    texture=folder/'texture';texture.mkdir(exist_ok=True)
    for name in images:
        for suffix in ('','.xml'):
            shutil.copyfile(src/'ZUTF_ModelLib/texture'/(name+suffix),texture/(name+suffix))
    return folder

def fit(v,h):
    # Find a valid pose for each nominal door. Native MSFS handles aircraft-specific
    # exit definitions at runtime. This is an analytic design check only.
    L=np.hypot(np.linalg.norm(v),h-b.MOUNT)
    slope=atan2(h-b.MOUNT,np.linalg.norm(v));turn=atan2(v[1],v[0])
    limits=(b.PIVOT+sum(b.MINX),b.PIVOT+sum(b.MAXX))
    r=(L-limits[0])/(limits[1]-limits[0])
    slides=np.array(b.MINX)+(np.array(b.MAXX)-b.MINX)*r
    strut=b.MOUNT+sin(slope)*(sum(slides)+b.G1)-cos(slope)*b.BRACKET-b.TYRE
    return turn,slope,tuple(slides),strut,0<=r<=1 and -14.1<=degrees(slope)<=9.57 and 1.015<=strut<=6.8
def approach(stand,fwd=12.75,width=1.926,h=3.5):
    q=stand['xy'];o=stand['pivot']
    axis=stand['axis']
    left=np.array([-axis[1],axis[0]])
    pivot=q-o-fwd*axis-(width+b.DOOR)*left
    return np.array([pivot@axis,pivot@left]),h

def test_poses():
    import csv
    from stand_ids import STOW_YAW
    chain=b.rig(kit.Model(),1)
    parked=b.pose(chain)
    assert abs(parked['Pavement'][2,3])<.0005
    stands=pier_positions()
    rows=[];errors=[]
    for n,s in stands.items():
        poses=[('narrow',12.75,1.926,3.5)]
        if s['heavy']:poses+=[('wide',23.2,2.93,4.86)]
        for kind,fwd,wide,h in poses:
            v,h=approach(s,fwd,wide,h)
            turn,pitch,sl,strut,ok=fit(v,h)
            rest=radians(STOW_YAW.get((s['number'],s['suffix']),0.))
            matrices=b.pose(chain,sl,pitch,turn-rest,math.pi/2-turn,strut)
            ground=matrices['Pavement'][:3,3]
            heading=np.array([[cos(rest),-sin(rest),0],[sin(rest),cos(rest),0],[0,0,1.]])
            head=heading@matrices['CabinSeal'][:3,3]
            err=np.linalg.norm(head-[v[0],v[1]+b.DOOR,h])
            if not ok or err>.002 or abs(ground[2])>.001:errors.append((n,kind))
            rows.append([n,kind,round(sum(sl)+b.PIVOT,2),round(degrees(turn-rest),2),round(degrees(pitch),2),round(strut,2),float(round(err,6)),float(round(ground[2],6)),ok,round(degrees(rest),3)])
    with (ROOT/'docs/bridge_envelope.csv').open('w',encoding='utf-8-sig',newline='')as file:
        writer=csv.writer(file);writer.writerow('stand door_assumption reach_m slew_deg elevation_deg leg_m door_error_m wheel_z_m within_limits parked_rotation_deg'.split())
        writer.writerows(rows)
    print('Analytic bridge poses',len(rows),'out of range',len(errors),errors[:16])
    return errors

if __name__=='__main__':
    test_poses()
    if '--test' in sys.argv:sys.exit(0)
    if '--scratch' in sys.argv:
        from facility import generate
        src=project(WORK/'armtest','tianfu-dev-bridges',[GROUP])
        textures(src)
        export_bridge(src)
        # Keep test resources local; only compile the three types required by the real package.
        g,S=generate(src)
        filename=src/'Scene/zutf-airport.xml'
        doc=ET.parse(filename)
        for obj in doc.findall('Airport/Jetway/SceneryObject/SimObject'):
            obj.set('containerTitle',ID)
        xml(doc.getroot(),filename)
        for key in ('TFU_Tower1','TFU_Tower2'):
            shutil.copytree(PROJECT/'PackageSources/ZUTF_ModelLib'/key,src/'ZUTF_ModelLib'/key,dirs_exist_ok=True)
    else:export_bridge(PROJECT/'PackageSources')
