"""Package the local digital docking display as one native SimObject family.
The solid pole and fascia are batched with the terminal. Only the LEDs are dynamic.
"""
from sdk import *
import sys,shutil,subprocess
sys.path.insert(0,str(ROOT/'src'))
import modelkit as kit
import dock_display as panel
from dockmodule import compile_wasm
from airside import angle
ID='TFU_StandDisplay'
SUBDIR=r'SimObjects\Landmarks\TFU_StandDisplay'
GROUP=('ZUTF-Docking','SimObject',SUBDIR,SUBDIR)
def light_geometry():
    M=kit.Model()
    conditions={}
    def emit(node,code,value):
        conditions[node]=code
        M.group('LED',node)
        return True
    panel.layout(M,emit)
    data=Model(ID+'_LOD00')
    data.data['nodes']=nodes=[]
    data.data['meshes']=meshes=[]
    data.data['scenes'][0]['nodes']=[]
    for i,m in enumerate(M.meshes.values()):
        v=np.concatenate(m.verts);f=np.concatenate(m.tris);idx=np.concatenate(m.mids)
        data.prims=[]
        nodes.append(dict(name=m.name,mesh=len(meshes)))
        data.data['scenes'][0]['nodes'].append(i)
        meshes.append(dict(name=m.name+'_light',primitives=data.prims))
        for key,slot in m.slots.items():
            tri=f[idx==slot]
            ids,rev=np.unique(tri.ravel(),return_inverse=True)
            faces=rev.reshape(-1,3)
            data.send(key,v[ids],faces,smooth_normals(v[ids],faces),np.zeros((len(ids),2)))
    assert set(conditions)==set(n['name'] for n in nodes)
    for j,mat in data.mats.values():
        mat['doubleSided']=True
        mat['pbrMetallicRoughness']['roughnessFactor']=.5
    return data,conditions
def model_xml(name,token,conditions):
    root=Element('ModelInfo',version='1.1',guid=guid(name))
    levels=sub(root,'LODS')
    sub(levels,'LOD',minSize='2.0',ModelFile=ID+'_LOD00.gltf')
    sub(levels,'LOD',minSize='0',ModelFile=ID+'_LOD01.gltf')
    components=sub(root,'Behaviors')
    for node,formula in conditions.items():
        comp=sub(components,'Component',ID='TFU_'+node,Node=node)
        vis=sub(comp,'Visibility',Once='False')
        sub(sub(vis,'Parameter'),'Code').text=f'(L:TFU_DGS_ID, Number) {token} == '+formula+' and'
    return root

def export(src,stands):
    fs=src/'Scene/zutf-airport.xml'
    doc=ET.parse(fs)
    apt=doc.find('Airport')
    out=src/SUBDIR;out.mkdir(exist_ok=True,parents=True)
    cfg=[]
    high,conditions=light_geometry()
    low=Model(ID+'_LOD01')
    low.send('slot',np.array([[.25,-.2,6.5],[.25,.2,6.5],[.25,0,6.6]]),np.array([[0,1,2]]),
             np.array([[1.,0.,0.]]*3),np.zeros((3,2)))
    for key,stand in stands.items():
        if stand['kind']!='gate':continue
        coord=panel.anchor(stand)
        obj=sub(apt,'VDGS',gateName='GATE',parkingNumber=str(stand['number']),suffix=stand['suffix'])
        so=sub(obj,'SceneryObject',**pos(*coord,hdg=(angle(stand['axis'])+90.)%360.))
        title=ID+'_'+key
        sub(so,'SimObject',containerTitle=title,scale='1.000000')
        variant='G'+key
        folder=out/('model.'+variant)
        folder.mkdir(exist_ok=True,parents=True)
        cfg.append(f'[fltsim.{len(cfg)}]\ntitle={title}\nmodel={variant}\ntexture=\n')
        (folder/'model.cfg').write_text('[models]\nnormal='+title+'.xml\n','ascii')
        xml(model_xml(title,panel.token(key),conditions),folder/(title+'.xml'))
        high.write(folder);low.write(folder)
    cfg+=['[General]\ncategory=StaticObject\nDistanceToNotAnimate=350\n\n[Surface]\nIgnoreObjectsCollision=1\n']
    (out/'sim.cfg').write_text('\n'.join(cfg),'ascii')
    sub(apt,'WasmModule',name=r'scenery\tianfu\zutf\Wasm\TianfuDock.wasm')
    xml(doc.getroot(),fs)
    print('Dock displays',len(cfg)-1,'visibility channels',len(conditions),'LED triangles',high.tris)
    wasm=compile_wasm(src)
    dest=src/'Scene/Wasm';dest.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(wasm,dest/wasm.name)
    subprocess.run(['node',str(ROOT/'src/msfs/wasm/test.cjs')],check=True)
