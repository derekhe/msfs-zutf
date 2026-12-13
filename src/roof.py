"""Splayed roof shells, clerestories, standing-seam joints and court flashings."""
from plan import *
def roofpatch(j,v,s):
    v,s=np.broadcast_arrays(v,s)
    xx,zz=profiles(v)
    u=(1-s)*xx[...,j]+s*xx[...,j+1]
    z=(1-s)*zz[...,j]+s*zz[...,j+1]
    z+=4*s*(1-s)*[.18,0,1.725,0,.34,0][j]*(1-ease((abs(v)/V-.82)/.18))
    return xyz(np.stack([u,v],axis=-1),z)
def high_roof(k):
    # Surfaces share exact boundaries but remain separately editable by trade.
    for j in range(6):
        glass=j%2==1
        w=[45,5,74,5,38,6][j]
        desc=['陆侧悬挑','高侧窗 · 西坡','梭形主拱','高侧窗 · 东坡','次拱','扭面玻璃采光带'][j]
        group(k,ROOF,desc)
        p=roofpatch(j,vv[:,None],np.linspace(0,1,w+1)[None,:])
        D.grid('skylight' if glass else ['roof','', 'shellBright','','roofCool'][j],p,True,True)
        inner=p-Z*(.15 if glass else (1.60 if j==0 else 2.0))
        if not glass:
            for i in (0,-1):
                D.strip('aluminium',p[i],inner[i],i==0)
                D.strip('aluminium',p[:,i],inner[:,i],i==-1)
            # Dressed drop edges and radiused gutters.
            for t in [0.,1.]:
                arc1=roofpatch(j,vv,t)
                D.band('aluminium',arc1+Z*.09,.47,.36)
                D.band('white',arc1+Z*.24,.55,.072)
            # Fan joints and panel zones. Very small corrugations use the roof shader.
            for v in np.linspace(-V,V,31):
                q=roofpatch(j,v,np.linspace(0,1,18))
                D.band('zincDark',q+Z*.026,.094,.044)
            for u in np.linspace(.04,.96,[10,0,18,0,8,0][j]):
                D.band('rib',roofpatch(j,vv[::2],u)+Z*.05,.076,.12)
        else:
            vs=np.linspace(-V,V,231)
            a=roofpatch(j,vs,0);b=roofpatch(j,vs,1)
            D.beams('aluminium',a,b,.145,.14)
            D.beams('white',a[::5]-.25*Z,b[::5]-.25*Z,.29,.38)
            for s in (.1,.9):D.band('pearl',roofpatch(j,vv,s)+Z*.03,.11,.15)
            if j==5:
                D.beams('metal',a[::2],b[1::2] if len(a)%2==0 else np.vstack([b[1::2],b[-1]]),.095,.115)
            for f in (-1,1):
                a=roofpatch(j,np.linspace(f*16,f*163,91),.93 if j==1 else .07)
                D.band('glowIce',a+Z*.23,.22,.17)
        if glass:continue
        group(k,UNDER,desc+' · 檐底')
        D.grid('soffit' if j==0 else 'plaster',inner,False,True)
        if j==0:
            for s in [.22,.69]:
                q=roofpatch(j,vv,s)-Z*1.71
                D.band('slot',q,.54,.15)
                D.band('linear',q-Z*.095,.245,.054)
            for s in [.12,.34,.48,.61,.83]:
                D.band('joint',roofpatch(j,vv,s)-Z*1.63,.031,.027)
            for v in np.arange(-239,240,4):
                D.band('joint',roofpatch(j,v,np.linspace(.01,.985,11))-Z*1.62,.026,.032)
            nose=roofpatch(0,vv,0)
            D.strip('silver',nose,nose-Z*1.75)
            D.band('glowIce',nose-.2*X-.34*Z,.24,.19)
            D.band('navy',nose-.1*X-1.55*Z,.23,.32)
            for t in [1.43,1.56,1.69]:D.band('metal',nose-.2*X-Z*t,.13,.061)
        if j==4:
            for u in [.13,.25,.75,.88]:
                D.band('linear',roofpatch(j,vv,u)-Z*2.09,.09,.065)
def roofline(a,dh=.0):
    return xyz(a,edgez(a[:,0],a[:,1])+dh)
def seam_curve(points,w=1.,outer=True):
    p=spline(points,2.55)
    n=normal(tangents(p))
    a,b=p-n*w*.5,p+n*w*.5
    D.strip('skylight' if outer else 'zincDark',roofline(a,.105),roofline(b,.105),False,True)
    D.band('aluminium',roofline(a,.19),.22,.22)
    D.band('aluminium',roofline(b,.19),.22,.22)
    if outer:
        D.beams('silver',roofline(a,.17),roofline(b,.17),.083,.14)
        D.band('glowIce',roofline(a,.285),.065,.06)
def low_roof(k):
    group(k,ROOF,'三指廊 · 连续双曲面')
    from retail import eye
    pierced=low.difference(eye())
    D.surface('roofCool',pierced,edgez,3.4)
    from roof_bands import profile
    for side in (-1,1):profile(k,side)
    group(k,UNDER,'指廊 · 微弧吊顶')
    D.surface('plaster',pierced,lambda u,v:edgez(u,v)-2.4,4.45,True)
    for p in outlines(low,3):
        top=roofline(p)
        # The interface along the high side windows must remain glazed.
        skip=(abs(p[:,1])<=V+.2)&(p[:,0]<359)&(abs(p[:,0]-profiles(p[:,1])[0][:,-1])<.5)
        skip|=(abs(abs(p[:,1])-V)<.3)&(p[:,0]<300)
        ok=~(skip[:-1]&skip[1:])
        D.quads('soffit',np.stack([top[:-1],top[:-1]-2.4*Z,top[1:]-2.4*Z,top[1:]],axis=1)[ok])
    group(k,ROOF,'流线檐口 · 银边与压顶')
    # Metallic edge bands, pulled back from the projecting lip, and secondary reveal.
    outer=rim.difference(rim.buffer(-3.2)).intersection(low)
    D.surface('pearl',outer,lambda u,v:edgez(u,v)+.088,2.25)
    ext=rim.exterior.intersection(low.buffer(.015))
    for a in sh.get_parts(sh.line_merge(ext)):
        if a.geom_type!='LineString' or a.length<3:continue
        p=np.asarray(a.segmentize(2.9).coords)
        top=roofline(p,.144)
        D.band('white',top,.34,.26)
        D.band('silver',top-Z*.177,.247,.113)
        D.band('jointRoof',top-Z*.928,.089,.034)
        D.band('zincDark',top-Z*1.94,.25,.44)
        # Recessed vent blades, light channel and a folded drip edge.
        for z in (1.791,1.913,2.035):
            D.band('aluminium',top-Z*z,.329,.038)
        D.band('glowIce',top-Z*2.19,.267,.115)
        D.band('aluminium',top-Z*2.43,.41,.19)
        # Narrow vertical breaks on the panel seams.
        a=top[1:-1]
        D.beams('jointRoof',a-Z*.224,a-Z*1.707,.023,.063)
    for line in sh.get_parts(sh.line_merge(rim.buffer(-3.2).exterior.intersection(low))):
        if line.geom_type=='LineString':
            D.band('zincDark',roofline(np.asarray(line.segmentize(2.7).coords),.13),.34,.17)
    # The three main internal light courts and the three tapering slots.
    group(k,ROOF,'六庭 · 折边、天沟与围护')
    for h in patios:
        for p in outlines(h,1.75):
            q=roofline(p)
            D.band('silver',q+Z*.3,.62,.82)
            D.band('pearl',q+Z*.76,.76,.13)
        a=h.buffer(2.45).difference(h).intersection(low)
        D.surface('aluminium',a,lambda u,v:edgez(u,v)+.12,1.95)
        for p in outlines(h.buffer(1.95),2.):D.band('zincDark',roofline(p,.155),.16,.22)
    group(k,ROOF,'指廊 · 长缝天窗')
    seam_curve([[297,-243],[276,-277],[260,-316],[251,-367],[255,-416],[269,-471],[287,-504]],1.94)
    seam_curve([[297,243],[278,276],[265,310],[260,355],[267,417],[280,464],[298,502]],1.94)
    for s in [-1,1]:
        seam_curve([(355,100*s),(376,83*s),(402,63*s),(436,44*s),(471,26*s),(508,15*s),(546,8.8*s),(578,6.3*s)],.65,False)
    for p in [rounded(635,0,20,27,4.1),sh.affinity.rotate(rounded(309,-596,32,18,3.6),11),sh.affinity.rotate(rounded(333,596,30,18,3.6),-17)]:
        D.surface('zinc',p,lambda u,v:edgez(u,v)+.49,2.)
        for q in outlines(p,2.1):D.wall('aluminium',q,edgez(*q.T),edgez(*q.T)+.59);D.band('white',roofline(q,.6),.28,.25)
    for p in [((645,-10),(689,-47)),((645,10),(689,47)),((297,-604),(277,-636)),((324,-602),(377,-618)),((321,608),(310,641)),((347,601),(407,611)),((578,-6),(565,-41)),((578,6),(565,40)),((265,-455),(312,-463)),((265,427),(312,443)),((398,64),(424,94)),((398,-64),(424,-91))]:
        seam_curve(p,.36,False)
    # Radial standing-seam joints and engineered coated panels.
    group(k,ROOF,'辐射板缝与天窗检修线')
    for v in np.arange(-624,625,11.8):
        if abs(v)<244:continue
        u=land(v)
        ray=LineString([(u,v),(u+192,v-.24*v)])
        for line in sh.get_parts(ray.intersection(low)):
            if line.geom_type=='LineString':
                a=np.asarray(line.segmentize(3.8).coords)
                D.band('jointRoof',roofline(a,.042),.084,.072)
    for u in (371.51,406.3,483.1,523.2,566.4,602.,645.):
        for line in sh.get_parts(LineString([(u,-178),(u,178)]).intersection(pierced)):
            if line.geom_type=='LineString':
                a=np.asarray(line.segmentize(4.2).coords)
                D.band('zincDark',roofline(a,.07),.234,.104)
                D.band('silver',roofline(a,.133)+X*.17,.082,.115)
                D.band('silver',roofline(a,.133)-X*.17,.082,.115)
    # Low grille behind the third courtyard.
    for x in [537.4,541.1]:
        for sign in (-1,1):
            for y in (3.6,8.8):
                q=sign*y
                z=float(edgez(x,q))
                D.box('silver',[x,q,z+.251],[2.745,4.864,.491])
                D.box('zincDark',[x,q,z+.508],[2.577,4.674,.059])
                D.boxes('silver',[[x+t,q,z+.552]for t in np.arange(-1.2,1.24,.172)],[.06,4.619,.077])
    # The rooflight and its steel frame are built together in retail.crown.
    group(k,ROOF,'屋面风帽')
    for s in [-1,1]:
        for u,v in [(318,23),(318,29),(318,35),(318,41),(317,69),(363,30),(391,48),(396,45),(399,41),(402,38),(370,39)]:
            h=float(edgez(u,v)) if u>345 else float(ceiling(u,v)+2.85)
            D.box('zincDark',[u,v*s,h+.45],[1.6,2.1,1.02])
            D.box('aluminium',[u,v*s,h+.97],[1.83,2.29,.14])
def roof(k):
    high_roof(k)
    low_roof(k)
    if k>0:
        D.camera('128   庭院与分水脊  |  Central roof',[298.414,.431,372.15],[418.,0.,23.38],36.9,clip=.61,ev=.163)
        D.camera('129   中庭采光  |  Rooflight',[409.314,33.74,41.87],[387.5,.773,24.62],41.2,clip=.073,ev=.124)
        D.camera('130   檐口与天沟  |  Fascia',[615.1,67.783,28.576],[568.656,37.,20.68],43.9,clip=.113,ev=.267)
        D.camera('131   T2 机坪侧  |  East aerial',[1465.,-141.,617.8],[352.,28.,15.],29.8,clip=.94,ev=.191)
        D.camera('134   立边与采光带  |  North clerestory',[303.68,87.372,45.288],[299.171,31.779,39.287],52.4,clip=.103,ev=.117)
