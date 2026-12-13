"""Eye-height cameras on the 21 public itineraries. Path coordinates in metres.
The camera moves along the checked segments. It turns ahead of corners and
decelerates before a reversal. Lift and APM interiors use a hard cut.
"""
from pathlib import Path
import json,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
RATE=24
EYE=1.617
def floor(z):
    pairs=[(-11.,'B2'),(-5.6,'B1'),(0.,'L1'),(5.6,'L2'),(10.45,'L3'),(15.45,'L4')]
    return min(pairs,key=lambda p:abs(z-p[0]))[1]
def split(p):
    chapters=[];s=0;caption='出发'
    for i,(a,b) in enumerate(zip(p,p[1:])):
        lift=abs(b[2]-a[2])>4 and np.linalg.norm(a[:2]-b[:2])<.1
        train=max(a[2],b[2])<-10. and max(a[1],b[1])<1. and min(a[0],b[0])>=-220.01 and max(a[0],b[0])<=277.01
        if lift or train:
            if i>s:chapters.append((caption,p[s:i+1]))
            s=i+1
            caption=('电梯到达 '+floor(b[2]))if lift else ('捷运到站 T1' if a[0]>b[0] else '捷运到站 T2')
    if len(p)-1>s:chapters.append((caption,p[s:]))
    return chapters

def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def piece(p,initial):
    v=np.diff(p,axis=0)
    dist=np.linalg.norm(v,axis=1)
    assert np.all(dist>.02)
    horizontal=np.linalg.norm(v[:,:2],axis=1)
    assert np.all(horizontal>.028),v[horizontal<=.028]
    grades=np.arctan2(v[:,2],horizontal)
    heading=np.unwrap(np.arctan2(-v[:,0],v[:,1]))
    pitch=.64*grades-.043
    speed=np.interp(abs(grades),[0.,.16,.32,.49],[1.48,1.22,.862,.69])
    duration=np.maximum(5,np.round(RATE*dist/speed)).astype(int)
    turns=abs(np.diff(heading))
    brakes=np.r_[1.,smooth((turns-.19)/1.14),1.]
    # Broad turns are made at walking speed. Slow down at tight corners,
    # while preserving the exact extent and slopes of the validated route.
    ramps=np.minimum(np.rint(17*brakes).astype(int),np.minimum(np.r_[duration,99],np.r_[99,duration])//2)
    ticks=duration+np.rint(.5*(ramps[:-1]+ramps[1:])).astype(int)
    knots=initial+np.r_[0,np.cumsum(ticks)]
    times=[];pos=[]
    for i,span in enumerate(ticks):
        t=np.arange(0,span,6,dtype=float)
        inv=span-t;u,w=ramps[i:i+2]
        s=t-u*.5
        if u:s=np.where(t<u,t*t/(2.*u),s)
        if w:s-=np.where(inv<w,(w-inv)**2/(2*w),0.)
        frac=s/(span-(u+w)*.5)
        times.append(t+knots[i]);pos.append(p[i]+frac[:,None]*v[i])
    times=np.r_[np.concatenate(times),float(knots[-1])]
    pos=np.vstack([*pos,p[-1]])
    pos[:,2]+=EYE
    assert np.all(np.diff(times)>0)
    yaw=np.full_like(times,heading[0]);tilt=np.full_like(yaw,pitch[0])
    for i,(t,dh,dp) in enumerate(zip(knots[1:-1],np.diff(heading),np.diff(pitch))):
        # Rotate around the eye rather than orbiting the corner.
        half=min(42.,13.8+abs(dh)*8.1)
        a=min(ticks[i]*.69,half*1.29)
        b=min(ticks[i+1]*.7,half*.78)
        yaw+=dh*smooth((times-t+a)/(a+b))
        tilt+=dp*smooth((times-t+a)/(a+b))
    keys=np.c_[times,pos,np.pi/2+tilt,yaw]
    markers=[]
    for i,g in enumerate(grades):
        if abs(g)>.112 and abs(v[i,2])>1.3:
            markers.append((int(knots[i]),floor(p[i,2])+' → '+floor(p[i+1,2])))
    return keys,markers,float(sum(dist))

def docked_233(p):
    """Replace only the parked demonstrator arm by the real rig's final pose."""
    meta=json.loads((ROOT/'work/arm_pose.json').read_text('utf8'))
    frame=np.array(meta['frame'])
    pose=meta['transforms']['361']
    head=np.array(pose['Cabin'])
    gate=(np.c_[p[-7:],np.ones(7)]@np.linalg.inv(frame).T)
    assert abs(gate[0,0]+4.66)<.05 and abs(gate[0,2]-5.60)<.01
    a=frame@np.array([0.,0.,5.6,1.])
    b=head[:,3]
    # Side step inside the generously glazed rotunda before turning.
    dock=[frame@[-2.741,-1.29,5.60,1.],a]
    for t in [.18,.39,.61,.82,.897]:
        dock.append(a*(1-t)+b*t+[0.,0.,max(0.,.123*t-.024),0.])
    dock.extend(head@v for v in [(-1.69,.676,.096,1.),(-.614,.288,.084,1.),
        (.02,.076,.025,1.),(.881,.0,.015,1.),(2.156,0.,.045,1.),(2.848,0.,.012,1.)])
    dock=np.asarray(dock)[:,:3]
    proof={'name':'03   T2 → 233 · 已连接客舱','points':(np.vstack([p[-7],dock])+[0.,0.,.41]).tolist()}
    (ROOT/'work/door_probe.json').write_text(json.dumps(dict(routes=[proof]),ensure_ascii=False),'utf8')
    return np.vstack([p[:-6],dock])
def generate():
    data=json.loads((ROOT/'docs/public_routes.json').read_text('utf8'))['routes'][:21]
    out=[]
    for i,r in enumerate(data):
        p=np.array(r['points'])-[0.,0.,.41]
        if i==2:
            p=docked_233(p)
            r['steps'].extend(['233 号桥','客舱前门'])
            r['description']+=' 结束段采用 233 号廊桥对接演示的最终姿态，走到样机前门。'
        start=1;edits=[];allkeys=[];d=0.
        for caption,leg in split(p):
            keys,landmarks,walk=piece(leg,start)
            d+=walk
            edits.extend([(start,caption),*landmarks])
            allkeys.append(keys)
            start=int(keys[-1,0])+1
        keys=np.vstack(allkeys)
        assert all(np.diff(keys[:,0])>0)
        if i==2:
            for j,caption in ((-12,'登机桥 233'),(-4,'客舱入口')):
                idx=np.argmin(np.linalg.norm(keys[:,1:4]-(p[j]+[0.,0.,EYE]),axis=1))
                edits.append((int(keys[idx,0]),caption))
        edits.append((start-1,'到达'))
        out.append(dict(name=r['name'],description=r['description'],steps=r['steps'],fps=RATE,
             end=start-1,walk_m=round(d,2),markers=edits,keys=keys.round(6).tolist()))
    (ROOT/'work/walk_keys.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),'utf8')
    report=[{k:v for k,v in a.items()if k!='keys'}for a in out]
    (ROOT/'docs/walkthrough.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    print(len(out),'walks',sum(len(a['keys']) for a in out),'keys',sum(a['end']for a in out),'frames')
if __name__=='__main__':generate()
