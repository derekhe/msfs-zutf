"""Curved standing seam belts over the three airside roof edges.
Distances in the local terminal frame. The drains and upstands are visual
approximations from the aerial documentation, not structural shop drawings.
"""
from plan import *
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache

# Common profile for the north and south sweeps, projected back to each
# individual eave. The triangular end panels are deliberately kept separate.
@lru_cache(None)
def arcpaths(side):
    path=north.copy() if side==1 else south[::-1].copy()
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    xc,yc=CubicSpline(s,path,axis=0),CubicSpline(s,-side*normal(tangents(path)),axis=0)
    s0=np.linspace(0.,s[-1],601)
    q=xc(s0)
    dirs=unit(yc(s0))
    width=PchipInterpolator([0.,90.,162.,273.,392.,486.,553.,629.,682.,738.,804.,s[-1]],
                        [35.,31.,33.,35.,32.,34.,34.,32.,33.,32.5,28.2,37.])(s0)
    # Allow for the actual courtyard corners, not just their bounding boxes.
    freedom=low.difference(openings.buffer(2.642)).difference(capmask.buffer(.63))
    sh.prepare(freedom)
    for _ in range(67):
        probes=q+width[:,None]*dirs
        good=sh.contains_xy(freedom,*probes.T)
        good[:23]=True;good[-26:]=True
        if good.all():break
        width[~good]-=.5
        width=np.minimum(width,gaussian_filter1d(width,1.2)+.039)
    width=np.maximum(3.96,width)
    # Limit the rate of taper near the tip of each clerestory.
    width=np.min(width[None,:]+.44*np.abs(s0[None,:]-s0[:,None]),axis=1)
    width=np.minimum(width,gaussian_filter1d(width,3.9))-.112
    return s[-1],xc,yc,CubicSpline(s0,width)

def sample(side,u,t):
    length,xc,yc,w=arcpaths(side)
    # Sloping end mitres, tapering along the arc.
    a=8.+39.*t
    b=length-8.-44.*t
    s=a+(b-a)*u
    deep=3.417+(w(s)-3.417)*t
    p=xc(s)+deep[...,None]*unit(yc(s))
    # A convex, gently banked surface falls outward to a continuous gutter.
    finish=(1.-ease((.046-u)/.046))*(1.-ease((u-.954)/.046))
    dz=.179+finish*(.716*t+1.723*t*(1.-t))
    v=xyz(p,edgez(*np.moveaxis(p,-1,0))+dz)
    uv=np.stack([s/4.2,deep/4.2],axis=-1)
    return v,uv

def stripmesh(side):
    u,t=np.meshgrid(np.linspace(0.,1.,304),np.linspace(0.,1.,13),indexing='ij')
    p,uv=sample(side,u,t)
    r,c=u.shape
    i=np.arange(r*c).reshape(r,c)[:-1,:-1].reshape(-1,1)
    f=(i+np.array([0,c,c+1,0,c+1,1])).reshape(-1,3)
    if side>0:f=f[:,::-1]
    return p,uv,f

def profile(k,side):
    group(k,ROOF,'金属带 · '+('北弧' if side>0 else '南弧'))
    p,uv,f=stripmesh(side)
    D.send('arcRoof',p,f,True,uv.reshape(-1,2))
    # Exposed return at the inner upstand. Stainless steel channel and
    # twin rolled flashings continue around the outer rim.
    for b in (p[:,0],p[:,-1],p[0],p[-1]):
        D.strip('silver',b,xyz(b[:,:2],edgez(*b[:,:2].T)-.034))
    for t in (-.015,-.001,.01,.987,1.001):
        a,_=sample(side,np.linspace(0,1,316),t)
        if t==-.015:D.band('zincDark',a-Z*.016,.683,.104)
        else:D.band('aluminium',a+Z*.068,.118,.131)
    a=p[:,-1]
    D.band('zincDark',a+Z*.019,.398,.079)
    D.band('white',a+Z*.088,.155,.068)
    for i in (0,-1):D.band('aluminium',p[i]+Z*.048,.217,.086)
    u=np.linspace(0,1,116)
    m,_=sample(side,u,-.014)
    D.boxes('silver',m+Z*.054,[.426,.291,.145],np.arctan2(*tangents(m[:,:2])[:,::-1].T))
    # Large movement joints have a dark reveal and two raised covers. Local
    # seams follow the straight lines between the inner and outer bearings.
    for t0 in (.213,.414,.604,.806):
        s=np.linspace(0,1,16)
        x=(arcpaths(side)[0]-15.)*t0+7.5
        a=8.+39.*s
        b=arcpaths(side)[0]-8.-44.*s
        q,_=sample(side,(x-a)/(b-a),s)
        D.band('zincDark',q+Z*.048,.229,.076)
        for v in (-.138,.138):D.band('rib',q+xyz(normal(tangents(q[:,:2]))*v,.086),.083,.132)

def inspect():
    for side in (-1,1):
        s,_,_,w=arcpaths(side)
        p,tex,f=stripmesh(side)
        pts=p.reshape(-1,3)
        tri=pts[f]
        area=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,2]*.5
        outside=np.logical_not(sh.contains_xy(low,*pts[:,:2].T))
        print('side',side,'span',np.round([w(np.linspace(1,s-1,500)).min(),w(np.linspace(1,s-1,500)).max()],2),
              'area',int(area.sum()),'flips',int((area<0).sum()),'outside',int(outside.sum()),'sample',np.round(pts[outside][:2,:2],2))
if __name__=='__main__':inspect()
