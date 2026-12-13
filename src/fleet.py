"""Landside cars. Actual cut-out arches, glazing, lamps and flush door gaps.
The taxi colours are based on Chengdu's green and silver cabs. All registrations
and identity graphics are fictional and unrelated to real vehicles.
"""
from plan import *
from scipy.interpolate import PchipInterpolator
import random

def ring(x,side,distance,r,n=20,height=.328):
    t=np.linspace(0,TAU,n+1)
    return np.c_[x+r*np.cos(t),np.full_like(t,side*distance),height+r*np.sin(t)]
def wheel(x,s,alloy,near):
    # Dark inner wheel well followed by a rounded shoulder and a recessed hub.
    n=24 if near else 14
    a=lambda d,r:ring(x,s,d,r,n)
    D.tubes('slot',[x,s*.666,.328],[x,s*.801,.328],.353,n)
    D.grid('rubber',[a(.714,.283),a(.732,.323),a(.891,.332),a(.92,.317),a(.933,.255),a(.928,.213)],rev=s<0,sm=True)
    D.tubes('metal',[x,s*.766,.328],[x,s*.908,.328],.222,n)
    D.grid('silver',[a(.925,.229),a(.935,.218),a(.922,.195)],rev=s<0,sm=True)
    if near:
        t=np.arange(5)*TAU/5+.19
        def points(t,r,y):return np.c_[x+np.cos(t)*r,t*0+s*y,.328+np.sin(t)*r]
        for k in [-1.,1.]:
            D.quads(alloy,np.stack([points(t+k*.03,.028,.947),points(t+k*.42,.212,.919),
                       points(t+k*.232,.209,.923),points(t-k*.45,.061,.94)],axis=1),rev=(k*s>0))
        D.tubes('silver',[x,s*.917,.328],[x,s*.956,.328],.064,12)
        D.tubes('mullion',[x,s*.949,.328],[x,s*.959,.328],.034,10)
    else:D.tubes('aluminium',[x,s*.908,.328],[x,s*.933,.328],.12,8)

def car(x,y,z,ang=0,van=False,taxi=False,hero=False):
    # +X is forward. The cantrail and wings are lofted separately.
    seed=int(abs(x)*301+abs(y)*1071)
    rng=random.Random(seed)
    paint='cabGreen' if taxi else rng.choice(['carWhite','carBlack','carWhite','carBlack','champagne']if van else
            ['carWhite','carBlack','carWhite','carBlue','carRed','carBlack','champagne','carWhite','carGrey'])
    detail=hero or taxi
    style=seed%3
    waist=1.039 if van else .959 if style==1 and not taxi else .926
    base='cabSilver' if taxi else paint
    with D.frame([x,y,z],ang):
        # Use an analytic arch profile so that the bumper never crosses the tyre.
        centers=-1.423,1.417
        idx=np.r_[-2.268,-2.171,-1.982,[-.31,.61],1.937,2.114,2.253]
        theta=np.linspace(0,pi,13 if detail else 9)
        for c in centers:
            idx=np.r_[idx,c+.389*np.cos(theta),c-.458,c+.458]
        idx=np.sort(idx)
        wz=PchipInterpolator([-2.268,-2.17,-2.,-1.52,-.775,.4,1.42,1.927,2.136,2.253],
                              [.656,.827,.888,.943,.919,.916,.944,.915,.843,.675])
        gz=PchipInterpolator([-2.268,-1.94,-1.61,.95,1.41,1.98,2.253],
                             [waist-.064,waist+.008,waist+.006,waist,waist-.015,waist-.081,waist-.158])
        d=np.minimum(abs(idx-centers[0]),abs(idx-centers[1]))
        arch=np.where(d<.38901,.329+np.sqrt(np.maximum(.389**2-d*d,0.)),.199)
        heights=gz(idx)
        widths=wz(idx)
        D.box('rubber',[0.,0.,.202],[4.338,1.378,.113])
        for s in [-1.,1.]:
            def flank(h,w):
                return np.c_[idx,s*(widths+w),np.broadcast_to(h,idx.shape)]
            low=arch+.038
            crease=np.maximum(low+.022,.701-.05*idx)
            shoulder=np.maximum(heights-.046,crease+.016)
            D.grid('rubber',[flank(arch,-.082),flank(arch,-.01),flank(low,.001)],rev=s<0,sm=True)
            D.grid(base,[flank(low,.001),flank((low+crease)*.5,.008),flank(crease,.015)],rev=s<0,sm=True)
            D.grid(paint,[flank(crease,.015),flank(shoulder,.006),flank(heights,-.069)],rev=s<0,sm=True)
            for c in centers:
                wheel(c,s,'aluminium' if style else 'white',detail)
                ar=np.c_[c+.391*np.cos(theta),np.zeros_like(theta),.329+.391*np.sin(theta)]
                ar[:,1]=s*(wz(ar[:,0])+.011)
                D.strip(base,ar,ar+A([0,-s*.034,.007]),rev=s<0,sm=True)
            # Three vertical panel gaps, a return at each sill and flush pulls.
            for p in [-.981,-.181,1.023]:
                a=np.asarray([p,p-.04,p-.045,p-.027])
                q=np.c_[a,s*(wz(a)+[.011,.019,.014,-.052]),[.31,.70-.05*p,waist-.047,waist-.006]]
                D.strip('joint',q,q+.011*X)
            D.beams('metal',[-.958,.924*s,.257],[.978,.924*s,.257],.036,.049)
            D.beams('silver',[-.933,.943*s,.271],[.955,.943*s,.271],.009,.012)
            for p in [-.853,-.047]:
                D.box('metal',[p,s*(wz(p)+.019),.82-.023*p],[.203,.024,.036])
                D.box('silver',[p,s*(wz(p)+.038),.825-.023*p],[.175,.031,.03])
            # Side repeater and folding mirror.
            D.beams('rubber',[.925,s*.797,waist+.014],[.896,s*.951,waist+.107],.072,.085)
            D.box(paint,[.847,.982*s,waist+.122],[.147,.212,.119],-.173*s)
            D.box('mirror',[.767,.989*s,waist+.132],[.019,.178,.094],-.173*s)
            D.box('linear',[.896,1.037*s,waist+.1],[.041,.093,.014],-.173*s)
            if taxi:
                D.label([.396,.949*s,.567],[0,s],.539,.133,'成 都  出 租','cabdoor')
                D.label([-.446,.948*s,.561],[0,s],.329,.067,'CHENGDU','cabdoor')
        # Crown and waist return with a shallow ridge down the pressed bonnet.
        rows=np.stack([np.c_[idx,u*(widths-.069),heights+.028*(1-u*u)] for u in [-1,-.817,-.54,0,.54,.817,1]])
        D.grid(paint,rows,True,True)
        for s in [-1.,1.]:
            # Intake and boot are narrower towards the bumper corners.
            end=int(s>0)*(-1)
            u=np.array([-1,-.817,-.54,0,.54,.817,1])
            X0=idx[end]
            def row(h,bow,width):
                return np.c_[X0+s*bow*(1-u*u),width*u,np.broadcast_to(h,u.shape)]
            h=heights[end];w=widths[end];crease=.701-.05*X0
            D.grid(base,[row(.197,.026,w-.082),row(.242,.077,w),row(.412,.103,w+.012),
                         row(crease,.094,w+.015)],s>0,True)
            D.grid(paint,[row(crease,.094,w+.015),row(max(h-.046,crease+.016),.055,w+.006),row(h+.028*(1-u*u),.0,w-.069)],s>0,True)
            if s>0:
                D.quads('slot',[[[2.361,-.596,.274],[2.361,.596,.274],[2.361,.467,.516],[2.361,-.467,.516]]])
                D.box('slot',[2.276,0.,.729],[.082,1.013,.106])
                D.quads('metal',[[[2.359,-.437,.551],[2.359,.437,.551],[2.349,.563,.744],[2.349,-.563,.744]]])
                for v in [.576,.621,.665,.71]:D.box('silver',[2.365,0,v],[.015,v*1.435,.019])
                D.box('aluminium',[2.385,0,.64],[.023,.137,.091])
            else:
                D.box('silver',[-2.356,0,.714],[.042,1.071,.035])
                D.box('slot',[-2.355,0,.321],[.045,1.078,.062])
            pos=2.382 if s>0 else -2.392
            h=.457 if s>0 else .538
            D.box('rubber',[pos,0,h],[.026,.474,.157])
            plate=('川A·D0' if taxi else '川A·T')+str(1000+seed%8700)
            D.label([pos+s*.014,0,h],[s,0],.45,.136,plate,'electric' if taxi else 'cabplate')
            for j in (-1,1):
                # Wrap-around lamps taper from the grille to the front wing.
                if s>0:
                    a=A([[2.361,.441*j,.631],[2.306,.679*j,.623],[2.198,.829*j,.672],[1.919,.91*j,.764]])
                    b=a+A([[-.013,0,.103],[-.025,0,.117],[-.042,0,.129],[0,0,.038]])
                    D.strip('autoGlass',a,b,rev=j<0)
                    D.strip('linear',a+.013*s*X,(.67*a+.33*b)+.013*s*X,rev=j<0)
                    D.strip('frost',(.57*a+.43*b)+.009*s*X,b+.009*s*X,rev=j<0)
                else:
                    a=A([[-2.374,.442*j,.679],[-2.308,.693*j,.68],[-2.198,.814*j,.692],[-1.905,.93*j,.763]])
                    D.strip('tailLamp',a,a+np.array([.094,.11,.113,.052])[:,None]*Z,rev=j>0)
                    D.box('tailLamp',[-2.326,.495*j,.365],[.054,.213,.045])
        # Canopy perimeter contains A/B/C pillars at fixed side stations.
        def arc(z,back,front,w):
            x1=front-.275;x2=back+.235
            pts=[(front,0),(front-.026,w*.511),(front-.111,w*.83),(x1,w*.977),
                 (.126*x1+.874*(-.15),w),(-.236,w),(x2,w*.938),(back+.083,w*.755),(back,0)]
            pts=pts+[(a,-b) for a,b in pts[-2::-1]]
            return xyz(pts,z)
        rear=-2.129 if van else -1.958
        pos=1.296 if van else 1.363
        rw=.865 if van else .844
        top=1.785 if van else 1.444 if taxi else 1.5 if style==1 else 1.393
        end=-2.021 if van else -1.472
        nose=.567 if van else .417
        glass=A([arc(waist+.011,rear,pos,rw),arc(waist+.074,rear+.057,pos-.125,rw-.004),
                 arc(top-.083,end-.101,nose+.177,rw-.105),arc(top,end,nose,rw-.157)])
        D.grid('autoGlass',glass,True,True)
        for i in [3,6,10,13]:
            D.bars(paint,glass[:,i],.08,.086)
        for i in [5,11]:D.bars('carBlack',glass[:,i],.12,.087)
        D.bars('rubber',glass[0],.038,.028)
        D.bars('silver',glass[0]+.019*Z,.021,.035)
        D.bars('metal',glass[-1],.038,.042)
        roof=glass[-1]
        finish=roof*A([.839,.649,1])+.075*Z
        D.grid(paint,[roof,roof*A([.962,.925,1])+.049*Z,finish],True,True)
        D.send(paint,finish[:-1],[[0,i,i+1]for i in range(1,len(finish)-2)])
        if not taxi and style==1:
            D.box('autoGlass',[-.442,0,top+.078],[1.045,.81,.011])
        if taxi:
            D.box('slot',[-.365,0,top+.101],[.249,.76,.057])
            D.box('carWhite',[-.365,0,top+.198],[.231,.741,.144])
            for t in [-1.,1.]:
                D.label([-.365+.118*t,0,top+.197],[t,0],.725,.131,'成都   TAXI','taxi')
            # Layout this original fleet emblem along the bonnet curvature.
            xs=np.array([1.449,1.602,1.854,2.024])
            v=np.stack([np.c_[xs,s*(wz(xs)-.069),gz(xs)+.028*(1.-s*s)+.008]for s in [-.35,0.,.35]])
            f=np.arange(12).reshape(3,4)[:-1,:-1].reshape(-1,1)+[0,1,5,0,5,4]
            uv=[(.5+s*(.5 if not D.flip else -.5),1-t)for s in [-1,0,1] for t in (0.,.266,.704,1.)]
            D.send('taxi_panda',v,f,uv=uv)
