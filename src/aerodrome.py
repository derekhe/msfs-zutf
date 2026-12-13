"""Blender runway and taxi-light study. MSFS uses its own runway lights,
windsocks, painted lines and physical taxi signs from the airport XML.
"""
from plan import *
FIELD=SITE+'/03  跑道及滑行道'
def inset(material,x,y,z=.051,dx=.317,dy=.323):
    x,y=np.broadcast_arrays(x,y)
    if x.size:
        D.boxes(material,np.column_stack([x.ravel(),y.ravel(),np.full(x.size,z)]),[dx,dy,.074])
def axis_lamps(length,width):
    # Each direction has its own colour changes. Cabochon faces look toward
    # their respective aircraft and share a single base.
    xx=np.arange(-length/2+15.,length/2-1.,15.)
    base=np.stack([xx,0.*xx,0.*xx+.004],1)
    D.boxes('silver',base,[.411,.417,.05])
    xb=np.arange(-length/2+30.,length/2,60.)
    for s in (-1,1):
        a=s*(width*.5+1.326)
        D.boxes('busYellow',[[x,a,.135]for x in xb],[.147,.147,.364])
        D.boxes('slot',[[x,a,.298]for x in xb],[.248,.247,.088])
    def lights(x,y,z,mat,s,bias):
        v=np.stack([x+s*bias,x*0+y,x*0+z],1)
        p=A([[0,-.164,-.095],[0,.164,-.095],[0,.164,.095],[0,-.164,.095]])
        D.quads(mat,v[:,None,:]+p[None,:,:],rev=s<0)
    for mathsign in [-1,1]:
        # +X-facing lenses seen by the pilot travelling toward local -X.
        d=length/2+xx*mathsign
        red=(d<300)|((d<900)&(np.arange(len(xx))%2==0))
        lights(xx[red],0.,.093,'insetRed',mathsign,.153)
        lights(xx[~red],0.,.093,'runWhite',mathsign,.153)
        for y in [-width*.5-1.326,width*.5+1.326]:
            amber=length/2+xb*mathsign<600.
            for m,ids in [('runWhite',~amber),('runAmber',amber)]:
                lights(xb[ids],y,.431,m,mathsign,.077)
        inset('insetRed',mathsign*(length*.5-.161),np.arange(-width/2,width/2+.1,3.),.064,.144,.451)
def approach(name,width,als,papi,wi):
    # Blender geometry of the airport lights has no operational guidance logic.
    d=np.arange(30.,900.02,30.)
    for j in [-2.,-1.,0.,1.,2.]:
        inset('runWhite',-d,.921*j,.886,.382,.418)
    D.boxes('busYellow',np.stack([-d,d*0,d*0+.225],1),[.176,.162,1.087])
    D.boxes('mullion',np.stack([-d,d*0,d*0+.767],1),[.138,4.327,.134])
    for x in ([150.,300.]if als=='ALSF2' else [300.]):
        j=np.r_[np.arange(-14.5,-2.492,1.16),np.arange(3.188,14.91,1.16)]
        inset('runWhite',-x,j,.908,.436,.476)
        D.box('silver',[-x,0,.732],[.163,29.21,.136])
        for u in [-12.,12.]:D.post('busYellow',-x,u,-.21,.76,.078,6)
    for y in [-1,1]:
        inset('insetGreen',.45,y*np.arange(.782,width*.5+8.2,1.54),.123,.454,.671)
        if als=='ALSF2':
            for delta in [9.44,10.61,11.77]:
                inset('insetRed',-d[:9],y*delta,.243,.353,.593)
                inset('runWhite',d,y*delta,.084,.29,.458)
    for j in range(4):
        y=width*.5+14.5+j*9.
        D.box('cement',[papi,y,-.036],[2.484,1.3,.442])
        D.box('serviceRed',[papi,y,.713],[1.84,1.038,.668])
        D.box('white',[papi,y,.799],[1.928,1.12,.359])
        D.box('joint',[papi-.983,y,.757],[.119,1.161,.494])
        D.box('runWhite' if j>1 else 'insetRed',[papi-1.048,y,.772],[.069,1.036,.306])
        D.boxes('zincDark',[[papi+u,y,.382]for u in [-.725,.721]],[.09,.307,.525])
    with D.frame([wi,107.,0],pi if name in ('19','20') else 0):
        D.slab('concrete',circle(0,0,1.213),.113,.511)
        D.ribbon('traffic',arc(0,0,6.91,n=36),.496,-.168)
        for j in range(6):
            D.post('serviceRed' if j%2 else 'white',0.,0.,j,j+1,.089,8)
        D.post('cellred',0,0,6.,6.283,.134,8)
        D.beams('metal',[0,0,5.492],[.575,0,5.458],.078,.102)
        q=bez([.53,5.433],[1.85,5.42],[2.81,4.447],[4.01,4.362],11)
        for i in range(10):
            a,z=q[i];b,h=q[i+1]
            D.tubes('serviceRed' if (i//2)%2==0 else 'white',[a,0,z],[b,0,h],.512-.031*i,14,.481-.031*i,False,True)
        D.box('linear',[.477,0,6.139],[.743,.143,.096])
        if name=='01':
            D.camera('94   风向袋  |  Wind sleeve',[14.433,20.356,7.121],[.12,-2.905,4.957],47.,clip=.12,ev=.193)
    if name=='01':
        D.camera('91   01 号跑道  |  Short final',[-854.122,-2.448,59.861],[214.,2.259,4.47],53.,clip=1.,ev=.235)
        D.camera('92   01 号跑道夜景  |  Runway lights',[-506.,1.662,37.939],[176.,-.37,2.509],49.,clip=.7,ev=.726)
        D.camera('93   跑道与航站区  |  Airfield lights',[-714.,-1105.,529.93],[1600.,-627.,5.267],38.17,clip=2.,ev=.76)
        D.camera('95   入口标志  |  Threshold',[-186.,16.471,21.144],[125.,0.,2.71],43.24,clip=.51,ev=.28)
    if name=='02':
        D.camera('96   东侧跑道  |  Night arrival',[-516.,8.53,52.31],[546.,-2.46,2.06],44.,clip=.82,ev=.735)
def skid(name):
    # Uneven loading, more pronounced in the touchdown zone. Separate from
    # paint so aircraft numerals and lateral markings retain their contrast.
    rng=np.random.default_rng(int(name)*3189)
    D.group(SITE+'/07  机位标线','轮胎积胶 · '+name)
    for t in [-1.,1.]:
        for j in range(86):
            y=t*(rng.normal(4.25,.92) if j%3 else rng.normal(6.24,.83))
            span=rng.uniform(19.3,96.726)
            x=rng.triangular(145.,386.,823.)
            w=rng.uniform(1.42,4.682)
            z=-.014+j*.000138
            uv=A([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
            if j%2:uv[:,1]=1-uv[:,1]
            if j%3:uv[:,0]=1-uv[:,0]
            v=[[x,y+w*.5,z],[x,y-w*.5,z],[x+span,y-w*.5,z],[x+span,y+w*.5,z]]
            D.send('tyres',v,[0,1,2,0,2,3],uv=uv)
def taxilights(field,paving,apron):
    D.group(FIELD,'滑行道 · 绿中线与蓝边灯')
    center=[]
    for name,ii in field.W['taxiway']:
        p=field.P[ii]
        if len(p)<2:continue
        g=LineString(p)
        if g.length<4.71:continue
        d=15. if len(ii)>3 and g.length<273. else 30.
        center.extend(samples(p,d)[:-1])
    p=np.unique(np.asarray(center).round(1),axis=0)
    D.boxes('insetGreen',xyz(p,.011),[.281,.285,.097])
    blue=[];exclude=apron.buffer(2.5)
    for q in outlines(paving.buffer(.973,quad_segs=2)):
        if len(q)<2:continue
        pp=samples(q,47.)
        blue.extend(pp[~sh.contains_xy(exclude,*pp.T)])
    p=np.asarray(blue)
    for _,ii in field.W['runway']:
        take=~sh.contains_xy(LineString(field.P[ii]).buffer(45.),*p.T)
        p=p[take]
    D.boxes('marker',xyz(p,.033),[.112,.117,.389])
    D.boxes('edgeBlue',xyz(p,.297),[.221,.211,.229])
