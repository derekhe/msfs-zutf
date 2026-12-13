"""Public circulation infrastructure. Passenger routes are defined in paths.py."""
from plan import *
from envelope import sky_port
def board(p,facing,width,height,text,style='way',back='navy',suspend=0.,both=False):
    n=unit(A(facing)[:2]);p=np.asarray(p)
    ang=atan2(n[1],n[0])
    D.box(back,p,[.155,width+.092,height+.081],ang)
    D.label(p+xyz(n,.0)*.081,n,width,height,text,style)
    if both:D.label(p-xyz(n,.0)*.081,-n,width,height,text,style)
    if suspend:
        t=normal(n)
        for w in [-.36,.36]:
            q=p[:2]+t*width*w;D.post('metal',*q,p[2]+height*.5,p[2]+height*.5+suspend,.035,6)
def escalator(p1,p2,width=3.78):
    """Paired escalators or travelators with integral balustrades."""
    p1,p2=A(p1),A(p2);l=np.linalg.norm((p2-p1)[:2]);slope=(p2[2]-p1[2])/l
    with D.frame(p1,atan2(p2[1]-p1[1],p2[0]-p1[0])):
        for sign in [-1,1]:
            y=sign*width/4
            D.beams('metal',[0,y,-.19],[l,y,slope*l-.19],width*.49,.367)
            if abs(slope)<.02:
                D.beams('joint',[0,y,.056],[l,y,slope*l+.056],width*.43,.115)
                xx=np.arange(.04,l,.69)
                D.boxes('mullion',xyz(np.stack([xx,0.*xx+y],axis=1),.121),[.021,width*.41,.008])
                for ry in [-1,1]:
                    D.box('slot',[l/2,y+ry*width*.202,.187],[l,.121,.156])
                    D.box('linear',[l/2,y+ry*width*.214,.245],[l,.026,.029])
            else:
                steps=max(1,round(abs(slope)*l/.164))
                x=(np.arange(steps)+.5)*l/steps
                z=x*slope-.057
                D.boxes('silver',xyz(np.stack([x,x*0+y],axis=1),z),[l/steps+.011,width*.435,.231])
                D.boxes('marker',xyz(np.stack([x-l/steps*.439,x*0+y],axis=1),z+.121),[.042,width*.42,.019])
            for x in [0,l]:
                D.box('metal',[x,y,x*slope+.059],[.575,width*.445,.096])
                D.box('marker',[x,y,x*slope+.119],[.108,width*.417,.017])
        for t in [-.485,0,.485]:
            y=width*t
            D.beams('railglass',[0,y,.60],[l,y,slope*l+.60],.087,1.095)
            D.beams('rubber',[0,y,1.14],[l,y,slope*l+1.14],.099,.107)
            D.beams('metal',[0,y,.123],[l,y,slope*l+.123],.144,.262)
            for x in [0,l]:
                D.beams('rubber',[x,y,x*slope+.181],[x,y,x*slope+1.13],.122,.12)
                D.box('metal',[x,y,x*slope+.381],[.36,.275,.685])
                D.box('neon',[x,y,x*slope+.707],[.226,.236,.057])
def guard(path,z):
    p=np.asarray(path);q=samples(p,1.85)
    D.wall('railglass',p,z+.06,z+1.1)
    D.bars('silver',xyz(p,z+.117),.124,.236)
    D.bars('metal',xyz(p,z+1.145),.103,.098)
    D.beams('silver',xyz(q,z+.071),xyz(q,z+1.13),.042,.055)
def lift(x,y,zlo,zhi,levels,caption):
    # The cabin centre and its x+ landing are deliberately unobstructed.
    h=zhi-zlo+3.58
    D.box('aluminium',[x-1.9,y,zlo+h*.5],[.22,4.57,h])
    for s in [-1,1]:
        D.box('courtglass',[x,y+s*2.14,zlo+h*.5],[4.22,.147,h])
        for j in [-1,1]:D.box('silver',[x+1.92*j,y+s*2.16,zlo+h*.5],[.26,.218,h])
    D.box('pearl',[x,y,zhi+3.52],[4.25,4.41,.195])
    for z in levels:
        D.box('granite',[x,y,z-.085],[4.25,4.4,.17])
        D.box('aluminium',[x+2.02,y,z+2.92],[.28,4.46,.91])
        board([x+2.19,y,z+2.99],[1,0],3.8,.614,caption,'way')
        for s in [-1,1]:
            D.box('silver',[x+2.,y+s*1.69,z+1.35],[.31,1.04,2.7])
            D.box('joint',[x+2.19,y+s*1.51,z+1.2],[.086,.18,.68])
def skybridge():
    D.group(LINK+'/01  空侧连廊','玻璃长廊 · 立面与桥墩')
    a,b=sky_port(-1)[0]-1.,sky_port(1)[0]+1.
    y=-301.;w=11.2;floor=L3
    p=np.linspace(a,b,137)
    crown=18.75+1.48*np.exp(-(p/68.)**2)
    z=xyz(np.stack([p,p*0+y],axis=1),crown)
    D.box('floor',[0,y,floor-.43],[b-a,w,.86])
    D.box('base',[0,y,floor-1.066],[b-a,w-.23,.46])
    D.strip('pearl',z-Y*5.82,z+Y*5.82)
    D.strip('soffit',z-Y*5.55-Z*1.32,z+Y*5.55-Z*1.32,True)
    for sign in [-1,1]:
        t=y+sign*w*.5
        l=np.stack([p,p*0+t],axis=1)
        h=crown-1.26
        D.wall('jetglass',l,floor,h)
        D.bars('silver',xyz(l,h+.7),.52,1.43)
        D.bars('glowIce',xyz(l,h+.217),.58,.098)
        for dz in [1.2,3.02,4.86,6.71]:
            D.box('aluminium',[0,t,floor+dz],[b-a,.37,.127])
        D.beams('white',xyz(l,floor),xyz(l,h),.133,.15)
        D.beams('pearl',xyz(l[::3],floor),xyz(l[::3],h[::3]),.26,.52)
        D.bars('linear',xyz(l-sign*A([0,3.4]),h-.16),.114,.074)
    for x in np.linspace(-147,147,12):
        D.post('concrete',x,y,0,floor-1.12,1.023,12)
        D.box('cement',[x,y,floor-1.878],[2.14,9.68,1.32])
        D.box('cement',[x,y,.25],[5.2,6.86,.62])
    D.group(LINK+'/01  空侧连廊','三星堆主题展廊 · 自动步道')
    from gallery import gallery
    gallery(y,floor,b-a)
    D.group(LINK+'/01  空侧连廊','自动步道与换楼标识')
    for a,b in [(-132,-53),(-39,39),(53,132)]:
        yy=y-1.98
        escalator([a,yy,floor+.01],[b,yy,floor+.01],3.67)
        board([a+4,yy,floor+3.94],[-1,0],5.4,.79,'↑  46–60   201–252|登机口   Gates    T2','way',suspend=2.95)
        board([b-4,yy,floor+3.94],[1,0],5.4,.79,'↑  27–45   119–145|登机口   Gates    T1','way',suspend=2.95)
        for xx in [a,b]:
            D.label([xx+(-.23 if xx==a else .23),yy,floor+.72],[-1 if xx==a else 1,0],.365,.48,'请勿进入','wrongway')
    D.camera('12   三星堆文化长廊  |  Airside link',[-141.,y-.52,floor+1.68],[-103,y+.89,floor+2.55],25,ev=1.36)
def apm():
    D.group(LINK+'/02  APM · B2','两站间连线 · 示意')
    p=spline([[-276,-91],[-220,-80],[-110,-59],[90,-21],[185,-4.7],[211,-2.2],[277,-3],[330,-4]],4.1)
    for s in [-1,1]:
        D.ribbon('asphalt',p,4.1,B2-.76,6.16*s)
        D.ribbon('metal',p,.18,B2-.55,6.16*s-.815)
        D.ribbon('metal',p,.18,B2-.55,6.16*s+.815)
    for k,xy,az in [(-1,(-220,-80),.188),(1,(277,-3),-.015)]:
        with D.frame([*xy,B2],az):
            D.group(LINK+'/02  APM · B2',tn(k)+' · 公共站台')
            D.box('floor',[0,0,-.25],[102.,9.5,.49])
            D.box('plaster',[0,0,5.35],[111.,24.,.58])
            for sign in [-1,1]:
                t=sign*4.8
                D.box('silver',[0,t,3.85],[101.2,.39,2.07])
                D.box('navy',[0,t-sign*.26,3.22],[101.2,.32,.781])
                for x in range(-48,50,4):
                    D.box('metal',[x,t,1.42],[.21,.25,2.86])
                    D.box('jetglass',[x+1.94,t,1.42],[3.78,.16,2.86])
                for x in range(-42,47,18):
                    D.label([x,t-.45*sign,3.21],[0,-sign],9.05,.70,'T1  27–45   119–145' if k==1 else 'T2   201–252    行李提取','gate')
                D.box('ice',[0,t*.8,.012],[100.,.43,.022])
                D.box('linear',[0,t*.38,4.99],[100.,.76,.082])
            for x in range(-39,44,13):
                D.post('white',x,0,0,5.02,.69,16)
                D.post('metal',x,0,.01,.19,.724,18)
            # APM car body on the far side of the platform.
            if k==1:
                for x in [-19.5,-6.5,6.5,19.5]:
                    D.box('pearl',[x,6.68,1.46],[12.84,3.18,3.54])
                    D.box('serviceGlass',[x,6.68,1.87],[12.86,3.22,1.4])
                    D.box('stop',[x,6.68,.839],[12.87,3.26,.267])
                    for dx in [-5,-2.4,2.4,5]:
                        D.box('pearl',[x+dx,6.68,1.85],[.175,3.265,2.28])
            D.camera('14   APM  |  T2 platform' if k==1 else '15   APM  |  T1 platform',[21,-1.52,1.65],[-1,-2.58,1.94],18.3,ev=-.69)
            D.light('APM · 站台',[0,0,4.91],[0,0,0],4520,85,(.84,.93,1.),6.)
            for s in [-1,1]:
                for y in [-7.,7.]:
                    D.box('wall',[s*52.,y,2.71],[.41,5.71,5.4])
                D.box('slate',[s*51.64,0,4.13],[.34,8.38,2.021])
                D.label([s*51.41,0,3.92],[-s,0],5.01,.83,'前往航站楼    Terminals  ↑','way')
            for x in [-26.,0,26.]:
                board([x,-2.29,3.13],[1,0],4.16,.78,('前往 T1   27–45    119–145|Train to Terminal 1' if k>0 else '前往 T2  行李提取|Train to Terminal 2'),'gate',suspend=1.48)
                D.box('tile',[x+2.,0,.013],[2.3,9.07,.022],.34)
    D.group(LINK+'/02  APM · B2','站厅与交接平台')
    for k,pt in [(-1,[270,-105]),(1,[333,-27])]:
        with terminal(k):

            path=[[-269,-91],[-278,-93],[-278,-106],[-252,-104]] if k<0 else [[324,-5],[341,-6],[341,-22],[328,-38]]
            D.slab('floor',pathbuf(local(k,path),9.2).buffer(4.8),B2-.045,.35)
            D.slab('plaster',pathbuf(local(k,path[1:]),11.2).buffer(5.8),B2+5.086,.5)
def connections():
    skybridge()
    apm()
