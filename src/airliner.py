"""A fictional 37.5 m twinjet for the standalone bridge fit and apron studies.
It is never exported to the game. Positive X runs from the nose to the tail.
"""
from modelkit import *
stations=A([[-18.738,.003,-.608],[-18.66,.155,-.6],[-18.494,.279,-.574],[-18.241,.407,-.517],
            [-17.993,.486,-.471],[-17.56,.569,-.39],[-16.992,.671,-.258],[-16.542,.804,-.165],
            [-15.851,.895,-.062],[-15.216,.955,-.018],[-14.18,.995,0],[-13.416,1,0],[9.96,1,0],
            [11.074,.983,.037],[12.53,.911,.149],[14.571,.701,.41],[16.737,.398,.737],[18.443,.139,1.054],
            [18.711,.084,1.058],[18.755,.078,1.069]])
bodycurve=PchipInterpolator(stations[:,0],stations[:,1:],axis=0)
def ring(x,r,zc,cy=0.,count=49,vertical=1.):
    a=np.linspace(-pi,pi,count)
    return np.column_stack([x+0*a,cy+r*np.cos(a),zc+r*vertical*np.sin(a)])
def on(p,s,depth=.011):
    # Map fuselage surface details in developed side elevation.
    x,h=A(p).T
    r,d=bodycurve(x).T
    y=1.938*np.sqrt(np.maximum(0,r*r-((h-d-3.86)/2.043)**2))
    return np.stack([x,(y+depth)*s,h],axis=1)
def patch(m,p,s,mat,trim=None,radius=.015,depth=.014):
    pts=on(p,s,depth)
    if np.linalg.norm(pts[0]-pts[-1])>.001:pts=np.vstack([pts,pts[0]])
    v=np.vstack([pts[:-1],on([np.mean(pts[:-1,::2],axis=0)],s,depth+.004)[0]])
    i=np.arange(len(pts)-1)
    if mat:m.send(mat,v,np.c_[i,(i+1)%len(i),i*0+len(i)])
    if trim:m.rail(trim,pts,radius,6)
def pressurised(m,mode):
    # A continuous elliptical shell with champagne pinstripes and an
    # asymmetric double sweep. Its proportions follow the reference cabin.
    q=np.unique(np.hstack([stations[:,0],np.linspace(-18.727,-13.431,39),np.linspace(9.8,18.631,27)]))
    rows=[ring(x,1.938*r,3.86+d,0,73,2.043/1.938)for x,(r,d)in zip(q,bodycurve(q))]
    m.grid('carWhite',rows,True,True)
    m.tubes('joint',[18.678,0,4.927],[18.767,0,4.927],.138,14)
    m.tubes('slot',[18.754,0,4.927],[18.772,0,4.927],.11,14)
    for x in [-16.971,-14.87,10.312,13.349]:
        r,d=bodycurve(x)
        m.rail('base',ring(x,1.938*r+.006,3.86+d,0,61,2.043/1.938),.007,4)
    for side in [-1,1]:
        xx=np.linspace(-18.415,16.015,139)
        h=3.341+(np.clip(xx-3.544,0,14)/11.7)**2*1.612
        for j,(c,lo,hi)in enumerate([(mode,-.133,.161),('brass',.208,.293),('silver',-.197,-.172)]):
            borders=[on(np.column_stack([xx,h+dz]),side,.016) for dz in (lo,hi)]
            m.strip(c,*borders,rev=side>0,sm=True)
        for x in np.arange(-10.86,11.822,.712):
            if -.661<=x<=1.571 or 9.71<x<11.48:continue
            a=np.linspace(0,2*pi,19)
            # Rounded rectangular cabin glazing.
            window=np.c_[x+.149*np.sign(np.cos(a))*abs(np.cos(a))**.807,
                         4.486+.213*np.sign(np.sin(a))*abs(np.sin(a))**.775]
            patch(m,window,side,'autoGlass','pearl',.019,.019)
        for k,x in enumerate([-12.75,-.416,.682,10.48]):
            w=1.105 if k in(0,3)else .836
            z=4.459 if k in(0,3)else 4.328
            l=1.964 if k in(0,3)else 1.458
            q=rounded(x,z,w,l,.154)
            for r,c in [(.014,'metal'),(.053,'pearl')]:
                pts=A(q.buffer(r,quad_segs=3).exterior.coords)
                patch(m,pts,side,None,c,.011,.026)
            q=rounded(x,4.536,.223,.294,.083)
            patch(m,q.exterior.coords,side,'window','aluminium',.017,.021)
            patch(m,[(x-.289,4.137),(x+.024,4.162),(x+.012,4.227),(x-.281,4.213)],side,'silver','metal',.008,.028)
            m.rail('carRed',on([[x-.267,4.22],[x-.217,4.321],[x-.1,4.35]],side,.021),.013,5)
            m.rail('metal',on([[x-w*.48,z-l/2],[x+w*.48,z-l/2]],side,.039),.022,5)
        for x in [-8.712,7.931]:
            q=A(rounded(x,2.871,2.019,1.201,.106).exterior.coords)
            if side>0:patch(m,q,side,None,'base',.011,.023)
        # Cockpit windscreen, defined on the elliptical section so the frames
        # follow the radome without projecting through the skin.
        for k in range(3):
            curve=[]
            for j in range(15):
                t=j/14.
                row=[]
                for level in np.linspace(0.,1.,5):
                    if k==0:
                        u=.025+t*(1.122-.21*level)
                        x=-17.534+.667*level+(1.367+.31*level)*(1.-cos(u))
                        r,d=bodycurve(x)
                        pt=[x,(1.938*r+.022)*sin(u)*side,3.86+d+(2.043*r+.024)*cos(u)]
                    else:
                        # Adjacent sidelights follow the same loft. The outer
                        # windshield edge stays fixed at each section.
                        u=1.147-.21*level
                        x0=-17.534+.667*level+(1.367+.31*level)*(1.-cos(u))
                        r,d=bodycurve(x0)
                        z0=3.86+d+(2.043*r+.024)*cos(u)
                        f=(k-1+t+.047*k)/2.11
                        x=x0+f*(-14.886-x0)
                        z=z0*(1.-f)+f*(4.181+level*.644)
                        pt=on([[x,z]],side,.023)[0]
                    row.append(pt)
                curve.append(row)
            curve=A(curve)
            m.grid('autoGlass',curve,side>0,True)
            m.rail('rubber',np.vstack([curve[:,0],curve[-1,1:-1],curve[::-1,-1],curve[0,-2::-1]]),.019,6)
        # Exterior antennas and static lines.
        m.rail('metal',on([[-16.497,3.324],[-16.26,3.06],[-16.055,3.048]],side,.038),.024,5)
        m.tubes('silver',[-15.394,.983*side,2.409],[-15.621,1.15*side,2.365],.025,5,.014)
    for a in (-9.14,6.745):
        m.beams('pearl',[a,0,5.882],[a+.156,0,6.216],.047,.18)
    m.post('beacon',-3.27,0,5.881,5.989,.103,12,.059)
def wing(m,s,tip,steps,thickness=.86,paint='pearl',edge=True):
    # Rounded leading edge to sharp trailing edge, with a shallow camber.
    t=.5-.5*np.cos(np.linspace(0,pi,33))
    h=.2969*np.sqrt(t)-.126*t-.3516*t*t+.2843*t**3-.1036*t**4
    cam=.009*np.sin(pi*t)
    chord=np.r_[t,t[-2::-1]]
    height=np.r_[h+cam,(-h+cam)[-2::-1]]
    ribs=[]
    for x,y,z,w,r in steps:
        ribs.append(np.c_[x+w*chord,y*s+height*0,z+height*thickness*r])
    ribs=A(ribs)
    m.grid(paint,ribs,s>0,True)
    m.grid('zinc',np.stack([ribs[-1,:33],ribs[-1,32:][::-1]],1),s<0,True)
    if edge:
        for x in (8,23,25,28):m.rail('joint',ribs[:,x],.009 if x>8 else .013,5)
        for j in range(1,len(ribs)-1):m.rail('zincDark',ribs[j,8:32],.008,5)
        m.rail('silver',ribs[:,0],.029,7)
        for u in (2,4,6):
            x,y,z,w,r=steps[u]
            p=x+.85*w
            m.tubes('pearl',[p-.827,y*s,z-.192],[p+1.376,y*s,z-.139],.219,11,.045)
            m.tubes('pearl',[p-1.301,y*s,z-.14],[p-.827,y*s,z-.192],.053,11,.217)
        a,b,c,_,_=steps[-1]
        f=np.array([[[a,b*s,c],[a+1.78,b*s,c],[a+1.756,b*s,c+.045],[a,b*s,c+.061]],
                  [[a+.443,(b+.375)*s,c+.229],[a+1.863,(b+.375)*s,c+.177],[a+1.862,(b+.375)*s,c+.269],[a+.438,(b+.375)*s,c+.288]],
                  [[a+1.845,(b+.745)*s,c+1.904],[a+2.609,(b+.745)*s,c+1.918],[a+2.608,(b+.745)*s,c+1.947],[a+1.823,(b+.745)*s,c+1.932]]])
        m.grid(tip,f,s>0,True)
        m.strip('white',f[:,3],f[:,0],s<0,True)
        m.post('cellred'if s<0 else 'insetGreen',a+.483,(b+.271)*s,c+.17,c+.273,.093,10)
def engine(m,s,mode):
    cy=5.47*s;cz=1.942
    def bands(c,profile):
        m.grid(c,np.array([ring(x,r,cz,cy,53)for x,r in profile]),True,True)
    bands(mode,[(-7.12,1.127),(-6.979,1.223),(-6.498,1.266),(-5.96,1.26),(-5.311,1.239),(-4.312,1.165),(-3.787,1.035)])
    bands('aluminium',[(-6.553,1.276),(-6.526,1.28),(-6.107,1.284),(-5.931,1.278)])
    bands('silver',[(-7.082,.964),(-7.176,1.017),(-7.183,1.089),(-7.116,1.154),(-6.959,1.223),(-6.895,1.236)])
    bands('joint',[(-6.251,.932),(-7.091,.967)])
    bands('metal',[(-5.973,.283),(-5.771,.815),(-6.267,.945)])
    for a in np.arange(22)*TAU/22:
        blade=[]
        for r in np.linspace(.19,.926,11):
            row=[]
            for t in np.linspace(-.121,.151,6):
                u=a+t-.24*r*r
                row.append([-6.552-.186*r+t*.387,cy+r*cos(u),cz+r*sin(u)])
            blade.append(row)
        m.grid('mullion' if sin(a)>.1 else 'metal',blade,False,True)
    bands('joint',[(-6.961,.021),(-6.929,.127),(-6.794,.218),(-6.383,.297)])
    r=np.linspace(.032,.19,47);a=np.linspace(0.,TAU*1.33,47)
    m.rail('pearl',np.c_[-6.984+.139*(r/.19)**2,cy+r*np.cos(a),cz+r*np.sin(a)],.018,6)
    bands('zincDark',[(-3.804,1.036),(-3.762,.98),(-3.776,.779)])
    bands('metal',[(-4.113,.657),(-3.639,.696),(-3.035,.621),(-2.548,.483)])
    bands('joint',[(-2.547,.483),(-2.514,.458),(-2.547,.319)])
    bands('metal',[(-2.706,.34),(-2.514,.321),(-2.038,.061)])
    for x,r in [(-6.882,1.239),(-5.901,1.269),(-4.383,1.186)]:
        m.rail('joint',ring(x,r,cz,cy),.011,4)
    m.beams('white',[-5.528,cy,2.937],[-1.817,cy,3.34],.465,.54)
def wheels(m,x,y,z,span,main):
    for i in (-1,1):
        yc=y+i*(span+.032)
        t=np.linspace(0.,TAU,25)
        yy=yc+span*np.sin(t)
        r=z*(.739+.261*np.cos(t))
        m.grid('rubber',np.array([ring(x,rad,z,0,33)[:,[1,0,2]]+[x,cy-x,0.] for cy,rad in zip(yy,r)]),False,True)
        for dx in (-.4,0,.4):
            a=ring(x,z-.003,z,0,33)[:,[1,0,2]]+[x,yc+dx*span-x,0.]
            m.rail('slot',a,.012,5)
        for mat,r,a,b in [('pearl',.557,.1,1.11),('silver',.454,1.069,1.14),('zincDark',.284,1.11,1.17)]:
            m.tubes(mat,[x,yc+span*i*a,z],[x,yc+span*i*b,z],z*r,17)
        for j in range(8):
            u=TAU*j/8
            m.tubes('joint',[x+.212*z*cos(u),yc+span*i*1.162,z+.212*z*sin(u)],[x+.212*z*cos(u),yc+span*i*1.181,z+.212*z*sin(u)],z*.044,5)
    m.post('silver',x,y,z,1.727,.117 if main else .089,11)
    m.post('pearl',x,y,1.248,2.81 if main else 2.081,.146 if main else .113,11)
    m.beams('silver',[x,y,.737],[x+.532,y,1.983],.104,.131)
    for i in [-1,1]:
        m.box('white',[x+.077,y+i*span*2.379,1.709 if not main else 2.087],[.73 if not main else 1.419,.056,.385 if not main else .914])
    m.tubes('silver',[x,y-span*1.922,z],[x,y+span*1.922,z],.13,9)
def airliner(m,mode='steelBlue'):
    m.group('Gauge','样机 · 客舱')
    pressurised(m,mode)
    wheels(m,-14.41,0,.395,.136,False)
    for s in (-1,1):
        m.group('Gauge','样机 · 机翼与起落架')
        wing(m,s,mode,[(-5.021,1.435,3.174,9.914,8.32),(-4.841,2.431,3.084,9.23,7.398),
             (-3.564,5.085,3.173,6.704,5.931),(-2.943,6.205,3.242,5.861,5.328),
             (-1.896,8.36,3.454,4.825,4.716),(-.542,11.162,3.734,3.791,3.559),
             (.496,13.364,3.927,3.012,2.774),(1.664,15.691,4.207,2.329,1.918),(2.178,16.869,4.413,1.881,1.125)])
        wing(m,s,'pearl',[(11.156,.5,4.994,4.731,3.583),(12.792,2.48,5.315,3.746,2.508),(15.52,6.148,5.842,1.476,.807)],edge=False)
        wheels(m,1.857,3.724*s,.577,.217,True)
        m.group('Gauge','样机 · 发动机')
        engine(m,s,mode)
    m.group('Gauge','样机 · 垂尾')
    with m.frame([0,0,0]):
        t=np.linspace(0.,1.,37)
        for side in (-1.,1.):
            ribs=[]
            for x,z,w,e in [(8.341,5.447,8.478,.269),(10.773,6.338,6.213,.206),(13.958,10.088,3.561,.14),(15.064,11.862,2.634,.094)]:
                ribs.append(np.c_[x+w*t,side*e*np.sin(t*pi)**.52,0*t+z])
            m.grid(mode,np.array(ribs),side>0,True)
            m.rail('pearl',A(ribs)[-1],.041,7)
            for j in range(4):
                a=np.linspace(.074,.987,22)
                z=6.2+3.2*a+.316*j
                x=11.891+2.927*a+.201*j+.081*np.sin(a*pi)
                y=(.287-.020*(z-6.2))*side
                m.rail('brass' if j==3 else 'carWhite',np.c_[x,y,z],.089,6)
