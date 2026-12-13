"""Occlusion test for original glTFs and placed jetways in airport XML.
Run with Blender --background --factory-startup --python-exit-code 1 -P src/msfs/stand_view.py.
No game processes, aircraft inputs or third-party geometry required.
"""
from pathlib import Path
import math,sys,json,csv
import numpy as np
from xml.etree import ElementTree as ET
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/msfs')]
from georef import xy,local_yaw
from stand_ids import identifier,span
src=ROOT/'MSFS2024/PackageSources'
lib=src/'ZUTF_ModelLib'
airport=ET.parse(src/'Scene/zutf-airport.xml').find('Airport')
def pos(e):return np.array([*xy(float(e.get('lat')),float(e.get('lon'))),0.])
def yaw(e):return local_yaw(float(e.get('heading')),float(e.get('lon')))
def axis(e):return np.array([math.cos(yaw(e)),math.sin(yaw(e)),0.])
def models():
    placements=ET.parse(src/'Scene/tfu-placement.xml').getroot()
    files={}
    for xml in lib.glob('*/TFU_*.xml'):
        model=ET.parse(xml).getroot()
        if model.find('LODS/LOD') is not None:files[model.get('guid')]=xml.parent/model.find('LODS/LOD').get('ModelFile')
    for e in placements.findall('SceneryObject'):
        ref=e.find('LibraryObject')
        if ref is not None and ref.get('name') in files:
            yield files[ref.get('name')],e
    for j in airport.findall('Jetway'):
        obj=j.find('SceneryObject')
        label=obj.find('SimObject').get('containerTitle')
        yield src/'SimObjects/Landmarks'/label/'model'/(label+'_LOD00.gltf'),obj
def triangles(file,e):
    g=json.loads(file.read_text('utf8'));blob=file.with_suffix('.bin').read_bytes()
    def pull(idx,cols):
        a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
        dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        assert 'byteStride' not in v
        return np.frombuffer(blob,dtype,a['count']*cols,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,cols)
    def walk(i,parent):
        node=g['nodes'][i]
        x,y,z,w=node.get('rotation',(0,0,0,1))
        transform=parent@Matrix.LocRotScale(Vector(node.get('translation',(0,0,0))),Quaternion((w,x,y,z)),Vector(node.get('scale',(1,1,1))))
        if 'mesh'in node:
            tr=np.array(transform,dtype=np.float32)
            for el in g['meshes'][node['mesh']]['primitives']:
                source=pull(el['attributes']['POSITION'],3)
                points=np.einsum('ij,kj->ik',source,tr[:3,:3])+tr[:3,3]
                indices=pull(el['indices'],1).reshape(-1,3).astype(np.int32)
                yield points,indices,g['materials'][el['material']]['name']
        for child in node.get('children',[]):yield from walk(child,transform)
    loc=pos(e);loc[2]+=float(e.get('alt','0'))
    transform=Matrix.Translation(Vector(loc))@Matrix.Rotation(yaw(e),4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
    for node in g['scenes'][g.get('scene',0)]['nodes']:yield from walk(node,transform)
def views():
    parking={identifier(e):e for e in airport.findall('TaxiwayParking')}
    for item in airport.findall('VDGS'):
        no=identifier(item,'parkingNumber');e=item.find('SceneryObject')
        v=axis(e);w=np.array([-v[1],v[0],0.])
        center=pos(e)+v*.30+np.array([0.,0.,6.72])
        p=pos(parking[no]);assert (p-center)@v>19.5
        choices=[('narrow',14.55,4.14,.544)]
        if span(no)>40:choices.append(('wide',25.28,5.93,.612))
        for air,nose,h,lateral in choices:
            for d in (0.,5.,18.,40.):
                origin=p+v*(d-nose)-w*lateral+[0.,0.,h]
                for left,up in ((0,0),(-1,1),(1,1),(1,-1),(-1,-1)):
                    target=center+w*(left*1.105)+[0.,0.,.711*up]
                    yield (no,air,int(d),left,up),origin,target
def check():
    signatures,A,B=zip(*views())
    A=np.array(A);B=np.array(B)
    lo=np.minimum(A,B);hi=np.maximum(A,B)
    delta=B-A
    length=np.linalg.norm(delta,axis=1)
    unit=delta/length[:,None]
    hits={};total=0;instances=0
    for file,obj in models():
        instances+=1
        for verts,faces,m in triangles(file,obj):
            total+=len(faces)
            mn=verts.min(axis=0);mx=verts.max(axis=0)
            subset=np.flatnonzero(np.all((lo<=mx)&(hi>=mn),axis=1))
            if len(subset)==0:continue
            if len(faces)>15000:
                # None of the sight lines leave this vertical band.
                zz=verts[faces.ravel(),2].reshape(-1,3)
                faces=faces[(zz.max(axis=1)>=4.1)&(zz.min(axis=1)<=7.5)]
                if not len(faces):continue
                idx,reverse=np.unique(faces.ravel(),return_inverse=True)
                verts=verts[idx];faces=reverse.reshape(-1,3)
            tree=BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
            for j in subset:
                point,normal,id,distance=tree.ray_cast(Vector(A[j]),Vector(unit[j]),float(length[j]-.028))
                if id is None:continue
                if j not in hits or hits[j][0]>distance:
                    hits[j]=(round(distance,3),file.stem,m,[round(float(c),3) for c in point])
    result=dict(scope='Straight final lead-in, illustrative left-seat eye offsets from two fictional airframes. Source glTF LOD0, XML placements, retracted bridges, level apron. Center and four corners at 40 / 18 / 5 / 0 m. Excludes other aircraft, service traffic, terrain, windshield and HUD.',stands=len(set(a[0]for a in signatures)),aircraftCases=len(signatures)//20,instances=instances,triangles=total,sightLines=len(signatures),blocked=len(hits),hiddenCenters=sum(signatures[i][3]==0 for i in hits),details=[dict(case=signatures[i],hit=hits[i])for i in sorted(hits)])
    (ROOT/'docs/cockpit_view.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    print({k:v for k,v in result.items()if k not in ('details','scope')},result['details'][:2],flush=True)
if __name__=='__main__':check()
