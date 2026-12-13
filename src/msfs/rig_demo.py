"""Local reach and clearance preview of the same transforms exported in the SimObject.
Offline only. The fictional twinjet serves as a visual gauge and has no aircraft systems.
"""
from articulation import *
import numpy as np
from math import pi,cos,sin
from airliner import airliner as gauge
def prepare():
    m=kit.Model();m.roll_preview=True
    joints=b.rig(m)
    gauge(m)
    st=pier_positions()['233']
    v,h=approach(st)
    turn,slope,slides,leg,ok=fit(v,h)
    assert ok
    o=st['pivot'];u=st['axis']
    frame=np.eye(4)
    frame[:2,:2]=np.stack([u,[-u[1],u[0]]],1)
    frame[:2,3]=o
    car=frame.copy();car[:2,3]=st['xy']
    from dock_display import anchor,layout
    m.group('Gauge','样机 · 引导屏')
    d=frame[:2,:2].T@(anchor(st)-st['xy'])
    with m.frame([*d,0.]):
        layout(m,lambda name,code,show:show(dict(state=3,on=False,bars=12,num='000',steer=0)))
    mesh=[];content={}
    for i,obj in enumerate(m.meshes.values()):
        if obj.name in ('TyreL','TyreR'):
            verts=np.vstack(obj.verts)
            side=-1 if obj.name=='TyreL' else 1
            assert np.max(abs(verts[:,1]-side*1.633))<.526
            assert np.max(np.linalg.norm(verts[:,[0,2]],axis=1))<=b.TYRE+.0001
        if obj.uv:content['u'+str(i)]=np.vstack(obj.uv).astype(np.float32)
        mesh.append([obj.name,list(obj.slots.keys()),obj.smooth])
        for key,fs in zip('vfm',[obj.verts,obj.tris,obj.mids]):content[key+str(i)]=np.concatenate(fs)
    # Leave the parking envelope on a cubic arc, level the head, then
    # approach perpendicularly over the final metre to the reference door.
    # This is an inspection animation. The simulator runs its native solver.
    start=b.pose(joints)['HeadPivot'][:3,3]
    end=np.r_[v,h]
    p1=start+[3.93,5.82,-.18];p2=end+[0.,-7.38,.0]
    transforms={};rigs=[]
    def ease(x):
        x=float(np.clip(x,0.,1.))
        return x*x*(3.-2.*x)
    for index in range(361):
        t=index/360.
        a=ease(t)
        p=start*(1.-a)**3 + 3.*p1*(1.-a)**2*a + 3.*p2*(1.-a)*a*a + end*a**3
        yaw,pitch,sl,wheel,ok=fit(p[:2],p[2])
        assert ok
        steer=pi*.5*ease(t/.814)-yaw
        r=b.pose(joints,sl,pitch,yaw,steer,wheel)
        assert abs(r['Pavement'][2,3])<.00001
        assert np.linalg.norm(r['HeadPivot'][:3,3]-p)<1.e-6
        rigs.append(r)
    contact=np.r_[v+[0.,b.DOOR],h]
    assert np.linalg.norm(rigs[-1]['CabinSeal'][:3,3]-contact)<.002
    def rot(axis,a):
        M=np.eye(4)
        i,j=(axis+1)%3,(axis+2)%3
        M[i,i]=M[j,j]=cos(a);M[i,j]=-sin(a);M[j,i]=sin(a)
        return M
    for side,key in [(-1,'TyreL'),(1,'TyreR')]:
        offset=np.eye(4);offset[1,3]=side*1.633
        points=np.array([(x['RunningGear']@offset)[:3,3] for x in rigs])
        velocity=np.gradient(points,axis=0)
        angle=np.unwrap(np.arctan2(velocity[:,1],velocity[:,0]))
        spin=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]/b.TYRE
        for i,r in enumerate(rigs):
            axis=np.arctan2(r['RunningGear'][1,2],r['RunningGear'][0,2])
            r[key]=r['RunningGear']@offset@rot(0,axis-angle[i])@rot(1,spin[i])@np.linalg.inv(offset)
    for i,r in enumerate(rigs):
        transforms[1+i]={key:(frame@mat).tolist() for key,mat in r.items()}
    sweep=np.array([r['CabinSeal'][:3,3] for r in rigs])
    checks=dict(label='233',note='Blender demonstration, custom reference twinjet. Native MSFS docking uses its own IK and aircraft data.',
        poses=len(rigs),maxPavementErrorM=round(max(abs(r['Pavement'][2,3]) for r in rigs),8),
        doorErrorM=round(float(np.linalg.norm(sweep[-1]-contact)),8),
        travelM=round(float(np.linalg.norm(np.diff(sweep,axis=0),axis=1).sum()),3),
        heightAtParkM=round(float(sweep[0,2]),3),heightAtDoorM=round(float(sweep[-1,2]),3))
    (ROOT/'docs/bridge_demo.json').write_text(json.dumps(checks,indent=2),'utf8')
    np.savez(WORK/'arm_pose.npz',**content)
    (WORK/'arm_pose.json').write_text(json.dumps(dict(transforms=transforms,frame=frame.tolist(),car=car.tolist(),meshes=mesh),ensure_ascii=False),'utf8')
if __name__=='__main__':prepare()
