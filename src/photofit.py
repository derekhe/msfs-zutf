"""Reproject hand-selected roof/court landmarks in the public CSWADI oblique.
Scale the reference coordinates to 753 by 502. This fits a view, not survey data.
Optical centre and roll are approximate; signs and point spacing are editable.
"""
from plan import *
from scipy.optimize import least_squares
pairs=[]
def pair(x,y,z,i,j):
    pairs.append(((x,y,z),(i,j)))
def twin(local1,local2,l1,r1):
    for k,p,c in [(-1,local1,l1),(1,local2,r1)]:pair(*site(k,p[:2]),p[2],*c)
twin([383,-620,23],[383,-620,23],[161,372],[607,375])
twin([274,-640,23],[274,-640,23],[249,374],[513,375])
twin([691,-53,23],[691,-53,23],[30,266],[736,267])
twin([691,55,23],[691,55,23],[52,246],[707,247])
twin([268,-243,23],[268,-243,23],[273,273],[488,273])
twin([296,-243,23],[296,-243,23],[284,273],[477,273])
twin([256,0,45],[256,0,45],[266,226],[493,226])
twin([160,0,34],[160,0,34],[309,236],[451,236])
twin([317,-300,12],[317,-300,12],[245,284],[519,285])
twin([283,-502,24],[283,-502,24],[252,311],[511,311])
twin([301,-589,24],[301,-589,24],[232,358],[531,360])
twin([412,612,23],[412,612,23],[185,200],[576,201])
pair(0,-136,32,380,253)
pair(0,-225,36,380,264)
pair(0,-301,14,381,285)
pair(0,0,16,380,242)
pair(0,984,0,380,188)
points,projected=map(np.array,zip(*pairs))
def proj(values):
    x,y,z,yaw,angle,mm=values
    ray=points-[x,y,z]
    d=np.array([sin(yaw)*cos(angle),cos(yaw)*cos(angle),-sin(angle)])
    right=np.array([cos(yaw),-sin(yaw),0])
    up=np.cross(right,d)
    return np.array([376.5,251.])+np.stack([ray@right,-ray@up],axis=1)*(753.*mm/36.)/(ray@d)[:,None]
def solve():
    result=least_squares(lambda x:(proj(x)-projected).flatten(),[0,-1600,450,0,.25,34],loss='soft_l1',f_scale=3.)
    return result.x
def view():
    x,y,z,yaw,angle,mm=solve()
    ray=np.array([sin(yaw)*cos(angle),cos(yaw)*cos(angle),-sin(angle)])
    return (x,y,z),tuple(np.array([x,y,z])+ray*1400),mm
if __name__=='__main__':
    v=solve();p=proj(v)
    print(np.round(v,5),np.round([*view()[0],*view()[1],view()[2]],3))
    print('Residual by point / px',np.round(np.linalg.norm(p-projected,axis=1),1))
    print(np.rint(p).astype(int).T)
