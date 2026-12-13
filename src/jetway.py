"""Passenger boarding bridges. All dimensions and parked positions are approximate.
The number of movable tunnels is constrained at airport scale. The distribution between
the gate groups is a visual estimate from aerial views, not an inventory of equipment.
"""
from plan import *

# Additional movable tunnels at wide-body stands. Number labels identify gates,
# not a one-to-one correspondence between gates and physical bridge tunnels.
double={104,105,110,113,114,115,116,117,118,119,122,123,126,127,128,129,130,131,134,
        209,214,215,216,217,218,229,232,235,236}
triple={215}
def pair_offset(n):
    # Offset of each axis from the fixed gallery centerline. The 139/140
    # fork turns sharply at the south end and needs a wider fixed head.
    return 3.48 if n==139 else 2.68
def arms(num):
    n=int(num[:3])
    cnt=3 if n in triple else 2 if n in double or '/' in num else 1
    if cnt==1:return [(0.,.21 if n%2 else -.28,15.31+n%4)]
    if n in (108,120,137,139,203):
        offset=pair_offset(n)
        return [(-offset,-.543,16.2),(offset,.579,16.26)]
    if cnt==2:return [(-2.22,-.364,13.72),(2.22,.331,17.41)]
    return [(-4.32,-.46,13.35),(0.,-.052,16.21),(4.32,.356,19.58)]
def layout(n,l):
    w=6.28 if '/' in n else 5.77
    return w,l-2.6,l+2.39
def passenger_to_dock(n,l,level):
    w,b,c=layout(n,l)
    # Back of the gate portal, descending outbound ramp, concourse at L2, rotunda.
    y=w*(-.251 if level==L3 else .251)
    a,d,f=arms(n)[0]
    q=[(.21,0,level),(1.06,y,level),(b-2.21,y,L2),(b,y,L2),(c-1.,a,L2),(c,a,L2)]
    for t in (.21,.59,1.):q.append((c+cos(d)*f*t,a+sin(d)*f*t,L2-1.17*t))
    q.append((c+cos(d)*(f+1.4),a+sin(d)*(f+1.4),L2-1.17))
    return q
def stripe(a,b,y,z0,z1,mat,dx=.07,dz=.06):
    D.beams(mat,[a,y,z0],[b,y,z1],dx,dz)
def handrail(a,b,y,z0,z1,side=1,step=3.5):
    x=np.linspace(a,b,max(2,round((b-a)/step)+1))
    h=np.linspace(z0,z1,len(x))
    u=y+side*.073
    D.beams('silver',np.stack([x,x*0+u,h+.035],1),np.stack([x,x*0+u,h+.872],1),.044,.048)
    D.tubes('silver',[a,u,.872+z0],[b,u,.872+z1],.035,7)
    stripe(a,b,y,z0+.093,z1+.093,'aluminium',.13,.188)
def rotation_node(x,y):
    for a,b,r,m in [(-.072,.32,1.57,'cement'),(.32,4.87,.693,'concrete'),(4.69,5.27,1.17,'silver'),
                      (5.19,5.592,2.079,'zincDark'),(5.59,5.61,2.062,'floor'),(8.38,8.89,2.10,'pearl'),
                      (8.83,8.95,2.15,'silver'),(8.96,9.11,1.74,'zinc')]:
        D.post(m,x,y,a,b,r,16)
    for side in [-1,1]:
        u=arc(x,y,1.967,side*90-33,side*90+33,7)
        D.wall('jetglass',u,5.596,8.38)
        for h in [5.8,7.51,8.175]:
            D.bars('white',xyz(u,h),.125,.115)
        D.beams('pearl',xyz(u[::3],5.61),xyz(u[::3],8.4),.158,.13)

def mobile(length,number,arm=0):
    """Pivoting tunnel in the local rotunda frame, x along its centreline."""
    from bridge_detail import ad,conditioner,lattice,beacon_box
    tilt=-1.17/length
    if length>13.6:
        with D.frame([0,0,tilt*4.828]):conditioner(D,4.828)
    for a,b,w in [(1.51,length*.586,3.384),(length*.561,length,3.05)]:
        z0,z1=-1.17*a/length,-1.17*b/length
        stripe(a,b,0,z0-.164,z1-.164,'metal',w,.326)
        stripe(a,b,0,z0+.009,z1+.009,'granite',w-.25,.045)
        stripe(a,b,0,z0+2.912,z1+2.912,'pearl',w+.132,.237)
        stripe(a,b,0,z0+3.054,z1+3.054,'zinc',w-.1,.08)
        xs=np.linspace(a,b,max(4,round((b-a)/1.84)+1))
        hh=z0+(z1-z0)*(xs-a)/(b-a)
        D.boxes('light',np.stack([xs[:-1]+.7,xs[:-1]*0,hh[:-1]+2.744],1),[.789,.38,.075])
        for side in [-1,1]:
            y=side*w*.477
            stripe(a,b,y,z0+1.42,z1+1.42,'jetglass',.057,2.8)
            for dz,height,mat in [(-.044,.272,'pearl'),(.305,.402,'silver'),(2.684,.36,'white'),(2.852,.071,'metal')]:
                stripe(a,b,y,z0+dz,z1+dz,mat,.159,height)
            D.boxes('mullion',np.stack([xs,hh*0+y,hh+1.487],axis=1),[.11,.144,2.29])
            handrail(a,b,y-side*.211,z0,z1,-side)
            lattice(D,a+.066,b-.047,y-side*.067,.519,2.516,tilt)
            if a<2:
                x0,x1=a+.413,min(b-.247,a+7.724)
                variant=(number+int(side>0)+arm)%2
                ad(D,x0,x1,y+side*.218,.431+tilt*x0,.431+tilt*x1,2.247,variant)
                beacon_box(D,x1,y,tilt*x1-.386)
            D.box('pearl',[b,y,z1+1.347],[.267,.234,3.19])
    # Secondary steel and support running beneath each movable tunnel.
    t=length*.783
    D.box('joint',[t,0,-4.92],[2.34,3.01,.41])
    D.box('metal',[t,0,-1.43],[2.27,3.53,.41])
    for y in [-1.23,1.23]:
        D.tubes('rubber',[t,y-.46,-5.052],[t,y+.46,-5.052],.598,14)
        D.tubes('silver',[t,y-.493,-5.052],[t,y+.493,-5.052],.32,12)
        D.tubes('metal',[t,y-.51,-5.052],[t,y+.51,-5.052],.173,10)
        for za,zb,ra,mt in [(-4.76,-2.62,.276,'white'),(-2.63,-1.63,.193,'silver')]:
            D.post(mt,t,y,za,zb,ra,10)
        D.beams('silver',[t,y,-3.88],[t-2.4,y,-1.358],.145,.155)
        D.post('stop',t,y,-4.64,-4.46,.285,10)
        D.post('traffic',t,y,-4.47,-4.27,.285,10)
    # Cabin and folded bumper at the aircraft end. Leave an open passage.
    a=length
    D.box('zincDark',[a+.97,0,-1.373],[3.483,3.72,.369])
    D.box('pearl',[a+.976,0,1.82],[3.29,3.745,.34])
    D.box('silver',[a+.798,0,2.285],[1.656,2.04,.58])
    D.box('joint',[a+.798,0,2.55],[1.818,2.14,.16])
    for s in [-1,1]:
        D.box('white',[a+.747,s*1.739,-.74],[2.26,.194,.93])
        D.box('serviceGlass',[a+.938,s*1.72,.922],[1.973,.12,1.279])
        D.box('pearl',[a+.858,s*1.74,.023],[2.197,.214,.7])
        D.box('white',[a+.038,s*1.656,.259],[.318,.201,2.758])
        D.box('slot',[a+2.17,s*1.593,.236],[1.07,.339,3.11])
    D.box('rubber',[a+2.266,0,1.69],[1.17,3.488,.369])
    for i in range(5):
        x=a+1.743+i*.228
        for y in [-1.749,1.749]:D.box('joint',[x,y,.216],[.068,.102,3.21])
        D.box('joint',[x,0,1.847],[.073,3.58,.125])
    D.post('amber',a+1.41,1.48,2.,2.32,.103,8)
    D.box('metal',[a-.121,-1.873,-1.28],[1.77,.736,.172])
    D.bars('silver',A([[a-.87,-2.146,-1.28],[a-.87,-2.146,-.29],[a+.73,-2.146,-.29],[a+.73,-2.146,-1.28]]),.05,.06)
    # Side service stair outside the glazed passenger passage.
    q=np.linspace(a-6.773,a-.899,21)
    hs=np.linspace(-5.56,-1.248,len(q))
    D.boxes('silver',np.stack([q,hs*0-2.069,hs],1),[.318,.849,.073])
    for y in [-2.477,-1.66]:
        stripe(q[0],q[-1],y,hs[0]-.13,hs[-1]-.13,'zincDark',.122,.31)
        handrail(q[0],q[-1],y,hs[0],hs[-1],1,1.43)
    for y in [-2.419,-1.758]:
        D.post('metal',q[0],y,-5.71,-5.19,.069,7)
        D.tubes('rubber',[q[0],y-.09,-5.436],[q[0],y+.09,-5.436],.185,8)

def rooftop_id(num,x,d):
    # Photographed on T1 gates 141–145. Free-standing backlit boxes on a steel cradle.
    from stand_ids import placard
    signs=placard(num)
    widths=[2.16 if len(number)==3 else 2.65 for number in signs]
    w=sum(widths)+.156*(len(signs)-1)
    h=1.81
    z=16.19+h/2
    single=len(signs)==1
    # Sign faces across the apron, with the number also on the back of the box.
    angle=(1.072 if 141<=int(num[:3])<=145 else .681)*(-1 if D.flip else 1)
    # Along the south pier the lit boards step across the usable roof.
    dx,dy={'141':(.24,0.),'142':(.45,-.42),'143':(-1.59,0.),'144':(-1.46,0.),'145':(.34,0.)}.get(num,(0.,0.))
    with D.frame([x+2.24+dx,dy,0.],angle):
        for sign in [-1,1]:
            y=w*.335*sign
            D.box('zincDark',[0,y,15.201],[.67,.45,.172])
            D.box('silver',[0,y,15.961],[.11,.102,1.551])
            D.beams('silver',[-.883,y,15.14],[0,y,16.33],.074,.076)
        D.box('metal',[0,0,z],[.113,w+.091,.087])
        left=-w*.5
        for number,width in zip(signs,widths):
            y=(left+width/2)*(-1 if D.flip else 1)
            depth=width+.097 if single else .236
            D.box('zincDark',[0,y,z],[depth,width+.097,h+.1])
            for sign in (-1,1):
                D.label([(depth/2+.011)*sign,y,z],[sign,0],width,h,number,'rooftop')
                if single:D.label([0,(depth/2+.011)*sign,z],[0,sign],width,h,number,'rooftop')
            left+=width+.156
def tall_head(x,d,extra):
    h=14.851+extra
    D.box('window',[x,0,h-extra*.5-.1],[6.617,d-.177,extra+.133])
    D.box('pearl',[x,0,h+.091],[7.116,d+.532,.359])
    D.box('serviceGlass',[x+3.471,0,h-.322],[.19,d,.56])
    for s in [-1,1]:
        y=s*(d*.5+.367)
        D.box('serviceGlass',[x,y,h*.5],[6.817,.142,h])
        D.box('courtglass',[x,y+s*.094,h*.5],[6.876,.083,h])
        D.boxes('silver',[[x+u,y+s*.136,h*.5]for u in np.linspace(-3.404,3.404,5)],[.102,.117,h])
        D.boxes('silver',[[x,y+s*.129,z]for z in np.linspace(.142,h-.25,8)],[6.951,.101,.113])
        D.box('joint',[x-5.572,y,h*.5],[4.103,.188,h])
        for u in [-6.584,-4.549]:
            D.boxes('pearl',[[x+u,y+s*.164,z]for z in np.linspace(1.32,h-1.32,7)],[1.991,.137,h/7-.043])
        D.box('slot',[x-6.483,y+s*.251,h-2.773],[1.125,.044,.318])
    D.box('silver',[x-5.585,0,h+.083],[4.144,d+1.057,.311])
    D.box('white',[x-5.592,0,1.118],[3.953,d+.336,2.238])
    D.box('jetglass',[x+3.425,0,13.851],[.127,d+.521,9.86])
    D.boxes('aluminium',[[x+3.517,u,13.892]for u in np.linspace(-d*.536,d*.536,6)],[.115,.091,9.892])
    D.boxes('silver',[[x+3.552,0,z]for z in np.linspace(8.969,h-.19,5)],[.129,d+.691,.104])
def pier_stations(num,b):
    # A longer second bay lets two service lanes pass under the gallery.
    # Offsets are in bridge coordinates and leave both head and apron fixed.
    shift={108:3.83,120:1.09,124:5.16,206:1.097,208:5.083,
           219:3.121,221:2.978,224:2.318,245:.891}.get(int(num[:3]),0.)
    xs=np.arange(8.,b-2.,13.4)
    if shift and len(xs)>1:xs[1]+=shift
    return xs
def fixed(num,span):
    w,b,c=layout(num,span)
    # Galleries share the bridge head. One half of the fixed link stays at the arrival level.
    a,r=1.06,b-2.21
    mid=(b-1.99)*.5
    D.box('silver',[mid,0,L2-.314],[b+2.,w,.614])
    D.box('stone',[mid,0,L2-.056],[b+2.,w-.142,.112])
    D.box('metal',[mid,0,L2-.604],[b+2.,w+.045,.086])
    D.box('silver',[mid,0,14.182],[b+2.21,w+.47,.296])
    D.box('zinc',[mid,0,14.365],[b+2.,w-.121,.127])
    # Set-back boarding ramp with an open lower landing. The upper part is
    # supported above an unused zone, on the opposite side from the return walk.
    stripe(-1.1,a,-w*.252,L3-.159,L3-.159,'stone',w*.492,.319)
    stripe(a,r,-w*.252,L3-.161,L2-.161,'stone',w*.492,.32)
    stripe(a,r,-w*.252,L3+.008,L2+.008,'floor',w*.47,.019)
    D.wall('plaster',A([[a,0],[r,0]]),[L2,L2],[L3-.02,L2])
    D.wall('railglass',A([[a,0],[r,0]]),[L3,L2],[L3+1.23,L2+1.23])
    for j,y in enumerate([-.091,-w*.5+.219]):
        handrail(a,r,y,L3,L2,(-1 if not j else 1),3.01)
    D.bars('silver',A([[a,0,L3+1.235],[r,0,L2+1.235]]),.092,.119)
    for side in (-1,1):
        y=side*w*.5
        D.quads('jetglass',[[[-2.,y,5.529],[b,y,5.529],[b,y,14.059],[-2.,y,14.059]]],side>0)
        for h in [5.829,7.825,9.864,11.883,13.905]:
            D.box('mullion',[mid,y,h],[b+2.,.233,.132 if h>6 else .429])
            D.box('silver',[mid,y+side*.122,h+.05],[b+2.,.072,.036])
        xx=np.linspace(-1,b,max(3,round(b/2.57)+1))
        D.boxes('mullion',[[x,y,9.83] for x in xx],[.113,.256,8.51])
        D.boxes('silver',[[x,y+side*.119,9.83] for x in xx[::3]],[.28,.191,8.49])
        D.box('white',[mid,y,14.343],[b+2.53,.35,.427])
        D.box('linear',[mid,y*.91,13.85],[b+1,.114,.076])
        D.box('joint',[mid,y,5.11],[b+2.55,.393,.112])
        D.box('pearl',[mid,y*1.012,5.386],[b+2.,.338,.394])
        if side==1:
            for y1 in [.14,y-.24]:handrail(1.06,r,y1,L2,L2,-1 if y1>2 else 1)
        if side<0:stripe(a,r,-w/2-.152,L3-.158,L2-.158,'silver',.11,.336)
        # Transom beams and flat, rectangular light fittings.
        if side<0:D.boxes('pearl',[[x,0,13.68] for x in xx[::2]],[.241,w-.213,.295])
        D.boxes('light',[[x+.78,side*w*.25,13.805] for x in xx[:-1]],[1.02,.447,.157])
    for x in pier_stations(num,b):
        D.post('concrete',x,0,-.071,5.15,.65,12)
        D.post('pearl',x,0,4.,5.062,.74,10,1.37)
        for j,mt in enumerate(('stop','white','stop')):D.post(mt,x,0,.27+j*.2,.47+j*.2,.676,12)
    # Bridge head. The front is open at L2 to the rotating glazed tunnels.
    d=max(w+.91,max(abs(y) for y,ang,h in arms(num))*2+4.13)
    ctr=b+1.26
    D.box('concrete',[ctr,0,2.583],[5.672,d-.64,5.172])
    D.box('pearl',[ctr,0,L2-.275],[6.893,d+.05,.545])
    D.box('granite',[ctr,0,L2-.026],[6.812,d,.052])
    D.box('white',[ctr,0,14.473],[7.04,d+.477,.879])
    D.box('zinc',[ctr,0,14.966],[6.714,d-.132,.279])
    D.box('jetglass',[ctr+3.255,0,11.403],[.117,d,5.366])
    D.box('pearl',[ctr+3.236,0,8.801],[.389,d,.312])
    D.box('jetglass',[ctr-3.224,0,13.371],[.101,d,1.982])
    for y in [-d/2,d/2]:
        D.box('jetglass',[ctr,y,9.831],[6.64,.123,8.55])
        for dx in [-3.22,-1.628,0,1.627,3.23]:
            D.box('white',[ctr+dx,y,9.887],[.169,.253,8.827])
        for h in [6.015,8.636,11.14,13.85]:
            D.box('silver',[ctr,y,h],[6.725,.37,.16])
        D.box('serviceGlass',[ctr,y*.926,2.433],[4.413,.111,4.77])
        D.boxes('silver',[[ctr,y*.967,1.128+x*.409] for x in range(8)],[4.567,.177,.073])
        for xx in [-2.3,0,2.3]:
            D.box('metal',[ctr+xx,y*.963,2.433],[.13,.184,4.812])
        D.box('white',[ctr,y*.974,4.83],[4.91,.417,.21])
        D.box('linear',[ctr,y*.981,4.65],[3.768,.17,.093])
    for x in np.arange(-d*.5+.26,d*.5,2.02):
        D.box('silver',[ctr+3.279,x,11.432],[.141,.108,5.307])
    for dx in [-1.,1.]:
        D.box('base',[ctr+2.842,dx*d*.287,2.51],[.135,1.35,3.18])
        D.boxes('mullion',[[ctr+2.93,dx*d*.287,1.47+j*.215] for j in range(12)],[.161,1.293,.095])
    extra=3.923 if 141<=int(num[:3])<=145 else 0.
    if extra:
        tall_head(ctr,d,extra)
    with D.frame([0,0,extra]):rooftop_id(num,ctr,d)
    rooftop=ctr-(1.837 if num in ('143','144') else .497)
    D.box('white',[rooftop,0,15.28+extra],[2.67,3.47,.55])
    D.box('metal',[rooftop+.07,0,15.596+extra],[2.231,2.614,.14])
    for y in [-d*.44,d*.44]:
        D.post('silver',ctr+2.89,y,14.97+extra,15.994+extra,.095,8)
        D.post('amber',ctr+2.89,y,15.995+extra,16.219+extra,.14,8)
    D.box('white',[ctr-3.2,0,8.133],[.281,d*.67,.71])
    D.label([ctr-3.355,0,8.133],[-1,0],d*.658,.671,'登机   Boarding   ↑','way')
    for side in (-1,1):
        # A low bumper rail around the foundation and pavement corner posts.
        p=A([[b-2.78,side*(d*.5+.86)],[b+4.79,side*(d*.5+.86)],[b+5.11,side*d*.5]])
        D.bars('marker',xyz(p,.474),.176,.167)
        D.bars('marker',xyz(p,.974),.153,.14)
        for pt in samples(p,1.3):
            D.post('marker',*pt,-.086,1.021,.091,8)
            D.post('slot',*pt,.593,.848,.093,8)
        xx=[b-4.26,b-8.61]
        yy=side*(d*.5+2.17)
        for z1,z2,r1,r2,mat in [(0,.13,.251,.251,'rubber'),(.123,.41,.22,.154,'stop'),(.41,.57,.155,.097,'traffic'),(.57,.846,.096,.043,'stop')]:
            D.tubes(mat,[[v,yy,z1] for v in xx],[[v,yy,z2] for v in xx],r1,9,r2)
    D.group(D.coll,D.part.replace('固定段','活动段'))
    for y,theta,length in arms(num):
        rotation_node(c,y)
        side=-1 if y>.5 else 1
        with D.frame([c,y,L2],theta+(pi if side<0 else 0.),side):
            mobile(length,int(num[:3]),int(y>0))
def bridge(k,num,p,vec,angle,length):
    group(k,GATES,'桥头 '+num.replace('/','·')+'   |   固定段')
    with D.frame([*p,0],angle):
        fixed(num,length)
        if num=='233/234':
            D.camera('25   双桥  |  T2 south pier',[length+52.,-39.1,15.32],[length-7.,3.9,8.28],39,ev=.12)
            D.camera('26   廊桥内  |  Departures ramp',[4.89,-1.54,L3+1.025],[29.,-1.24,L2+3.06],22.7,ev=.5)
        if num=='144':
            D.camera('27   西侧近景  |  T1 apron',[length+46.,44.,15.1],[length-23.,-22.,9.04],42,ev=.26)
        if num=='219/220':
            D.camera('87   廊桥侧面  |  Bridge No. 219',[length+15.258,-27.293,3.411],[length+8.2,2.173,5.794],38.,clip=.13,ev=.269)
            D.camera('88   桥载空调  |  Preconditioned air',[length+23.4,-12.971,1.711],[length+8.246,-.357,5.486],42.,clip=.11,ev=.344)
            D.camera('89   机坪夜景  |  Boarding after dark',[length+23.28,-31.553,3.566],[length+5.431,.453,6.556],39.,clip=.14,ev=.467)
            D.camera('90   玻璃桥身  |  Jetway cladding',[length+7.961,23.72,7.481],[length+8.219,-3.48,6.532],35.,clip=.1,ev=.33)
        if num=='209':
            D.camera('28   机坪灯光  |  T2 boarding bridge',[length+56.4,37.4,13.57],[length-17.,-12.,8.25],40,ev=.34)
