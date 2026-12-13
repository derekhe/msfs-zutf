"""Drape apron markings onto simulator terrain using the SDK's ProjectedMesh.
Keep flat geometry out of the terminal model, especially where it meets the terrain.
"""
from collections import defaultdict
from materials import *
from georef import LIBRARY_HEADING
from xml.etree import ElementTree as ET
SIZE=220.
class Flat(SceneryModel):
    def material(self,key):
        if key in self.mats:return self.mats[key][0]
        mat=dict(name='TFU_ground_'+key,pbrMetallicRoughness={'baseColorTexture':self.picture(key),'metallicFactor':0.,'roughnessFactor':.84})
        if key=='cover':
            mat.update(alphaMode='MASK',alphaCutoff=.473)
            mat['pbrMetallicRoughness'].update(metallicFactor=.24,roughnessFactor=.51)
        if key=='tyres':
            mat['alphaMode']='BLEND'
            mat['pbrMetallicRoughness']['baseColorFactor']=[1.,1.,1.,.413]
        index=len(self.mats);self.mats[key]=index,mat
        return index
def export(src):
    path=src/'Scene/zutf-airport.xml'
    airport=ET.parse(path)
    apt=airport.find('Airport')
    buckets=defaultdict(lambda:defaultdict(list))
    for coll,name,sm,slots,v,f,ids,uv in read_meshes():
        if not coll.startswith(('05  站坪与环境/06 ','05  站坪与环境/07 ')):continue
        kind=coll.split('/')[1][:2]
        # Ground decals can have neither height nor vertical surfaces. The
        # architectural model may use slabs or boxes, so keep only the top.
        nz=face_normals(v,f)[:,2]
        z=v[f,2].mean(axis=1)
        valid=(abs(nz)>.00001)&(z>-.079)
        if '灯箱' in name or '号码' in name or '停机横线' in name:valid&=(nz>0)
        for mat_idx,m in enumerate(slots):
            ff=f[valid&(ids==mat_idx)].copy()
            if not len(ff):continue
            if kind=='06' and m=='apron':continue
            base=m in ('bayTar','asphalt2')
            level=0 if base else 1 if m=='tyres' else 4 if uv is not None else 2 if m in ('slot','joint') else 3
            if name.startswith('原生廊桥轮位'):level=4
            cls='APRON' if base else 'MARKING_TEXT' if level==4 else 'MARKING'
            tri=face_normals(v,ff)[:,2]
            ff[tri<0]=ff[tri<0,::-1]
            index=np.floor(v[ff,:2].mean(axis=1)/SIZE).astype(int)
            for i,j in np.unique(index,axis=0):
                rows=ff[(index[:,0]==i)&(index[:,1]==j)]
                idx,r=np.unique(rows.ravel(),return_inverse=True)
                coords=v[idx].copy();coords-=np.array([(i+.5)*SIZE,(j+.5)*SIZE,0.]);coords[:,2]=0
                if uv is not None:
                    tex=m;u=uv[idx].copy();u[:,1]=1.-u[:,1]
                else:
                    tex='atlas';u=np.tile(np.array(uv_lookup(m),np.float32),(len(idx),1))
                buckets[(level,i,j,cls)][tex].append((coords,r.reshape(-1,3),u))
    def code(q):return ('W'if q<0 else 'E')+str(abs(q)).zfill(2)
    total=0
    for (lev,i,j,cls),batch in sorted(buckets.items()):
        key='TFU_Paint_'+str(lev)+'_'+code(i)+'_'+code(j)
        output=src/'ZUTF_ModelLib'/key
        model=Flat(key+'_LOD00')
        for tex,pieces in batch.items():
            vv,ff,uu=zip(*pieces)
            offsets=np.cumsum([0]+[len(x)for x in vv[:-1]])
            coords=np.vstack(vv)
            faces=np.vstack([f+shift for f,shift in zip(ff,offsets)])
            normals=np.zeros_like(coords);normals[:,2]=1.
            model.send(tex,coords,faces,normals,np.vstack(uu))
        total+=model.write(output)[1]
        model_info(output,key,[0])
        el=sub(apt,'ProjectedMesh',priority=str(lev),drawOrder=cls,surface='ASPHALT' if lev==0 else 'PAINT',groundMerging='FALSE')
        place(el,key,(i+.5)*SIZE,(j+.5)*SIZE)
    xml(airport.getroot(),path)
    print('Ground projections:',len(buckets),'tiles',total,'triangles')
if __name__=='__main__':export(PROJECT/'PackageSources')
