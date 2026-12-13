"""Landside infrastructure and landscape. Secondary massing, based on exterior views."""
from plan import *
from envelope import door_data
import random
RAND=random.Random(8193)
def vehicle(x,y,z,ang=0,van=False):
    paint=RAND.choice(['carBlue','carWhite','carWhite','carBlack','cabGreen','carRed','carBlack'])
    def outline(h,rear,nose,r,soft=.42):
        arc=[(nose,0),(nose-.028,r*.59),(nose-.101,r*.84),(nose-.267,r*.962),(nose-soft,r),
             (nose-1.,r*1.012),(-.55,r*1.015),(rear+soft,r),(rear+.181,r*.953),(rear+.054,r*.768),(rear,0)]
        arc=arc+[(a,-b) for a,b in arc[-2::-1]]
        return xyz(arc,h)
    def skin(m,rows,top=False):
        D.grid(m,rows,True,True)
        if top:
            ring=rows[-1][:-1]
            D.send(m,ring,[[0,i,i+1] for i in range(1,len(ring)-1)])
    with D.frame([x,y,z],ang):
        taxi=paint=='cabGreen'
        paint='carWhite' if van else paint
        waist=1.051 if van else .939
        skin('rubber',[outline(.208,-2.15,2.16,.81),outline(.29,-2.28,2.276,.888)],True)
        skin(paint,[outline(.281,-2.27,2.241,.856),outline(.38,-2.332,2.329,.907),
                    outline(.71,-2.317,2.306,.938),outline(.817,-2.237,2.248,.925),
                    outline(waist,-2.159,1.773,.862)],True)
        if van:
            pane=[outline(waist,-2.124,1.632,.871),outline(1.808,-2.081,.778,.821),outline(1.92,-2.,.608,.793)]
        else:
            pane=[outline(waist,-1.987,1.528,.841),outline(1.408,-1.43,.709,.729),outline(1.469,-1.287,.479,.696)]
        skin('autoGlass',pane)
        top=pane[-1]
        skin('carWhite' if taxi else paint,[top,top*[.963,.927,1]+.062*Z,top*[.82,.64,1]+.098*Z],True)
        for i in [3,6,8,12,14,17]:
            D.bars(paint if i not in [6,14] else 'rubber',A([a[i] for a in pane]),.075,.083)
        D.bars('silver',pane[0],.027,.024)
        D.box('slot',[2.323,0,.514],[.061,.96,.245])
        D.box('metal',[-2.305,0,.735],[.054,1.08,.062])
        for s in [-1,1]:
            D.box('linear',[2.247,s*.564,.73],[.075,.51,.115],-.27*s)
            D.box('tailLamp',[-2.269,s*.59,.73],[.117,.514,.155],.23*s)
            D.box('silver',[-.749,s*.935,.782],[.188,.035,.046])
            D.box(paint,[.895,s*.951,waist+.07],[.176,.29,.121],-.15*s)
            D.box('mirror',[.805,s*.974,waist+.082],[.028,.227,.09],-.15*s)
            D.box('blue',[s*2.354,0,.527],[.019,.43,.134])
            for a in [-1.431,1.423]:
                D.tubes('rubber',[a,s*.742,.332],[a,s*.99,.332],.338,14)
                D.tubes('silver',[a,s*.993,.332],[a,s*1.002,.332],.209,12)
                D.tubes('metal',[a,s*1.003,.332],[a,s*1.008,.332],.123,10)
        if taxi and not van:D.box('linear',[-.319,0,1.646],[.26,.56,.16])
def trees(p,scale=1.,base=0,seed=752):
    """Grouped asymmetric lobed tree crowns. Keep site vegetation affordable in Solid view."""
    p=np.asarray(p)
    if not len(p):return
    rand=np.random.default_rng(seed)
    n=len(p);h=rand.uniform(4.2,9.,n)*scale
    D.tubes('bark',xyz(p,base),xyz(p,base+h*.69),h*.016,7,h*.007)
    a=np.arange(8)*TAU/8
    lat=np.linspace(-pi/2+.19,pi/2-.21,6)
    xx=np.cos(lat[:,None])*np.cos(a)
    yy=np.cos(lat[:,None])*np.sin(a)
    zz=np.broadcast_to(np.sin(lat)[:,None],xx.shape)
    ref=np.stack([xx,yy,zz],axis=-1).reshape(-1,3)
    tri=[]
    for j in range(5):
        for t in range(8):
            m=j*8+t;r=j*8+(t+1)%8;tri.extend([m,r,r+8,m,r+8,m+8])
    for i in range(1,7):tri.extend([0,i+1,i,40,40+i,41+i])
    tri=np.asarray(tri,dtype=int)
    hue=rand.choice(4,n,p=[.30,.47,.19,.04])
    for i in range(4):
        idx=hue==i;l=idx.sum()
        if not l:continue
        for q in range(2):
            amp=(.139 if q==0 else .104)*h[idx]
            mid=xyz(p[idx]+rand.normal(size=(l,2))*amp[:,None]*.29,base+h[idx]*(.725-.12*q))
            pts=mid[:,None,:]+ref[None,:,:]*amp[:,None,None]*rand.uniform(.775,1.27,(l,48,1))
            D.send('tree'+str(i+1),pts,np.arange(l)[:,None]*48+tri,True)
    from planting import canopy
    canopy(p,h,base,rand)
def hotel():
    from hotel import joyhub
    joyhub()
def parking():
    from terraces import center,terraces,lightwell
    top=14.12
    D.group(CITY+'/02  GTC','铁路上盖 · 天光中庭')
    base=Polygon([(-127,-27),(127,-27),(139,40),(110,48),(88,67),(69,102),(69,322),(-69,322),(-69,102),(-88,67),(-110,48),(-139,40)])
    base=base.difference(rect(54.,91.,76.,309.)|rect(-76.,91.,-54.,309.))
    D.slab('turf',base-lightwell(),top,1.63,'pearl','soffit')
    for p in outlines(base):
        cut=LineString(p).difference(rect(-150.,-6.4,150.,32.)|rect(-5.618,-27.51,5.618,-26.49))
        for segment in sh.get_parts(cut):
            D.wall('facade',np.asarray(segment.coords),.0,12.6)
        pp=samples(p,4)
        pp=pp[(abs(pp[:,0])<115.)|(pp[:,1]<-6.4)|(pp[:,1]>32.)]
        pp=pp[(abs(pp[:,0])>5.615)|(abs(pp[:,1]+27.)>.46)]
        D.tubes('white',xyz(pp,0),xyz(pp,12.81),.216,8)
    D.wall('facade',[[-5.62,-27.],[5.62,-27.]],0.,L2-.092)
    D.wall('facade',[[-5.62,-27.],[5.62,-27.]],9.992,12.63)
    from interchange import entrance
    entrance(base)
    D.group(CITY+'/02  GTC','陆侧联通廊  |  上层走道')
    for s in [-1,1]:
        D.box('stone',[s*162.,13.,L2-.63],[106.,40.,1.24])
        D.box('plaster',[s*160.,13.,L2+5.48],[94.,42.,1.05])
        D.box('facade',[s*160.,33.,L2+2.44],[84.,.23,4.9])
        D.box('facade',[s*160.,-7.,L2+2.44],[84.,.23,4.9])
    center(base)
    D.box('pearl',[0,317,13.65],[323.,18.,1.37])
    D.box('window',[0,320.7,9.22],[320.1,10.43,7.62])
    D.box('silver',[0,325.81,5.52],[320.5,.62,.61])
    D.box('linear',[0,325.97,12.56],[320.7,.241,.094])
    xx=np.arange(-159.29,159.9,2.87)
    D.boxes('white',[[x,326.,9.22] for x in xx],[.176,.293,7.6])
    D.boxes('concrete',[[x,320.7,2.64]for x in xx[::5]],[1.03,3.49,5.6])
    D.boxes('jointRoof',[[x,317.,14.355] for x in xx],[.112,17.96,.047])
    D.box('metal',[0,326.22,9.44],[19.25,.222,2.85])
    D.label([0,326.351,9.44],[0,1],18.83,2.64,'交通中心   GTC  |  Ground Transportation Center','metro')
    for s in [-1,1]:
        D.group(CITY+'/02  GTC',('P1' if s<0 else 'P2')+'  |  绿色停车楼')
        with D.frame([0,0,0],0,s):
            poly=corner(Polygon([(70,88),(144,88),(168,220),(168,279),(155,314),(70,314)]),6)
            for i in range(4):
                z=3.52*(i+1)
                D.slab('turf' if i==3 else 'asphalt',poly,z,.84,'stone')
                for a in outlines(poly):
                    p=samples(a,7.5)
                    D.tubes('cement',xyz(p,z-3.59),xyz(p,z-.55),.363,8)
                    D.bars('metal',xyz(a,z-1.65),.325,.294)
                    D.bars('pearl',xyz(a,z-.14),.72,.58)
            terraces(poly,s,trees)
    D.group(CITY+'/02  GTC','交通中心  |  到达交汇厅')
    for x in (-104,104):
        D.label([x,10,L2+3.48],[1 if x>0 else -1,0],14.,1.64,'交通中心   GTC  ↓|Railway    ·    Metro    ·    Parking','metro')
        D.box('metal',[x,10,L2+3.48],[.19,14.25,1.89])
    for x in [-110,-66,-22,22,66,110]:
        for y in [-11,29]:D.post('white',x,y,-.05,13.38,.65,15)
    for y in [-4,24]:
        for i in [1,-1]:
            D.box('linear',[0,y+i*.085,12.34],[243.,.165,.125])


def flyover_lights(p,z,t,n,width):
    # A single arm cantilevers over traffic from the parapet. Use the outside
    # edge at the entry/exit interchange and a short warm under-rail strip.
    if width<14.:return
    for j in range(5,len(p)-5,9):
        if abs(p[j,0])>143 and -186<p[j,1]<231:continue
        side=1. if abs(p[j,1])<306 else (1. if p[j,0]*n[j,0]>0 else -1.)
        v=n[j]*side
        q=p[j]+v*(width*.5-.068);h=z[j]
        a=atan2(v[1],v[0])
        with D.frame([*q,h],a):
            D.post('silver',0,0,.01,8.256,.132,9,.065)
            D.post('slate',0,0,1.06,1.73,.14,10)
            D.beams('silver',[0,0,7.887],[-1.563,0,8.583],.107,.112)
            D.box('slate',[-2.057,0,8.568],[1.384,.381,.166])
            D.box('linear',[-2.106,0,8.478],[1.174,.305,.069])
            D.light('夜景 · 高架道灯',[-2.064,0,8.334],[-5.33,0,.02],736.,3.26,(1.,.613,.386),1.69)

def road(path,z,width=14.,lanes=3,plinth=True,vehicles=True,posts=True,barrier=True):
    p=samples(np.asarray(path),3.85);t=tangents(p);n=normal(t)
    z=np.broadcast_to(z if not callable(z) else z(p),len(p))
    D.ribbon('asphalt',p,width,z)
    if plinth:D.ribbon('concrete',p,width,z-1.52)
    for side in [-1,1]:
        a=p+n*side*width*.5
        if plinth:D.wall('cement',a,z-1.53,z+.02)
        if barrier and (barrier!='inside' or side==1):
            D.bars('concrete',xyz(a,z+.32),.44,.76)
            D.rail('silver',xyz(a,z+1.07),.069,6)
            D.beams('metal',xyz(a[::2],z[::2]+.55),xyz(a[::2],z[::2]+1.07),.106,.11)
        D.ribbon('traffic',p,.164,z+.012,side*(width*.5-.65))
    for i in range(1,lanes):
        a=p+n*(i/lanes-.5)*(width-.8)
        D.beams('traffic',xyz(a[:-1:2],z[:-1:2]+.012),xyz(a[1::2],z[1::2]+.012),.156,.009)
    if plinth and posts:
        flyover_lights(p,z,t,n,width)
        a=p[4::8];h=z[4::8]
        ok=h>1.8
        D.tubes('concrete',xyz(a[ok],-.06),xyz(a[ok],h[ok]-1.34),1.28,12,1.67)
        D.tubes('cement',xyz(a[ok],h[ok]-3.18),xyz(a[ok],h[ok]-1.39),1.66,12,3.02)
    if vehicles:
        for j in range(4,len(p)-3,5):
            if RAND.random()<.58:continue
            q=p[j]+n[j]*(RAND.choice([0,1,-1])*3.35)
            vehicle(*q,z[j]+.05,atan2(t[j,1],t[j,0]),RAND.random()<.16)

def viaduct():
    D.group(CITY+'/03  高架','落客平台与双匝道')
    from fleet import car
    for k in [-1,1]:
        with terminal(k):
            from kerb import deck
            deck(k,car)
    for j,(u,width) in enumerate([(187,18.),(164,13.)]):
        p=site(1,[[u,-197],[u,0],[u,198]])
        ax,ay=p[0];bx,by=p[-1]
        r=95-j*12
        ya=-271+j*26
        # Smoothly connect both drop-off decks via the hotel loop.
        q=bez([ax,ay],[ax-7,ay-41],[ax-.34*r,ya],[ax-r,ya],31)
        curve=join(q,np.linspace(q[-1],q[-1]*[-1,1],15),q[::-1]*[-1,1])
        road(curve,L4+.066+j*.24,width,4-j)
        for k in [-1,1]:
            D.group(CITY+'/03  高架',('T1' if k<0 else 'T2')+' · 车行环路')
            a=np.array(p)*[k,1]
            if j==1:road(a,L4+.066+j*.24,width,4-j,posts=False)
            # Align the entrance bend and the two straights with the mapped trunk roads.
            x0=224 if k<0 else 229
            x1=212 if k<0 else 216
            path=spline([(bx,by),(bx+9.,by+74),(x0-j*26,393),(x1-j*25,511),
                       (173-j*21,619),(123-j*20,699),(76-j*16,758),(42-j*18,835),(35-j*20,914),(35-j*20,993)],6.2)
            road(path*[k,1],lambda p:(L4+.066+j*.24)*(1.-ease((p[:,1]-301)/528))+.21*ease((p[:,1]-301)/528),width,4-j)
            lowpath=spline([(135,4),(154,86),(183,271),(209,384),(201,490),(170,605),(123,683),(77,767),(61,838),(54,965)],8)
            if j==1:road(lowpath*[k,1],.09,15,4,False,True,False,False)
    D.group(CITY+'/03  高架','灯杆与导向架')
    for k in [-1,1]:
        with terminal(k):
            for i in range(-172,196,35):
                D.post('silver',156,i,L4,L4+9.2,.105,8,.075)
                D.box('metal',[157.3,i,L4+9.25],[2.84,.21,.19])
                D.box('linear',[158.1,i,L4+9.14],[1.43,.235,.065])
                D.light('夜景 · 道灯',[158.,i,L4+9.05],[167.,i,L4],863,3.,(1,.717,.38))
            for i in range(-180,190,29):
                z=32-6.3*(i/212)**2
                D.light('夜景 · 檐下',[wallfront(i)-16.,i,z],[wallfront(i)-8.,i,L4],1995.,11.,(1,.806,.592),6.)
                D.light('夜景 · 入口',[wallfront(i)+11.,i,z],[wallfront(i)+5.,i,L4],1539.,9.,(.657,.89,1.),5.)
                x=land(i)
                D.light('夜景 · 北斗',[x+13,i,z+7.4],[x+28,i,z+2.9],987.,5.,(.068,.451,1.),30.)
            for v in [-181,186]:
                for u in [165,193]:
                    D.post('silver',u,v,L4,L4+7.94,.13)
                D.box('silver',[179,v,L4+7.66],[28.,.41,.43])
                D.box('green',[179,v,L4+6.64],[13.2,.25,2.23])
                D.label([179,v-k*.16,L4+6.64],[0,-k],13.,2.13,'↑   '+tn(k)+'  出发    Departures  |  停车楼    Parking   ↗','metro')
def landscape():
    from forecourt import garden
    garden()
    D.group(CITY+'/04  迎宾景观','双酒店 · 外庭')
    D.slab('grass',rounded(0,-125,231,231,93),.18,.24)
    from relief import terrain
    terrain()
def urban():
    hotel()
    parking()
    viaduct()
    landscape()
