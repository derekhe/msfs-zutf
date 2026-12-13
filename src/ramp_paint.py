"""White traffic arrows, apron equipment bays and boarding bridge floor paint.
Markings derived from airside photography. For scenery only.
"""
from plan import *
from collections import defaultdict
from stand_paint import PAINT,patch
from scipy.spatial import cKDTree

def arrows(line,length,spacing,width,intervals=None):
    # Road texture is built natively by the game. Make the arrow decal in
    # road coordinates so that it still follows the driven line after export.
    out=np.arange(spacing*.413,length-5.1,spacing)
    if intervals is not None and len(out):out=out[intervals.query(out[:,None])[0]>8.4]
    if not len(out):return
    get=lambda ds: sh.get_coordinates(sh.line_interpolate_point(line,ds))
    for t in (-1.,1.):
        mid=out+2.032*t
        u=unit(get(mid+1.6)-get(mid-1.6))*t
        c=get(mid)-width*.241*normal(u)
        v=normal(u)
        P=A([[-1.78,-.086],[.49,-.086],[.254,-.384],[1.751,0],[.254,.384],[.49,.086],[-1.78,.086]])
        a=c[:,None,:]+u[:,None,:]*P[None,:,:1]+v[:,None,:]*P[None,:,1:]
        f=7*np.arange(len(a))[:,None]+A([0,1,5,0,5,6,1,2,3,1,3,5,3,4,5])
        D.send('traffic',xyz(a,-.016),f)

def double_lines(arc):
    mid=LineString(arc)
    ds=np.arange(1.21,mid.length-2.831,5.82)
    a,b=(sh.get_coordinates(sh.line_interpolate_point(mid,ds+t)) for t in (0.,2.81))
    n=normal(unit(b-a))
    for t in [-1,1]:
        c,d=a+n*t*.136,b+n*t*.136
        D.quads('marker',xyz(np.stack([c-n*.066,d-n*.066,d+n*.066,c+n*.066],1),-.027))
    return mid

def utility(c,a,alley=False):
    with D.frame([*c,0],a):
        D.group(PAINT,'地服 · 井盖边框')
        if alley:
            D.poly('serviceRed',rect(-.723,-.723,.723,.723).difference(rect(-.591,-.591,.591,.591)),-.024)
        else:patch(0,0,1.16,1.16,-.027,'serviceRed')
        t=np.linspace(0.,TAU,21)
        n=np.stack([np.cos(t),np.sin(t)],axis=1)
        D.strip('joint',xyz(n*.471,-.023),xyz(n*.525,-.023),True)
        # A separate UV batch for the alpha-cut cover keeps the metal shape
        # independent of both the tinted material atlas and the text atlas.
        D.group(PAINT,'地服 · 井盖圆盘')
        uv=A([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
        D.send('cover',xyz((uv-.5)*1.064,-.012),[0,1,2,0,2,3],uv=uv)

def wheel_ring(xy,forward):
    a=np.linspace(0,TAU,27)
    u=np.stack([np.cos(a),np.sin(a)],axis=1)
    D.strip('traffic',xyz(xy+1.784*u,-.026),xyz(xy+1.937*u,-.026),True)
    D.ribbon('traffic',[xy+normal(forward)*1.846,xy-normal(forward)*1.846],.144,-.024)

def galleries(stands):
    # All three displays share a bridge movement area. Blender has multiple
    # visible arms, while MSFS has a single driven arm at a parking position.
    from envelope import anchors
    import jetway,boarding
    r=(sum(boarding.SLIDES)+boarding.G1)*cos(boarding.BANK)-boarding.BRACKET*abs(sin(boarding.BANK))
    keys=[n for n,s in stands.items()if s['kind']=='gate']
    stand_q=np.array([stands[n]['pivot']for n in keys])
    by_gate=defaultdict(list)
    for k in (-1,1):
        for n,(p,v,angle,length) in anchors(k).items():
            labels=[name for name in keys if stands[name]['group']==n]
            for y,theta,span in jetway.arms(n):
                center=site(k,p+v*jetway.layout(n,length)[2]+normal(v)*y)
                heading=site(k,cos(theta)*v+sin(theta)*normal(v))-site(k,[0.,0.])
                p0=center+heading*(span*.783)
                target=min(labels,key=lambda key:np.linalg.norm(stands[key]['pivot']-center))
                by_gate[target].append((p0,heading))
    protection=[]
    for ix,label in enumerate(keys):
        from stand_ids import stowed_axis
        s=stands[label];v=stowed_axis(s);q=s['pivot'];ang=atan2(v[1],v[0])
        side=normal(v)
        m=np.stack([v,side])
        D.group(PAINT,'廊桥 · 活动范围')
        # The edge of the red paint follows the swept area of the bridge.
        corners=[[2.371,-3.279],[5.721,-4.713],[r+3.859,-4.71],[r+4.48,3.544],[r+1.731,5.268],[3.521,3.21]]
        for p0,d in by_gate[label]:
            corners.extend((p0-q+normal(d)*f*3.034+d*t)@m.T for f in (-1.,1.)for t in (-1.72,4.165))
        zone=sh.MultiPoint(corners).convex_hull
        for other in keys:
            d=stands[other]
            a=d['xy']-d['axis']*(29.37 if d['heavy'] else 20.)
            if np.linalg.norm(a-q)>30.:continue
            pts=(np.array([a,d['xy']+d['axis']*12.75])-q)@m.T
            zone=zone.difference(LineString(pts).buffer(3.411,cap_style=3))
        for i in np.flatnonzero(np.linalg.norm(stand_q-q,axis=1)<18.24):
            if i==ix:continue
            vec=stowed_axis(stands[keys[i]])
            mid=(stand_q[i]+q)*.5+(v+vec)*.673
            normalvec=unit(stand_q[i]+vec*12.-q-v*12.)
            d=normalvec@m.T
            a=(mid-q)@m.T+normal(d)*60.-d*.211
            zone=zone.difference(Polygon([a,a-120*normal(d),a-120*normal(d)+d*74.,a+d*74.]))
        protection.append(sh.transform(zone,lambda a:a@m+q).buffer(.466))
        D.group(PAINT,'原生廊桥轮位 '+label)
        wheel_ring(q+v*r,v)
        D.group(SITE+'/02  停机位与滑行线','固定展示轮位 '+label)
        for c,d in by_gate[label]:wheel_ring(c,d)
        D.group(PAINT,'廊桥 · 活动范围')
        with D.frame([*q,0],ang):
            for shape in sh.get_parts(zone):
                if shape.geom_type!='Polygon' or shape.area<3.:continue
                D.poly('stop',shape.difference(shape.buffer(-.152,join_style=2)),-.043)
            d=A([.828,.561])
            lines=[LineString([d*t-normal(d)*22.,d*t+normal(d)*22.])for t in np.arange(-3.,28.,2.574)]
            for x in lines:
                for stroke in sh.get_parts(x.intersection(zone)):
                    if stroke.geom_type=='LineString' and stroke.length>.623:D.ribbon('stop',A(stroke.coords),.15,-.047)
            # Rings use actual wheel locations in each version of the scene.
            if label=='233':
                D.camera('138   桥下漆线  |  Bridge marking',[32.91,-20.33,10.52],[9.173,1.291,3.773],34.2,ev=.214)
                D.camera('139   机坪旅客视角  |  Baggage and fleet',[27.39,10.749,3.269],[12.964,-3.749,3.663],23.41,ev=.164)
            if label=='219':
                D.camera('140   219 号廊桥  |  Stand and gallery',[27.331,29.613,14.742],[6.088,0,4.119],34.,ev=.19)

    D.arm_areas=sh.STRtree(protection)

def livery(stands,roads,remote):
    from service_lanes import WIDTH
    for k,p,joins,bays in roads:
        D.group(PAINT,'地服 · 双黄虚线及车道箭头')
        line=double_lines(p)
        ss=np.cumsum(np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1)])
        junctions=cKDTree(np.array([ss[i]for i,j in joins+bays])[:,None])
        arrows(line,line.length,53.68,WIDTH,junctions)
        u=unit(np.gradient(p,axis=0));v=normal(u)
        # Small surface fittings along a sample of the service lanes.
        for i in np.arange(4,len(p)-2,5):
            if junctions.query([ss[i]])[0]<8.4:continue
            a=atan2(u[i,1],u[i,0])
            t=1 if i%3 else -1
            utility(p[i]+t*v[i]*(WIDTH/2.+.461),a,True)
            if k==1 and i==119:
                with D.frame([*p[i],0],a):
                    D.camera('141   地面勤务  |  Service road',[12.341,t*6.194,1.519],[-4.379,t*1.74,.914],31.,ev=.206)
    D.group(PAINT,'地服 · 远机坪车道箭头')
    for line in remote:
        if line.length>59.:arrows(line,line.length,57.21,6.44)
    galleries(stands)
