"""Branch geometry and alpha-tested foliage clusters for the garden, hotel and terrace cameras."""
from modelkit import *
def sprays(origin,axis,size,rng):
    a=np.asarray(origin).reshape(-1,3)
    if len(a)==0:return
    n=len(a)
    f=unit(np.broadcast_to(axis,a.shape)+rng.normal(0,.21,a.shape))
    right=unit(np.cross(f,Z))
    up=unit(np.cross(right,f))
    s=np.asarray(size).reshape(-1,1)*.5
    ang=rng.uniform(-pi,pi,(n,1))
    r=(right*np.cos(ang)+up*np.sin(ang))*s
    u=(-right*np.sin(ang)+up*np.cos(ang))*s*rng.uniform(.84,1.112,(n,1))
    quad=np.stack([a-r-u,a+r-u,a+r+u,a-r+u],axis=1)
    tex=np.tile([[0.,0.],[1.,0.],[1.,1.],[0.,1.]],(n,1))
    D.send('canopy',quad,np.arange(n)[:,None]*4+[0,1,2,0,2,3],uv=tex)
def canopy(p,h,base,rng):
    n=len(h)
    a0=rng.uniform(-pi,pi,n)
    cen=xyz(p,base+h*.698)
    trunk=xyz(p,base+h*.408)
    ends=[]
    norm=[]
    widths=[]
    for i in range(16):
        az=a0+i*2.39996
        height=(i+.6)/16*1.739-.766
        f=xyz(np.column_stack((np.cos(az),np.sin(az)))*sqrt(1.-height**2),height)
        size=h*rng.uniform(.236,.357,n)
        apex=cen+f*rng.uniform(.171,.206,(n,1))*h[:,None]*[1.,1.,1.19]
        if i%3==0:
            root=trunk+Z*(h[:,None]*i*.012)
            mid=(root+apex)*.5-Z*h[:,None]*.025
            D.tubes('bark',root,mid,h*.0113,5,h*.008)
            D.tubes('bark',mid,apex,h*.008,4,h*.0028)
        ends.append(apex)
        norm.append(f)
        widths.append(size)
    sprays(np.vstack(ends),np.vstack(norm),np.hstack(widths),rng)
