"""Scene writer for Microsoft Flight Simulator 2024. Uses only authoring data from this project."""
import json,uuid,math,os,ast
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.etree.ElementTree import Element,SubElement as sub
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'work'
PROJECT=ROOT/'MSFS2024'
BASE='tianfu-airport-zutf-chengdu'
NAME='ZUTF'
def make_palette():
    tree=ast.parse((ROOT/'src/shaders.py').read_text('utf8'))
    return ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name) and x.targets[0].id=='palette'))
PALETTE=make_palette()
def lin(x):return (x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)
def colour(code):return [round(lin(int(code[i:i+2],16)/255),5) for i in (0,2,4)]
def guid(name):
    return '{'+str(uuid.uuid5(uuid.NAMESPACE_URL,'local/tfu-msfs2024/'+name)).upper()+'}'
def xml(e,path):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    ET.indent(e,space='  ')
    ET.ElementTree(e).write(path,encoding='utf-8',xml_declaration=True)
def project(p=PROJECT,pkg=BASE,extra=None):
    p=Path(p)
    pr=Element('Project',Version='2',Name=NAME,FolderName="Packages",PublishingGroupFolderName="PublishingGroupsContent",MetadataFolderName="PackagesMetadata",PublishingGroupMetadataFolderName="PublishingGroupsMetadata")
    sub(pr,'OutputDirectory').text='.'
    sub(pr,'TemporaryOutputDirectory').text='_PackageInt'
    sub(pr,'PublishingGroupTemporaryOutputDirectory').text='_PublishingGroupInt'
    sub(sub(pr,'Packages'),'Package').text='PackageDefinitions\\'+pkg+'.xml'
    sub(pr,'PublishingGroups')
    xml(pr,p/(NAME+'.xml'))
    bundle=Element('AssetPackage',Version="0.10.4")
    info=sub(bundle,'ItemSettings')
    sub(info,'ContentType').text='SCENERY'
    sub(info,'Title').text='ZUTF - Chengdu Tianfu International'
    sub(info,'Manufacturer')
    sub(info,'Creator').text='Tianfu Scenery'
    flags=sub(bundle,'Flags')
    sub(flags,'VisibleInStore').text='false'
    sub(flags,'CanBeReferenced').text='false'
    sub(bundle,'PackageOrderHint').text='CUSTOM_WORLD_SCENERY'
    groups=sub(bundle,'AssetGroups')
    args=[('ZUTF-Models','ModelLib','ZUTF_ModelLib','scenery\\tianfu\\zutf'),('ZUTF-Airport','BGL','Scene','scenery\\tianfu\\zutf')]
    if extra and any(q[0]=='ZUTF-Docking'for q in extra):
        k,_,folder,dest=args[1]
        args[1]=(k,'Airport',folder,dest)
    for name,kind,src,dest in args+(extra or []):
        a=sub(groups,'AssetGroup',Name=name)
        sub(a,'Type',Version=('1' if kind in ('ModelLib','SimObject') else '0')).text=kind
        sub(sub(a,'Flags'),'FSXCompatibility').text='false'
        sub(a,'AssetDir').text='PackageSources\\'+src+'\\'
        sub(a,'OutputDir').text=dest+'\\'
        (p/'PackageSources'/src).mkdir(parents=True,exist_ok=True)
    xml(bundle,p/'PackageDefinitions'/(pkg+'.xml'))
    return p/'PackageSources'

from georef import ll,convergence,LIBRARY_HEADING
def pos(x,y,alt=0,hdg=22.05,agl=True):
    lat,lon=ll(x,y)
    hdg=(hdg+convergence(lon))%360.
    tf='TRUE' if agl else 'FALSE'
    return dict(lat=f'{lat:.11f}',lon=f'{lon:.11f}',alt=f'{alt:.4f}',pitch='0.0000',bank='0.0000',heading=f'{hdg:.5f}',imageComplexity='VERY_SPARSE',altitudeIsAgl=tf,snapToGround=tf,snapToNormal='FALSE')
def place(el,key,x,y,alt=0,hdg=LIBRARY_HEADING,agl=True,scale=1.):
    so=sub(el,'SceneryObject',**pos(x,y,alt,hdg,agl))
    sub(so,'LibraryObject',name=guid(key),scale=f'{scale:.6f}')
    return so

def read_meshes():
    meta=json.loads((WORK/'scene.json').read_text('utf-8'))
    with (WORK/'geometry.bin').open('rb') as fp:
        for coll,name,smooth,slots,n,nf,hasuv in meta['meshes']:
            v=np.fromfile(fp,'<f4',3*n).reshape(n,3)
            f=np.fromfile(fp,'<i4',3*nf).reshape(nf,3)
            m=np.fromfile(fp,'<u2',nf)
            uv=np.fromfile(fp,'<f4',n*2).reshape(n,2) if hasuv else None
            yield coll,name,smooth,slots,v,f,m,uv
def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def face_normals(v,f):
    return np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
def smooth_normals(v,f):
    raw=face_normals(v,f)
    nor=np.zeros_like(v)
    for j in range(3):np.add.at(nor,f[:,j],raw)
    return unit(nor)
def y_up(v):
    return (v[:,(0,2,1)]*[1,1,-1]).astype('<f4')
def model_info(path,key,thresholds):
    e=Element('ModelInfo',version='1.1',guid=guid(key))
    if thresholds:
        lod=sub(e,'LODS')
        for i,t in enumerate(thresholds):
            sub(lod,'LOD',minSize=str(t),ModelFile=key+f'_LOD{i:02d}.gltf')
    xml(e,path/(key+'.xml'))
def tangents(v,f,normal,uv):
    """Area-weighted tangents for generated panel strips, including mirrored pieces."""
    v=np.asarray(v,np.float64)
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]
    u,t,w=uv[f[:,0]],uv[f[:,1]],uv[f[:,2]]
    d=t-u;e=w-u
    det=d[:,0]*e[:,1]-e[:,0]*d[:,1]
    valid=abs(det)>1.e-10
    weight=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    weight=np.where(valid,weight*np.sign(det),0.)[:,None]
    s=unit((b-a)*e[:,1,None]-(c-a)*d[:,1,None])*weight
    r=unit((c-a)*d[:,0,None]-(b-a)*e[:,0,None])*weight
    S=np.zeros_like(v);T=np.zeros_like(v)
    for i in range(3):
        np.add.at(S,f[:,i],s);np.add.at(T,f[:,i],r)
    N=unit(normal.astype(np.float64))
    along=S-N*np.sum(N*S,axis=1)[:,None]
    missing=np.linalg.norm(along,axis=1)<1.e-9
    axis=np.eye(3)[np.argmin(abs(N[missing]),axis=1)]
    along[missing]=np.cross(N[missing],axis)
    along=unit(along)
    flip=np.where(np.sum(T*np.cross(N,along),axis=1)<0.,-1.,1.)
    assert np.all(np.abs(np.sum(N*along,axis=1))<1.e-5)
    assert np.all(np.abs(np.linalg.norm(along,axis=1)-1.)<1.e-6)
    return np.column_stack((along,flip)).astype('<f4')
class Model:
    def __init__(self,name):
        self.name=name
        self.bits=bytearray()
        self.prims=[];self.mats={};self.access=[];self.views=[];self.images=[];self.tex=[]
        self.data={'asset':{'version':'2.0','generator':'TFU · 2024 scenery pipeline',
            'extensions':{'ASOBO_normal_map_convention':{'tangent_space_convention':'DirectX'}}},
            'extensionsUsed':['ASOBO_normal_map_convention'],
            'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':name,'mesh':0}],
            'meshes':[{'name':name,'primitives':self.prims}],
            'accessors':self.access,'bufferViews':self.views}
        self.tris=self.nvs=0
    def material(self,key):
        if key in self.mats:return self.mats[key][0]
        col,met,rough,*emit=PALETTE[key]
        rgba=colour(col)+[1.]
        spec={'baseColorFactor':rgba,'metallicFactor':met,'roughnessFactor':rough}
        mat={'name':'TFU_'+key,'pbrMetallicRoughness':spec}
        if key in ('roof','roofCool','pearl','skylight'):mat['doubleSided']=True
        if emit and emit[0]>1:mat['emissiveFactor']=rgba[:3]
        i=len(self.mats)
        self.mats[key]=(i,mat)
        return i
    def buf(self,a,index=False,position=False):
        a=np.ascontiguousarray(a)
        nd=a.shape[-1] if len(a.shape)>1 else 1
        n=len(self.views);i=len(self.access)
        self.bits.extend(b'\0'*(-len(self.bits)%4))
        self.views.append(dict(buffer=0,byteOffset=len(self.bits),byteLength=a.nbytes,target=34963 if index else 34962))
        self.bits.extend(a.tobytes())
        t=5126 if not index else (5123 if a.itemsize==2 else 5125)
        acc=dict(bufferView=n,byteOffset=0,componentType=t,count=a.shape[0],type='VEC'+str(nd) if nd>1 else 'SCALAR')
        if position:acc.update(min=a.min(axis=0).astype(float).tolist(),max=a.max(axis=0).astype(float).tolist())
        self.access.append(acc)
        return i
    def send(self,key,v,f,normals,uv=None,colors=None):
        if not len(f):return
        if len(v)>65530:
            for chunk in np.array_split(f,max(2,math.ceil(len(v)/42900))):
                if len(chunk)==0:continue
                idx,rev=np.unique(chunk.ravel(),return_inverse=True)
                self.send(key,v[idx],rev.reshape(-1,3),normals[idx],None if uv is None else uv[idx],None if colors is None else colors[idx])
            return
        self.tris+=len(f);self.nvs+=len(v)
        nn=y_up(normals)
        nn[np.linalg.norm(nn,axis=1)<.01]=[0,1.,0]
        attr={'POSITION':self.buf(y_up(v),position=True),'NORMAL':self.buf(nn)}
        if uv is not None:
            attr['TEXCOORD_0']=self.buf(uv.astype('<f4'))
            if key in ('shell','skin'):
                attr['TANGENT']=self.buf(tangents(y_up(v),f,nn,uv))
        if colors is not None:attr['COLOR_0']=self.buf(colors.astype('<f4'))
        self.prims.append(dict(attributes=attr,indices=self.buf(f.astype('<u2').ravel(),True),material=self.material(key),mode=4))
    def write(self,path):
        if not self.prims:raise ValueError(self.name+' empty')
        path.mkdir(parents=True,exist_ok=True)
        self.data['buffers']=[dict(uri=self.name+'.bin',byteLength=len(self.bits))]
        self.data['materials']=[a[1] for a in self.mats.values()]
        if self.tex:self.data.update(textures=self.tex,images=self.images)
        (path/(self.name+'.bin')).write_bytes(self.bits)
        (path/(self.name+'.gltf')).write_text(json.dumps(self.data,separators=(',',':'),allow_nan=False),'utf8')
        return self.nvs,self.tris
def pilot():
    src=project(WORK/'fsprobe','tianfu-sample-zutf')
    scene=Element('FSData',version='9.0')
    for k in [-1,1]:
        key='TFU_Canopy_'+('West' if k<0 else 'East')
        model=Model(key)
        p=src/'ZUTF_ModelLib'/key
        for coll,n,sm,slots,v,f,m,uv in read_meshes():
            if coll.startswith('01 ' if k<0 else '02 ') and '/01 ' in coll and sm:
                nm=smooth_normals(v,f)
                for j,mat in enumerate(slots):
                    idx,rev=np.unique(f[m==j].ravel(),return_inverse=True)
                    model.send(mat,v[idx]-[k*380.,0,0],rev.reshape(-1,3),nm[idx],v[idx,:2]/8.)
        print(key,model.write(p))
        model_info(p,key,[])
        place(scene,key,k*380.,0)
    xml(scene,src/'Scene'/('tfu-placement.xml'))
if __name__=='__main__':pilot()
