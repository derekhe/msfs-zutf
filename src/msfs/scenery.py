"""Game scene partition, model LODs and shared material batches. Model axes are local metres."""
from materials import *
from facility import llattrs
from collections import defaultdict,Counter
import fast_simplification as decimator
from dataclasses import dataclass
import shapely as sh
from shapely.geometry import Polygon
import time,sys
import plan
CELL=182.
DATUM=441.
GEO='TFU_'
LOD={'wing':[142,67,28,7,2,0],'tile':[118,49,13,3.8,0],'tower':[93,32,9,2,0],'annex':[69,19,5,0]}
@dataclass
class Part:
    tag:str
    mat:str
    v:np.ndarray
    f:np.ndarray
    sm:bool
    n:np.ndarray | None
    uv:np.ndarray | None
    a:np.ndarray
    def subset(self,take):
        f=self.f[take]
        if not len(f):return
        j,i=np.unique(f.ravel(),return_inverse=True)
        return Part(self.tag,self.mat,self.v[j],i.reshape(-1,3),self.sm,self.n[j] if self.n is not None else None,
            self.uv[j] if self.uv is not None else None,self.a[take])
    def reduce(self,target,preserve=False):
        if len(self.f)<target*1.1:return self
        v,f=decimator.simplify(self.v,self.f,target_count=int(target),agg=7.,preserve_border=preserve)
        if len(f)==0:return
        if not np.all(np.isfinite(v)):return self
        v=v.astype(np.float32);f=f.astype(np.int32)
        return Part(self.tag,self.mat,v,f,self.sm,smooth_normals(v,f) if self.sm else None,None,
             np.linalg.norm(face_normals(v,f),axis=1)*.5)
def code(i):return ('M' if i<0 else 'P')+str(abs(i)).zfill(2)
def tile(x,y):
    return int(np.floor(x/CELL)),int(np.floor(y/CELL))
def tie_panels(F,ids,areas):
    # A grid or beam face is emitted as two consecutive triangles, sometimes
    # with reversed winding in T1. Give both a common visibility score and
    # attach both to the same cell, even where an expansion joint crosses it.
    a,b=F[:-1],F[1:]
    share=((a[:,0]==b[:,0])&(a[:,2]==b[:,1]))|((a[:,2]==b[:,2])&(a[:,0]==b[:,1]))
    i=np.flatnonzero(share&(ids[1:]==ids[:-1]))
    i=i[np.diff(i,prepend=-2)>1]
    areas[i]=areas[i+1]=(areas[i]+areas[i+1])*.5
    return i
def priority(tag,name,mat):
    if tag in ('01.01','02.01') and ('高侧窗' in name or '扭面玻璃' in name) and mat!='skylight':return 'clerestory'
    if tag in ('01.01','02.01'):return 'trim'
    if tag in ('01.08','02.08'):return 'bridge'
    if tag[:2] in ('01','02'):
        if tag[3:] in ['03','04']:return 'skin'
        if tag[3:]=='02' and mat=='soffit':return 'soffit'
        if tag[3:] in ['02','09']:return 'detail'
        return 'indoor'
    if tag=='05.01':return 'service'
    if tag=='06.01':return 'tower'
    if tag=='06.02':return 'annex'
    if tag=='04.03':return 'street'
    if tag=='04.04':return 'garden'
    return 'building'
def wall_proxies(cells):
    """Simplify the actual exterior curve. Keep shared seams fixed across mixed LODs."""
    line=sh.orient_polygons(plan.building).exterior
    path=plan.samples(np.asarray(line.coords),3.)
    normal=-plan.normal(plan.tangents(path,True))
    height=np.maximum(15.7,plan.ceiling(*path.T)+.32)
    front=(abs(path[:,1])<199)&(path[:,0]<255)
    height[front]=np.minimum(height[front],np.interp(path[front,1],plan.vv,plan.profiles(plan.vv)[1][:,1])-1.18)
    normal[front]*=.96
    at={(round(c.origin[0]/CELL-.5),round(c.origin[1]/CELL-.5)):c for c in cells.values() if c.kind=='tile'}
    for k in (-1,1):
        coords=plan.site(k,path)
        tile_id=np.floor((coords[:-1]+coords[1:])*.5/CELL).astype(int)
        sections=np.split(np.arange(len(path)-1),np.nonzero(np.any(tile_id[1:]!=tile_id[:-1],axis=1))[0]+1)
        for run in sections:
            cell=at[tuple(tile_id[run[0]])]
            seq=np.r_[run,run[-1]+1]
            # Pins include height and plan discontinuities, including the head of the pier.
            c=coords[seq];h=height[seq]
            for level,tol in [(2,.22),(3,.71),(4,1.7)]:
                def simplify(a,b):
                    if b<=a+1:return [a]
                    f=np.arange(1,b-a)/(b-a)
                    d=np.linalg.norm(c[a+1:b]-c[a]-f[:,None]*(c[b]-c[a]),axis=1)
                    dz=abs(h[a+1:b]-h[a]-f*(h[b]-h[a]))
                    err=np.maximum(np.maximum(d,dz),np.minimum(f,1-f)*(b-a)*.052)
                    if err.max()<=tol:return [a]
                    j=a+1+np.argmax(err)
                    return simplify(a,j)+simplify(j,b)
                use=seq[simplify(0,len(seq)-1)+[len(seq)-1]]
                H=height[use]
                count=len(use)
                i=np.arange(count-1)
                faces=np.r_[np.c_[i,i+1,i+count+1],np.c_[i,i+count+1,i+count]].astype(np.int32)
                if k<0:faces=faces[:,::-1]
                def row(z):
                    p=path[use]+normal[use]*(np.maximum(0.,np.broadcast_to(z,H.shape)-plan.L2-.26)*.144)[:,None]
                    return plan.xyz(plan.site(k,p),z)
                def band(m,a,b):
                    v=np.vstack([row(a),row(b)]).astype(np.float32)
                    cell.envelope[level].append(Part('skin',m,v,faces,False,None,None,np.linalg.norm(face_normals(v,faces),axis=1)*.5))
                band('base',-1.,5.32)
                if level<=3:band('pearl',5.32,5.99)
                band('facade',5.99 if level<=3 else 5.32,H)
                band('aluminium',H,H+2.56)
                # A thin continuous warm spandrel retains the level line
                # after the individual indoor and soffit lamps have gone.
                if level<=3:
                    f=normal[use].copy()
                    f[:,0]*=k
                    f=f@np.array([[plan.C,-k*plan.S],[k*plan.S,plan.C]])
                    a=np.r_[row(6.24),row(6.24+(.216 if level==2 else .443))]
                    a[:,:2]+=np.tile(f,(2,1))*.146
                    cell.envelope[level].append(Part('skin','storyLight',a.astype(np.float32),faces,False,None,None,
                        np.linalg.norm(face_normals(a,faces),axis=1)*.5))

def roof_glow(origin,level):
    """Retain the light channels after subpixel fascia geometry is culled."""
    from roof import roofpatch
    k=-1 if origin[0]<0 else 1
    pieces=[]
    def ribbon(path,m,face):
        top=path+face*.5
        low=path-face*.5
        left=np.vstack((top,low))
        v=plan.xyz(plan.site(k,left[:,:2]),left[:,2]).astype(np.float32)
        n=len(path)
        i=np.arange(n-1)
        f=np.r_[np.c_[i,i+1,n+i+1],np.c_[i,n+i+1,n+i]].astype(np.int32)
        if k<0:f=f[:,::-1]
        pieces.append(Part('rim',m,v,f,False,None,None,np.linalg.norm(face_normals(v,f),axis=1)*.5))
    step=(0.,5.2,8.1,16.,29.)[level]
    w=(0.,.377,.627,1.13,1.85)[level]
    for j in (1,3,5):
        if j==5 and level>=3:continue
        for sign in (-1,1):
            v=np.linspace(sign*16.,sign*163.,int(147./step)+2)
            q=roofpatch(j,v,.93 if j==1 else .07)
            q[:,2]+=.217+.094*level
            ribbon(q,'glowIce',np.array([w,0.,-.23*w if j>1 else .23*w]))
    if level>=2:
        x=roofpatch(0,np.linspace(-plan.V,plan.V,int(2*plan.V/step)+1),0.)
        ribbon(x+[-.311,0,-.41],'glowIce',np.array([.043,0.,.71*w]))
        # Preserve the tapered airside profile as seen by a pilot on final.
        for line in (plan.north,plan.south):
            pts=plan.samples(line,step)
            rim=plan.xyz(pts,plan.edgez(*pts.T)-1.995)
            ribbon(rim,'glowIce',np.array([0.,0.,.55*w]))
    return pieces

class Cell:
    def __init__(self,key,xy,kind):
        self.key=key;self.kind=kind;self.origin=np.array([*xy,0],np.float32)
        self.parts=[]
        self.envelope=defaultdict(list)
        self.lights=[]
    def add(self,batch):self.parts.append(batch)
    def prepare(self,level):
        n=len(LOD[self.kind]);end=level==n-1
        if self.kind=='wing':
            if end:return self.distant_shell()
            groups=[]
            for p in self.parts:
                ratio=[1.,.32,.088,.028,.009][level]
                if level==0:groups.append(p);continue
                if p.tag=='clerestory':
                    # A top cap represents each physical glazing bar at mid distance.
                    # Both faces render using the common double-sided metal material.
                    if p.mat!='glowIce' and level<=2 and (level==1 or p.mat=='white'):
                        keep=face_normals(p.v,p.f)[:,2]>0.12*p.a
                        q=p.subset(keep)
                        if q:groups.append(q)
                    continue
                if level>=3 and p.a.sum()<550.:continue
                reduced=p.reduce(max(10,round(len(p.f)*ratio)),level==1)
                if reduced:groups.append(reduced)
            if level:groups.extend(roof_glow(self.origin,level))
            return groups
        if not level:return self.parts
        if self.kind=='annex' and level>1:level+=1
        groups=[]
        for p in self.parts:
            tag,m=p.tag,p.mat
            if level>=2 and tag=='skin' and m in ('facade','base','serviceGlass','clear'):continue
            if p.uv is not None:
                if level==1 and (tag in ('skin','bridge','building','tower') or m.startswith('display_') or m=='canopy'):
                    if (q:=p.subset(p.a>.27)):groups.append(q)
                continue
            if end and tag in ('service','detail','indoor','soffit','trim'):continue
            if tag=='indoor' and level>1 or tag=='detail' and level>2:continue
            # Values in m². Narrow, high contrast strips remain longer than normal trims.
            a={ 'tower':(.013,.117,.96,2.7),'annex':(.2,1.,3.1,7.),'soffit':(.26,1.2,4.8,16.),
                'skin':(.086,.42,1.64,11.),'service':(.18,.83,2.,25.),'building':(.145,1.1,4.,15.5),
                'bridge':(.122,.64,3.1,12.),'trim':(.165,.81,2.6,7.),'detail':(.62,2.4,9.,26.),
                'garden':(.265,1.73,6.1,27.),'street':(.41,2.1,7.,25.),'indoor':(.8,5.,10.,25.)}[tag][level-1]
            if m in LAMPS and level<3 and tag not in ('detail','indoor','street'):a*=.29
            if m in GLAZING and level<=2:a*=.32
            if level==1 and tag=='skin' and m in GLAZING+('base',):a=0.
            if level>=2 and tag=='soffit':continue
            q=p.subset(p.a>=a)
            if q is not None:groups.append(q)
        cap=[0,34600,6400,1150,165][level]
        if self.kind=='tower':cap*=2
        # Per-cell budget applied to the area-visible triangles; no change to visible signs.
        total=sum(len(g.f) for g in groups)
        if total>cap:
            def importance(g):
                if g.tag=='skin' and g.mat in GLAZING+('base',):return g.a+100000.
                if g.tag=='trim' and g.mat in ('glowIce','white','zincDark'):return g.a*1.88
                if g.tag=='bridge' and (g.uv is not None or g.mat in GLAZING):return g.a*3.
                if g.uv is not None and g.mat.startswith(('display_','signs')):return g.a*3.6
                return g.a*(1.84 if g.mat in GLAZING else .72 if g.tag=='indoor' else 1.)
            scores=[importance(g) for g in groups]
            bottom=np.partition(np.concatenate(scores),total-cap)[total-cap]
            kept=[]
            for g,a in zip(groups,scores):
                if (q:=g.subset(a>=bottom)):kept.append(q)
            groups=kept
        if self.kind=='tile' and end:
            # Retain distant walls for the fixed bridges and central city, the main hall
            # is a dedicated silhouette attached to the last wing LOD.
            groups=[g for g in groups if g.tag in ('garden','building','street','bridge')]
        groups+=self.envelope[level]
        return groups
    def distant_shell(self):
        # An unbroken outline with very few vertices, for long final views.
        k=-1 if self.origin[0]<0 else 1
        footprint=plan.rim.simplify(8.3,preserve_topology=True)
        p=plan.site(k,np.array(footprint.exterior.coords)[:-1])
        size=len(p)
        xy=plan.local(k,p)
        h=plan.edgez(xy[:,0],xy[:,1])
        h+=16.*np.clip((370.-xy[:,0])/129.,0.,1.)*np.clip((325.-abs(xy[:,1]))/110.,0.,1.)
        v=np.vstack([plan.xyz(p,h),plan.xyz(p,-2.)]).astype(np.float32)
        tri=sh.get_coordinates(sh.constrained_delaunay_triangles(Polygon(p))).reshape(-1,4,2)[:,:3]
        i=np.argmin(np.sum((tri[:,:,None,:]-p)**2,axis=-1),axis=2)
        i[face_normals(v,i)[:,2]<0]=i[face_normals(v,i)[:,2]<0,::-1]
        j=np.arange(size);u=(j+1)%size
        f=np.concatenate([np.c_[j,u,j+size],np.c_[u,u+size,j+size]])
        def part(m,t):
            return Part('wing',m,v,t,True,np.tile(np.array([0,0,1],np.float32),(len(v),1)),None,np.ones(len(t)))
        return [part('roofCool',i),part('slate',f)]
    def bake(self,path,scene):
        key=self.key
        lib=path/key
        # Keep a monotone ladder; avoid duplicate LODs for very small objects.
        stack=[]
        for level,limit in enumerate(LOD[self.kind]):
            groups=self.prepare(level)
            nf=sum(len(p.f)for p in groups)
            if not nf:continue
            if stack and nf>=stack[-1][1]*.94 and limit>0:continue
            if stack and nf>=stack[-1][1] and limit==0:continue
            stack.append([level,nf,limit,groups])
        if not stack:return []
        # For secondary props the base mesh may be tiny. Use an actual low-cost
        # final mesh so distant cells do not consume a full LOD0.
        stack[-1][2]=0
        sizes=[a[2]for a in stack]
        records=[]
        for k,(level,nf,limit,groups) in enumerate(stack):
            model=SceneryModel(key+f'_LOD{k:02d}')
            pack(model,groups,self.origin,level,self.kind)
            if k<3:
                for j,(point,target,color,power,spread) in enumerate(self.lights):
                    model.attach_light('TFU_SP'+str(j),point-self.origin,target-self.origin,color,power,spread)
            nv,nt=model.write(lib)
            records.append((key,k,limit,nv,nt,len(model.prims),len(model.bits),len(model.data['nodes'])-1))
        model_info(lib,key,sizes)
        agl=self.kind in ('tower','annex')
        place(scene,key,*self.origin[:2],alt=0 if agl else DATUM,agl=agl)
        return records

def pack(model,parts,origin,level,kind):
    groups=defaultdict(list)
    for piece in parts:
        m=piece.mat
        key=layout(m,level,kind=='wing')
        v,f,uv=piece.v,piece.f,piece.uv
        if piece.sm:
            nor=piece.n
        else:
            # Keep true hard corners with shared vertices on coplanar triangles.
            norm=unit(face_normals(v,f))
            val=(np.rint(norm*154).astype(np.int64)+155)
            ids=(val[:,0]*311+val[:,1])*311+val[:,2]
            marks=f.astype(np.int64)*30100000+ids[:,None]
            _,loc,remap=np.unique(marks.ravel(),return_index=True,return_inverse=True)
            idx=f.ravel()[loc]
            v=v[idx]
            f=remap.reshape(-1,3)
            nor=norm[loc//3]
            if uv is not None:uv=uv[idx]
        # During LOD reduction the simplifier drops custom UVs. Restore the
        # radial 300 mm seam pitch on the curved shoulders from the local arcs.
        if key=='shell' and m=='arcRoof' and uv is None:
            k=1 if origin[0]>0 else -1
            xy=plan.local(k,v[:,:2])
            arc=sh.LineString(plan.north if np.mean(xy[:,1])>0. else plan.south[::-1])
            samples=sh.points(xy)
            uv=np.c_[sh.line_locate_point(arc,samples),sh.distance(arc,samples)]/4.2
        if uv is not None and not (m=='arcRoof' and key=='atlas'):
            uv=uv.copy();uv[:,1]=1.-uv[:,1]
        elif key in ('skin','shell','paving','sedum','tarmac','granite'):
            scale=3.74 if key=='granite' else 2.8 if key=='tarmac' else 4.28 if key=='sedum' else 6. if key=='paving' else 4.2
            uv=v[:,:2].copy()
            if key=='paving':
                x=np.abs(nor[:,2])<.41
                uv[x,0]=np.where(abs(nor[x,0])>.66,v[x,1],v[x,0])
                uv[x,1]=v[x,2]
            uv/=scale
            uv-=np.floor(origin[:2]/scale)
        else:uv=np.tile(np.array(uv_lookup(m),np.float32),(len(v),1))
        groups[key].append((v-origin,f,nor,uv))
    for key,arrays in groups.items():
        v,f,n,u=zip(*arrays)
        offsets=np.cumsum([0]+[len(x)for x in v[:-1]])
        F=np.concatenate([tri+d for tri,d in zip(f,offsets)])
        model.send(key,np.concatenate(v),F,np.concatenate(n),np.concatenate(u))
def distribute(meshes):
    cells={}
    def cell(key,c,kind='tile'):
        if key not in cells:cells[key]=Cell(key,c,kind)
        return cells[key]
    for coll,name,sm,slots,v,F,ids,uv in meshes:
        spl=coll.split('/')
        kind=spl[0][:2];num=spl[1][:2] if len(spl)>1 else '--'
        tag=kind+'.'+num
        if kind=='05' and (num!='01' or '地服' not in name):continue
        if '活动段' in name or '静态摆渡示例' in name or tag in ('03.02','06.03'):continue
        if np.max(v[:,2])<.045:continue
        if kind=='05': # Vehicle equipment and light masts only. Native field paints the ground.
            keep=v[F,2].max(axis=1)>.03
            F=F[keep];ids=ids[keep]
        if not len(F):continue
        areas=np.linalg.norm(face_normals(v,F),axis=1)*.5
        valid=(areas>1.0e-5)&(v[F,2].max(axis=1)>-.037)
        if not np.any(valid):continue
        F=F[valid];ids=ids[valid];areas=areas[valid]
        norms=smooth_normals(v,F) if sm else None
        single=None
        together=tie_panels(F,ids,areas)
        if tag in ('01.01','02.01') and (sm or '高侧窗' in name or '扭面玻璃' in name):
            single=cell('TFU_Wing'+kind[-1],[-370 if kind=='01' else 370,0],'wing')
        elif tag=='06.01':
            north='北塔' in name
            single=cell('TFU_Tower'+('2' if north else '1'),[173.3,1493.5]if north else [-211.3,-1251.],'tower')
        elif tag=='06.02':
            ctr=np.mean([v.min(axis=0),v.max(axis=0)],axis=0)[:2]
            single=cell('TFU_Aux'+str(abs(round(ctr[0])))+code(round(ctr[1])),ctr,'annex')
        if single:
            batches=ids.astype(np.int64)
        else:
            ij=np.floor(v[F,:2].mean(axis=1)/CELL).astype(np.int64)+64
            ij[together+1]=ij[together]
            batches=(ij[:,0]*128+ij[:,1])*128+ids
        ix=np.argsort(batches,kind='stable');q=batches[ix]
        for part in np.split(ix,np.flatnonzero(q[1:]!=q[:-1])+1):
            g=int(batches[part[0]])
            m=slots[g%128]
            group=priority(tag,name,m)
            if single:target=single
            else:
                i=g//16384-64;j=g//128%128-64
                target=cell('TFU_'+code(i)+'_'+code(j),[(i+.5)*CELL,(j+.5)*CELL])
            k,r=np.unique(F[part].ravel(),return_inverse=True)
            target.add(Part(group,m,v[k],r.reshape(-1,3),sm,norms[k] if sm else None,uv[k] if uv is not None else None,areas[part]))
    wall_proxies(cells)
    return cells

def lamps(cells):
    data=json.loads((WORK/'scene.json').read_text('utf8'))['lights']
    for key,p,t,e,size,color,width in data:
        if '远机坪' in key:continue  # instanced AGL below
        apron='近机位' in key
        if not apron and not any(x in key for x in ('夜景','连廊')):continue
        if p[2]<1.:continue
        cell=min((q for q in cells.values()if q.kind==('annex' if '货站' in key else 'tile')),key=lambda q:np.linalg.norm(q.origin[:2]-p[:2]))
        strength=128. if '近机位侧照' in key else 263. if apron else 32. if '道灯' in key else 45. if '北斗' in key else 65.
        cell.lights.append((np.array(p),np.array(t),color,strength,103. if apron else 108.))

def remote_lights(src,scene):
    # Reuse a single local model instead of baking every tower into the ground
    # mesh. Every copy follows its own terrain elevation at the mast base.
    from floodlight import tower,layout,H
    key='TFU_FloodMast'
    limits=[51,17,5,0]
    out=src/'ZUTF_ModelLib'/key
    for j,size in enumerate(limits):
        mesh=plan.Model()
        tower(mesh,j)
        parts=[]
        for m in mesh.meshes.values():
            v=np.concatenate(m.verts);f=np.concatenate(m.tris);ids=np.concatenate(m.mids)
            a=np.linalg.norm(face_normals(v,f),axis=1)*.5
            p=Part('annex','',v,f,False,None,None,a)
            for name,i in m.slots.items():
                b=p.subset(ids==i);b.mat=name;parts.append(b)
        model=SceneryModel(key+f'_LOD{j:02d}')
        pack(model,parts,np.zeros(3),j,'annex')
        for t in (-1,1):
            model.attach_light('TFU_area'+str(t),np.array([t*1.913,0,H-.695]),
                    np.array([t*24.,0,0]),(1.,.789,.617),158.,119.)
        nv,nf=model.write(out)
        yield key,j,size,nv,nf,len(model.prims),len(model.bits),2
    model_info(out,key,limits)
    for x,y in layout():place(scene,key,x,y,agl=True)

def terrain(scene):
    # A local datum under the joined terminal meshes. The rest of the airport
    # retains the simulator terrain; runway longitudinal profiles are independent.
    zones=[([(-843,-684),(-840,703),(-590,842),(-299,856),(-204,1072),(204,1072),
             (299,856),(590,842),(840,703),(843,-684),(614,-805),(-614,-805)],DATUM,143.)]
    for n,(points,alt,blur) in enumerate(zones):
        poly=sub(scene,'Polygon',altitude=f'{alt:.6f}')
        for name,id_,kind,val in [
            ('UniqueGUID','359C73E8-06BE-4FB2-ABCB-EC942F7761D0','GUID',guid('apron'+str(n))),
            ('FlattenMode','065E9D4D-6984-4D2A-91FD-3C33C4F53B22','UINT8','0'),
            ('FlattenFalloff','5548FDB5-2267-4328-8E6F-FD0A45ADEC8F','FLOAT32',str(blur)),
            ('ExcludeDetectedBuildings','5C1A2387-1F07-47DF-A569-962CF6258E55','UINT8','1'),
            ('ExcludeOSMBuildings','F3C2635D-9F2F-458F-8663-90B3837BED09','UINT8','1'),
            ('ExcludeMSBuildings','F78A3074-8AD5-4B8B-92C4-C1C948BB7AA5','UINT8','1'),
            ('ExclusionFlags','4CACC252-E6DC-419A-B20C-16EC601DF70E','UINT32','15')]:
            sub(poly,'Attribute',name=name,guid='{'+id_+'}',type=kind,value=val)
        for p in points:sub(poly,'Vertex',**llattrs(p))

def export(src):
    import csv
    scene=Element('FSData',version='9.0')
    terrain(scene)
    textures(src)
    start=time.time()
    cells=distribute(read_meshes())
    lamps(cells)
    print('Partition',len(cells),'cells, lights',sum(len(c.lights) for c in cells.values()),'in',round(time.time()-start,1),'s',flush=True)
    records=[]
    for i,cell in enumerate(cells.values()):
        rec=cell.bake(src/'ZUTF_ModelLib',scene)
        if i%12==0 or cell.kind=='wing':
            print(i,cell.key,'triangles',[x[4]for x in rec],flush=True)
        records.extend(rec)
    records.extend(remote_lights(src,scene))
    xml(scene,src/'Scene/tfu-placement.xml')
    with (ROOT/'docs/msfs_models.csv').open('w',encoding='utf-8',newline='')as f:
        w=csv.writer(f);w.writerow(('model','level','minSize','vertices','triangles','batches','bytes','lights'))
        w.writerows(records)
    print('Full scenery',len(records),'levels',sum(x[4]for x in records if x[1]==0),'triangles at LOD0,',round(sum(x[6]for x in records)/1e6),'MB,',round(time.time()-start,1),'s')
if __name__=='__main__':
    from export import run
    run()
