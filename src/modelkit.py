"""Geometry kernel for the Tianfu study. Build in metres with host Python.
All meshes are plain indexed surfaces. Blender imports only the finished arrays.
"""
from pathlib import Path
from collections import defaultdict
from contextlib import contextmanager
from math import sin,cos,atan2,pi,sqrt,hypot,ceil,radians
import os,json
import numpy as np
from numpy import array as A
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,box as rect
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import Delaunay
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
ASSETS=ROOT/'assets'
WORK.mkdir(exist_ok=True)
Z=np.array([0.,0.,1.])
X=np.array([1.,0.,0.])
Y=np.array([0.,1.,0.])
TAU=2*pi
def unit(a):
    a=np.asarray(a,dtype=float)
    return a/np.maximum(1.e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def normal(a):
    return np.stack([-a[...,1],a[...,0]],axis=-1)
def xyz(a,z):
    a=np.asarray(a)
    return np.concatenate([a[...,:2],np.broadcast_to(z,a.shape[:-1])[...,None]],axis=-1)
def bez(a,b,c,d,n=21):
    t=np.linspace(0,1,n)[:,None]
    return (1-t)**3*A(a)+3*t*(1-t)**2*A(b)+3*(1-t)*t*t*A(c)+t**3*A(d)
def spline(ctrl,step=4,closed=False):
    p=np.asarray(ctrl,dtype=float)
    if closed:p=np.vstack([p,p[0]])
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return CubicSpline(l,p,bc_type='periodic' if closed else 'natural',axis=0)(np.linspace(0,l[-1],max(3,ceil(l[-1]/step)+1)))
def join(*paths):
    return np.concatenate([a if i==0 else a[1:] for i,a in enumerate(paths)],axis=0)
def arc(cx,cy,r,start=0,end=360,n=48,ry=None):
    t=np.deg2rad(np.linspace(start,end,n+1))
    return np.column_stack([cx+r*np.cos(t),cy+(ry if ry is not None else r)*np.sin(t)])
def circle(x,y,r):
    return Point(x,y).buffer(r,quad_segs=16)
def rounded(x,y,l,w,r):
    return rect(x-l/2+r,y-w/2+r,x+l/2-r,y+w/2-r).buffer(r,quad_segs=5)
def polygons(g):
    if g.is_empty:return
    if g.geom_type=='Polygon':
        if g.area>1e-5:yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:yield from polygons(p)
def outlines(g,step=None):
    for p in polygons(g):
        p=sh.orient_polygons(p)
        for ln in [p.exterior,*p.interiors]:
            if step: ln=ln.segmentize(step)
            yield np.asarray(ln.coords)[:,:2]
def samples(path,step=3,off=0,closed=False):
    a=np.asarray(path)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    t=np.linspace(0,d[-1],max(1,round(d[-1]/step))+1)
    if off:t=t[:-1]+off*(t[1]-t[0])
    elif closed:t=t[:-1]
    return np.stack([np.interp(t,d,u) for u in a.T],axis=1)
def tangents(p,closed=False):
    if not closed:return unit(np.gradient(p,axis=0))
    q=np.array(p)
    if np.linalg.norm(q[0]-q[-1])<1.e-3:
        t=tangents(q[:-1],True)
        return np.vstack([t,t[:1]])
    return unit(np.roll(q,-1,axis=0)-np.roll(q,1,axis=0))
def colorcode(hexval):
    return tuple(int(hexval[i:i+2],16)/255 for i in (0,2,4))
class Mesh:
    def __init__(self,coll,name,sm):
        self.coll,self.name,self.smooth=coll,name,sm
        self.n=0
        self.verts=[];self.tris=[];self.mids=[];self.slots={};self.uv=[]
    def push(self,pts,tri,mat,uv=None):
        pts=np.asarray(pts,dtype=np.float32).reshape(-1,3)
        tri=np.asarray(tri,dtype=np.int32).reshape(-1,3)
        if not len(tri):return
        if not np.isfinite(pts).all(): raise ValueError((self.coll,self.name,mat,'invalid coordinates'))
        self.verts.append(pts)
        self.tris.append(tri+self.n)
        self.mids.append(np.full(len(tri),self.slots.setdefault(mat,len(self.slots)),np.uint16))
        if uv is not None:self.uv.append(uv)
        self.n+=len(pts)
class Model:
    def __init__(self):
        self.meshes={}
        self.coll='00';self.part='Geometry'
        self.M=np.eye(3);self.T=np.zeros(3);self.flip=False
        self.labels={};self.signs=[]
        self.cameras={};self.paths=[];self.points={};self.lights=[]
    def group(self,coll,name=''):
        self.coll=coll
        self.part=name or coll.rsplit('/',1)[-1]
    @contextmanager
    def frame(self,at=(0,0,0),angle=0,mirror=1):
        old=self.M,self.T,self.flip
        c,s=cos(angle),sin(angle)
        self.T=self.world(at)
        self.M=self.M@np.array([[c*mirror,-s,0],[s*mirror,c,0],[0,0,1]])
        self.flip=bool(self.flip^(mirror<0))
        yield self
        self.M,self.T,self.flip=old
    def world(self,p):
        return np.asarray(p)@self.M.T+self.T
    def send(self,m,v,f,sm=False,uv=None):
        detail=' · 扇形板' if m=='arcRoof' else ' · 室内景片' if m.startswith('room') else ' · 胎印' if m=='tyres' else ' · 树叶' if m=='canopy' else ' · 标识' if uv is not None else ''
        key=self.coll,self.part,sm,detail
        if key not in self.meshes:self.meshes[key]=Mesh(self.coll,self.part+detail,sm)
        ff=np.asarray(f,dtype=np.int32).reshape(-1,3)
        self.meshes[key].push(self.world(v),ff[:,::-1] if self.flip else ff,m,uv)
    def grid(self,m,P,rev=False,sm=False):
        p=np.asarray(P);r,c=p.shape[:2]
        if min(r,c)<2:return
        a=np.arange(r*c).reshape(r,c)[:-1,:-1].reshape(-1,1)
        f=a+np.array([0,c,c+1,0,c+1,1])
        f=f.reshape(-1,3)
        self.send(m,p,f[:,::-1] if rev else f,sm)
    def strip(self,m,a,b,rev=False,sm=False):
        self.grid(m,np.stack([a,b],axis=1),rev,sm)
    def quads(self,m,points,rev=False):
        v=np.asarray(points).reshape(-1,4,3)
        f=np.arange(len(v))[:,None]*4+np.array([0,1,2,0,2,3])
        self.send(m,v,f[:,::-1] if rev else f)
    def boxes(self,m,pos,dim,ang=0):
        pos=np.asarray(pos).reshape(-1,3)
        if len(pos)==0:return
        dims=np.broadcast_to(dim,pos.shape)
        if np.any(dims<=0):raise ValueError((self.coll,m,'Negative size',dims.min()))
        ang=np.broadcast_to(ang,(len(pos),))[:,None]
        vs=dims[:,None,:]*CUBE[None,:,:]
        x,y=vs[:,:,0].copy(),vs[:,:,1].copy()
        vs[:,:,0]=x*np.cos(ang)-y*np.sin(ang)
        vs[:,:,1]=x*np.sin(ang)+y*np.cos(ang)
        self.send(m,vs+pos[:,None,:],np.arange(len(pos))[:,None]*8+CUBEF)
    def box(self,m,pos,dim,ang=0):
        self.boxes(m,pos,dim,ang)
    def beams(self,m,a,b,w,d=None,ref=None):
        """Rectangular members between points. w runs sideways, d vertically."""
        a,b=np.broadcast_arrays(np.asarray(a).reshape(-1,3),np.asarray(b).reshape(-1,3))
        if len(a)==0:return
        u=unit(b-a)
        v=unit(np.cross(Z if ref is None else ref,u))
        small=np.linalg.norm(v,axis=1)<1e-4
        v[small]=unit(np.cross(Y,u[small]))
        q=np.cross(u,v)
        basis=np.stack([b-a,v*np.asarray(w).reshape(-1,1),q*np.asarray(w if d is None else d).reshape(-1,1)],axis=1)
        self.send(m,CUBE@basis+(b+a)[:,None,:]/2,np.arange(len(a))[:,None]*8+CUBEF)
    def bars(self,m,p,w,d=None):
        self.beams(m,p[:-1],p[1:],w,d)
    def band(self,m,p,w,d=None):
        """Joined roof flashing with shared rings and no internal end faces."""
        p=np.asarray(p,float)
        if len(p)<2:return
        p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1.e-5]]
        if len(p)<2:return
        if len(p)==2:return self.beams(m,p[0],p[1],w,d)
        closed=np.linalg.norm(p[0]-p[-1])<1.e-4
        if closed:p=p[:-1]
        v=unit(np.diff(np.vstack((p,p[0])) if closed else p,axis=0))
        if np.any(abs(v[:,2])>.999):return self.bars(m,p,w,d)
        a,b=(np.roll(v,1,axis=0),v) if closed else (np.vstack((v[0],v)),np.vstack((v,v[-1])))
        u=unit(a+b)
        # Miter measured in the plan so the top profile stays tangent.
        n=unit(np.cross(Z,u))
        width=w*.5/np.clip(np.sum(n*unit(np.cross(Z,b)),axis=1),.55,1.0)
        side=n*width[:,None]
        up=unit(np.cross(u,n))*(d if d else w)*.5
        verts=np.stack([p-side-up,p+side-up,p+side+up,p-side+up],axis=1)
        idx=np.arange(len(p)*4).reshape(-1,4)
        start=np.arange(len(v))
        i=idx[start];j=idx[(start+1)%len(p)]
        a=np.roll(i,-1,axis=1);b=np.roll(j,-1,axis=1)
        tris=np.stack([i,a,b,i,b,j],axis=2).reshape(-1,3)
        if not closed:
            cap=np.array([[0,2,1],[0,3,2]])
            tris=np.concatenate((tris,cap,cap[:,::-1]+4*(len(p)-1)))
        self.send(m,verts,tris)
    def tubes(self,m,a,b,r,n=10,r2=None,caps=True,sm=False):
        a,b=np.broadcast_arrays(np.asarray(a).reshape(-1,3),np.asarray(b).reshape(-1,3))
        if len(a)==0:return
        u=unit(b-a)
        v=unit(np.cross(Z,u))
        small=abs(u[:,2])>.9999
        v[small]=unit(np.cross(Y,u[small]))
        t=np.arange(n)*TAU/n
        k=v[:,None,:]*np.cos(t)[None,:,None]+np.cross(u,v)[:,None,:]*np.sin(t)[None,:,None]
        p=np.concatenate([a[:,None,:]+k*np.asarray(r).reshape(-1,1,1),b[:,None,:]+k*np.asarray(r if r2 is None else r2).reshape(-1,1,1)],axis=1)
        f=CYL_FACES.get((n,caps))
        if f is None:
            q=np.arange(n);s=(q+1)%n
            f=np.column_stack([q,s,n+s,q,n+s,n+q]).ravel()
            if caps:
                q=q[1:-1]
                f=np.r_[f,np.column_stack([q+1,q,q*0,n+q,n+q+1,q*0+n]).ravel()]
            CYL_FACES[n,caps]=f
        self.send(m,p,np.arange(len(a))[:,None]*(2*n)+f,sm)
    def post(self,m,x,y,z0,z1,r,n=12,r2=None):
        self.tubes(m,[x,y,z0],[x,y,z1],r,n,r2)
    def rail(self,m,p,r,n=8):
        self.tubes(m,p[:-1],p[1:],r,n,caps=False,sm=True)
    def wall(self,m,path,z0,z1):
        self.strip(m,xyz(path,z0),xyz(path,z1))
    def poly(self,m,g,z,rev=False):
        if g.is_empty:return
        t=sh.constrained_delaunay_triangles(g)
        if t.is_empty:return
        pts=sh.get_coordinates(t).reshape(-1,4,2)[:,:3]
        d1=pts[:,1]-pts[:,0];d2=pts[:,2]-pts[:,0]
        idx=(d1[:,0]*d2[:,1]<d1[:,1]*d2[:,0])^rev
        pts[idx]=pts[idx,::-1]
        self.send(m,xyz(pts,z),np.arange(pts.shape[0]*3))
    def slab(self,m,g,z,thick=.3,edge=None,below=None):
        self.poly(m,g,z)
        if thick>0:
            self.poly(below or edge or m,g,z-thick,True)
            for p in outlines(g):self.wall(edge or m,p,z-thick,z)
    def ribbon(self,m,path,width,z,offset=0):
        path=np.asarray(path)
        n=normal(tangents(path[:,:2],np.linalg.norm(path[0]-path[-1])<1.e-3))
        self.strip(m,xyz(path[:,:2]+n*(offset-width/2),z),xyz(path[:,:2]+n*(offset+width/2),z))
    def surface(self,m,g,fn,pitch=3,rev=False,sm=True):
        """Densify trimmed domains before height interpolation, keeping boundary edges."""
        if g.is_empty:return
        for shape in polygons(g):
            x0,y0,x1,y1=shape.bounds
            bd=np.vstack(list(outlines(shape,pitch)))
            gx,gy=np.mgrid[x0:x1:pitch,y0:y1:pitch]
            good=sh.contains_xy(shape.buffer(-pitch*.27),gx,gy)
            xy=np.unique(np.vstack([bd,np.stack([gx[good],gy[good]],axis=1)]).round(5),axis=0)
            if len(xy)<3:continue
            tris=Delaunay(xy).simplices
            cent=xy[tris].mean(axis=1)
            tris=tris[sh.contains_xy(shape,cent[:,0],cent[:,1])]
            p=xyz(xy,fn(xy[:,0],xy[:,1]))
            self.send(m,p,tris[:,::-1] if rev else tris,sm)
    def label(self,pos,n,w,h,txt,style='way'):
        v=unit(np.r_[np.asarray(n)[:2],0.])
        right=np.cross(Z,v)*w*.5*(-1 if self.flip else 1)
        up=Z*h*.5
        coords=self.world(A(pos)+np.stack([-right-up,right-up,right+up,-right+up]))
        key=(str(txt),style,round(w/h,2))
        self.labels.setdefault(key,len(self.labels))
        self.signs.append((self.coll,self.part,coords,self.flip,key))
    def artwork(self,pos,n,w,h,key):
        facing=unit(np.r_[np.asarray(n)[:2],0.])
        right=np.cross(Z,facing)*w*.5
        up=Z*h*.5
        p=A(pos)+np.stack([-right-up,right-up,right+up,-right+up])
        tex=[(.002,.002),(.998,.002),(.998,.998),(.002,.998)]
        if self.flip:tex=[tex[i] for i in (1,0,3,2)]
        self.send('display_'+key,p,[0,1,2,0,2,3],uv=tex)
    def camera(self,key,pos,look,lens=38,ortho=None,shift=0,clip=.1,ev=0):
        self.cameras[key]=dict(pos=self.world(pos).tolist(),look=self.world(look).tolist(),lens=lens,ortho=ortho,shift=shift,clip=clip,ev=ev)
    def light(self,key,pos,aim,energy,size,rgb=(1,.83,.66),width=0):
        self.lights.append([key,self.world(pos).tolist(),self.world(aim).tolist(),energy,size,list(rgb),width])
    def export(self):
        from signs import make_atlas
        uvmap=make_atlas(self.labels)
        assert np.allclose(self.M,np.eye(3))
        for coll,name,v,flip,k in self.signs:
            self.group(coll,name)
            m,uv=uvmap[k]
            if k[1] in ('vehicle','cabdoor','cabplate','electric'):
                m='ink_'+m
            self.send(m,v,[0,3,2,0,2,1] if flip else [0,1,2,0,2,3],uv=uv)
        meta=dict(cameras=self.cameras,paths=self.paths,lights=self.lights,points=self.points,meshes=[])
        total=nv=0
        with open(WORK/'geometry.bin','wb') as fp:
            for i,obj in enumerate(self.meshes.values()):
                if not obj.n:continue
                v=np.concatenate(obj.verts);f=np.concatenate(obj.tris);mat=np.concatenate(obj.mids)
                assert f.min()>=0 and f.max()<len(v) and len(mat)==len(f)
                uv=np.concatenate(obj.uv).astype('f') if obj.uv else None
                meta['meshes'].append([obj.coll,obj.name,obj.smooth,list(obj.slots.keys()),len(v),len(f),uv is not None])
                for a in (v,f,mat,uv):
                    if a is not None:a.tofile(fp)
                total+=len(f);nv+=len(v)
        (WORK/'scene.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),encoding='utf8')
        print('Meshes',len(meta['meshes']),'vertices',nv,'triangles',total,'signs',len(self.signs),'unique',len(self.labels))
CUBE=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5
CUBEF=np.array([0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7])
CYL_FACES={}
D=Model()
