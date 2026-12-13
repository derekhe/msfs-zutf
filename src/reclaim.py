"""Details specific to the two public baggage halls."""
from plan import *
from transit import board

def luggage(x,y,z,a,tone,rich=True):
    with D.frame([x,y,z],a):
        s=rounded(0,0,.734,.484,.075)
        D.slab(tone,s,.291,.285)
        D.slab('rubber',s.buffer(.007),.158,.022)
        for t in [-1.,1.]:
            for q in [-1.,1.]:
                D.tubes('rubber',[-.374,t*.182+q*.018,.062],[-.374,t*.182+q*.018,.135],.027,7)
        D.box('slot',[.372,0,.137],[.024,.226,.075])
        D.box('metal',[.386,0,.151],[.022,.127,.03])
        if rich:
            D.boxes(tone,[[.005,v,.301]for v in np.arange(-.185,.21,.075)],[.527,.025,.019])
            for n in [-1,1]:D.box('silver',[n*.275,0,.304],[.02,.414,.025])
            D.box('white',[.262,.095,.316],[.135,.054,.009],.35)
            D.box('joint',[.272,.093,.323],[.041,.036,.006],.35)

def belt_no(x,y,z,num):
    D.box('navy',[x,y,z],[.279,2.41,1.749])
    for s in [-1,1]:D.label([x+s*.143,y,z],[s,0],2.392,1.725,str(num).zfill(2),'claim')
    D.box('silver',[x,y,z-.897],[.302,2.43,.078])
    D.box('light',[x,y,z+.893],[.025,1.98,.018])

def belt(x,y,no,span):
    # Chamfered, low plinth with brushed metal tread riser, black slats
    # and a thin return channel on the outer edge.
    shape=rounded(x,y,span,7.25,3.582)
    D.slab('rubber',shape.buffer(-.058),L2+.176,.169)
    D.slab('silver',shape.buffer(.095),L2+.471,.302,'silver')
    D.slab('aluminium',shape.buffer(.101),L2+.511,.046)
    D.slab('rubber',shape,L2+.582,.078)
    D.slab('metal',shape.buffer(-1.384),L2+.66,.085)
    inner=shape.buffer(-1.466)
    D.slab('white',inner,L2+.88,.245)
    D.slab('pearl',inner.buffer(.022),L2+.923,.048)
    for p in outlines(shape.buffer(-.696)):
        q=samples(p,.317,closed=True);n=normal(tangents(q,True))
        D.beams('mullion',xyz(q-.68*n,L2+.585),xyz(q+.68*n,L2+.585),.022,.015)
    for p in outlines(shape):
        D.rail('aluminium',xyz(p,L2+.533),.029,7)
    outer=abs(y)>94
    z=L2+(3.925 if outer else 5.443)
    for side in [-1.,1.]:
        x0=x+side*(span*.5-6.784)
        D.tubes('white',[x0,y,L2+.913],[x0,y,z+.009],.862,36,.862,sm=True)
        D.post('silver',x0,y,L2+.919,L2+.975,.883,28)
        D.post('metal',x0,y,z-.017,z+.04,.925,28)
        belt_no(x0-4.626*side,y,L2+1.848,no)
        # Suspended flag on the side of each concrete column.
        D.box('navy',[x0,y-.995,z-.902],[.737,.826,1.121])
        for s in [-1,1]:
            D.label([x0+.372*s,y-.995,z-.902],[s,0],.729,1.082,str(no).zfill(2),'gold')
        D.label([x0,y-1.412,z-.902],[0,-1],.722,1.047,str(no).zfill(2),'gold')
    lightbox=rounded(x,y,span+1.326,9.362,2.921)
    D.slab('white',lightbox,z+.577,.594,'white','plaster')
    D.poly('claimLight',lightbox.buffer(-.231),z-.022,True)
    for p in outlines(lightbox.buffer(-.22)):D.bars('white',xyz(p,z-.044),.111,.098)
    for x0 in np.arange(x-span*.5+2.623,x+span*.5-1.5,3.87):
        D.box('silver',[x0,y,z-.043],[.024,8.894,.036])
    D.box('aluminium',[x,y,z-.043],[span+.951,.031,.035])
    for j in range(6):
        u=x+(j-2.5)*5.682;v=y+(-1)**j*2.85
        choice=['blue','carRed','brass','navy','tealCar','leather','steelBlue','serviceRed','silver','cabGreen','rose']
        if (j*no+27*j+no)%4!=0:
            luggage(u,v,L2+.595,.71*np.sin(no*j+1.3),choice[(j+no)%len(choice)],abs(y)<48.)

def desks(k):
    from piers import seating
    from trolleys import bank
    group(k,ARR,'行李查询 · 服务柜台')
    # Close the bulkhead above the baggage-hall partitions. The L3
    # arrivals deck forms the ceiling of the two outermost belts.
    D.box('plaster',[273.11,0,L2+6.791],[78.12,189.985,.258])
    D.box('silk',[235.043,0,L2+5.904],[.658,189.992,1.599])
    for t in [-1.,1.]:
        D.box('white',[273.02,94.992*t,L2+5.53],[77.96,.172,2.447])
    # Counters flush to the wall. Keep both B exit aisles unobstructed.
    for s in [-1.,1.]:
        U=235.67
        with D.frame([U,s*83.,L2],0.):
            D.box('terra',[0,0,2.507],[.41,17.67,5.012])
            for ht in [.233,1.684,3.135,4.586]:D.box('bronze',[.217,0,ht],[.02,17.68,.023])
            D.box('silver',[.35,0,.138],[.32,17.67,.255])
            if (k<0 and s<0) or (k>0 and s>0):
                codes=['Q5','Q6'] if k<0 else ['Q17','Q18','Q19']
                for j,n in enumerate(codes):
                    v=(j-.5*(len(codes)-1))*3.674
                    D.box('wall',[1.763,v,.528],[.72,3.664,1.056])
                    D.box('silver',[1.776,v,.092],[.738,3.649,.184])
                    D.box('white',[1.683,v,1.124],[1.127,3.671,.139])
                    D.box('metal',[1.783,v+.871,1.454],[.079,.55,.355])
                    D.post('metal',1.78,v+.871,1.135,1.384,.056,8)
                    board([.316,v,2.983],[1,0],3.562,.833,n+'   行李查询|Baggage Services','way')
                    D.box('light',[1.481,v,3.675],[2.415,.838,.072])
                    D.box('darkwood',[.48,v,3.88],[.57,3.678,.114])
            else:
                board([.306,0.,2.465],[1,0],10.2,3.1,'锦城 · 天府','art')
                with D.frame([1.53,0,0],0):seating(12)
        for m in range(3):bank(237.081+.776*m,s*66.95,L2+.017,pi*.5*s,n=10,caption=False)
        # The slatted ceiling fills the intervening sightlines between light boxes.
        for d in (25.5,76.5):
            D.boxes('silk',[[p,s*d,L2+5.752] for p in np.arange(237.1,301.9,.353)],[.176,14.24,.26])
            D.box('plaster',[269.,s*d,L2+5.948],[65.,14.328,.219])
        for u in [244.,294.]:
            board([u,s*40.51,L2+3.877],[0,-s],5.53,.815,'行李  '+str(int(s)),'arrive',suspend=1.12,both=True)
        D.box('pearl',[236.72,s*45.,L2+5.676],[3.52,89.999,.964])
        D.box('plaster',[258.016,s*84.,L2+5.876],[46.33,21.965,.697])
    # Dedicated carousel lighting. A wide area source illuminates the steel
    # and luggage without making a separate reflection on the floor.
    for y in [-85.,-34.,-17.,17.,34.,85.]:
        D.light(tn(k)+' · 转盘顶棚',[265,y,L2+5.227],[265,y,L2+.1],1869,40,(1,.981,.968),5.4)
    if k==1:
        D.camera('115   十四号转盘  |  Claim 14',[239.435,-47.639,L2+1.639],[246.23,-27.831,L2+2.214],28.13,clip=.071,ev=.753)
        D.camera('116   行李提取带  |  Claim hall',[239.62,-24.48,L2+1.47],[252.51,-14.964,L2+2.117],27.5,clip=.068,ev=.524)
        D.camera('117   行李查询  |  Luggage enquiries',[253.026,79.23,L2+1.731],[235.682,84.,L2+2.09],30.87,ev=.973)
    else:
        D.camera('118   入境提取  |  T1 arrivals',[302.17,42.246,L2+1.572],[275.84,33.22,L2+2.664],29.94,ev=.821)

def ellipsoid(m,center,r,bend=0.,n=20,p=12):
    u=np.linspace(0,TAU,n+1)[None,:]
    v=np.linspace(-pi/2.,pi/2.,p+1)[:,None]
    x=r[0]*np.cos(u)*np.cos(v)
    y=r[1]*np.sin(u)*np.cos(v)
    z=np.broadcast_to(np.sin(v)*r[2],x.shape)
    a,b=cos(bend),sin(bend)
    q=np.stack([x,y*a-z*b,z*a+y*b],-1)+center
    # Shared vertices at the two poles, smooth normals all the way around.
    i=np.arange(1,(p-1)*n+1).reshape(p-1,n);j=np.roll(i,-1,1)
    f=np.concatenate([np.c_[i[0],np.zeros(n,int),j[0]],
        np.c_[i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],
        np.c_[i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()],
        np.c_[i[-1],j[-1],np.full(n,i[-1,-1]+1,int)]])
    D.send(m,np.vstack([q[0,0],q[1:-1,:-1].reshape(-1,3),q[-1,0]]),f,True)

def host(wave):
    # Original pair of round-faced mascot sculptures with jade scarves.
    def body(m,x,y,z,dx,dy,dz,tilt=0,n=20):ellipsoid(m,[x,y,z],[dx,dy,dz],tilt,n)
    for t in [-1,1]:
        body('pandaInk',.049,.245*t,.23,.328,.216,.192)
        body('pandaInk',-.02,.279*t,.39,.191,.193,.29,t*.145)
    body('pandaInk',0.,0.,.871,.491,.52,.647)
    body('porcelain',.147,0.,.772,.418,.445,.45)
    body('jade',.01,0.,1.205,.49,.552,.119)
    body('jade',.423,-.193,1.037,.099,.126,.288,-.241)
    body('ice',.442,-.21,.932,.11,.127,.048,-.241)
    for t in [-1,1]:
        if wave and t==1:
            body('pandaInk',.083,.611,1.173,.175,.184,.499,-.58)
            body('pandaInk',.1,.858,1.528,.181,.19,.182)
            for i in [-1,0,1]:body('pandaInk',.105,.908+i*.094,1.693-.03*i**2,.066,.067,.121,-.27,10)
            body('leather',.254,.852,1.539,.035,.114,.087,0,14)
        else:
            body('pandaInk',.133,t*.495,.916,.186,.19,.361,.418*t)
            body('pandaInk',.33,.498*t,.71,.202,.175,.206)
        body('pandaInk',-.113,t*.513,2.205,.191,.211,.232,-.42*t)
        body('leather',.023,t*.544,2.23,.069,.124,.162,-.411*t)
    body('porcelain',0.,0.,1.788,.588,.723,.629,0,32)
    body('porcelain',.485,0,1.623,.146,.304,.177,0,22)
    for t in [-1,1]:
        # Surrounds curve around the head. Small white catchlights on the resin eyes.
        C=A([.498,.278*t,1.805])
        with D.frame(C,.39*t):
            body('pandaInk',0,0,0,.072,.143,.214,t*.57)
            body('leather',.067,-.019*t,.015,.038,.078,.087)
            body('slot',.097,-.019*t,.019,.016,.048,.063,0,14)
            body('white',.118,-.038*t,.049,.01,.019,.023,0,10)
        body('rose',.492,.361*t,1.598,.026,.064,.032,0,12)
        D.rail('pandaInk',bez([.629,0,1.596],[.634,.069*t,1.539],[.61,.113*t,1.568],[.609,.129*t,1.581],7),.009,6)
    body('pandaInk',.639,0,1.661,.034,.083,.053)
    D.beams('slot',[.641,0,1.648],[.633,0,1.599],.014,.015)
    if not wave:
        body('jade',-.429,0,.902,.267,.381,.424)
        body('gold',-.615,0,.961,.102,.313,.048)

def welcome():
    from trolleys import bank
    group(1,ARR,'成都欢迎您 · 熊猫行李装置')
    with D.frame([282.25,-6.911,L2+.015]):
        D.slab('metal',rounded(-.11,.176,2.636,9.374,.437),.067,.052)
        for t in (-1,1):
            with D.frame([-.596,3.415 if t==1 else -3.736,.022],-.20 if t==1 else .982):
                host(t==1)
        D.box('porcelain',[.414,.613,.314],[1.046,6.834,.491])
        D.box('ice',[.401,.613,.599],[1.094,6.876,.094])
        D.box('metal',[.399,.613,.68],[.923,6.654,.089])
        for v in np.arange(-2.423,3.94,.309):
            D.tubes('silver',[-.052,v,.761],[.833,v,.761],.129,10,sm=True)
            for t in [-1,1]:
                D.beams('slot',[.947,v,.314],[.947,v-.104,.314+t*.162],.031,.041)
        D.post('porcelain',.195,-1.286,.068,1.478,1.012,40)
        D.post('ice',.195,-1.286,1.459,1.497,1.008,40)
        for i,m in enumerate(['serviceRed','insetGreen','insetRed','busYellow','carBlue']):
            v=-.662+i*.335
            x=.195+np.sqrt(1.025**2-v**2)
            D.tubes(m,[x-.056,-1.286+v,1.264],[x+.027,-1.286+v,1.264],.092,14)
        D.box('porcelain',[1.154,-1.286,.717],[.138,1.428,.454])
        D.label([1.228,-1.286,.717],[1,0],1.409,.418,'成都天府国际机场|CHENGDU TIANFU INTERNATIONAL AIRPORT','vehicle')
        # A sculpted sorting-arm installation. All links are stationary.
        D.post('darkwood',.111,-1.329,1.483,1.693,.438,22,.281)
        joint=np.array([[.111,-1.329,1.689],[.111,-.886,2.103],[.111,-1.079,3.026],[.111,1.017,3.092]])
        D.bars('porcelain',joint,.182,.224)
        D.bars('blue',joint+.104*X,.038,.039)
        for p in joint:
            D.tubes('porcelain',p-.183*X,p+.183*X,.184,20)
            D.tubes('pandaInk',p+.167*X,p+.194*X,.123,20)
        D.post('silver',.115,1.014,2.059,3.14,.046,8)
        D.box('carBlue',[.101,1.017,1.862],[.474,.505,.422])
        D.box('gold',[.101,1.017,1.864],[.491,.074,.455])
        for i,m in enumerate(['rose','carRed','tealCar','busYellow','jade','champagne']):
            v=-.052+.685*i
            h=[.472,.34,.277,.49,.321,.425][i]
            D.box(m,[.39,v,.884+h*.5],[.51,.59,h])
            D.box('white',[.39,v,.908+h*.5],[.524,.088,h+.043])
            D.box(m,[.39,v,.88+h],[.545,.622,.049])
        D.post('silver',.196,3.766,.636,3.174,.044,8)
        D.box('ice',[.282,3.115,2.882],[.125,2.432,.794])
        D.label([.352,3.115,2.882],[1,0],2.292,.672,'成都欢迎您|Welcome to Chengdu','vehicle')
        for j in range(3):bank(-2.,1.94-.762*j,.002,pi,n=6,caption=False)
        D.camera('119   成都欢迎您  |  Welcome to Chengdu',[11.381,-2.652,1.479],[.32,-.155,1.452],36.81,clip=.074,ev=.863)
        D.camera('120   行李厅一角  |  Arrivals detail',[4.491,1.49,1.287],[-.17,2.951,1.696],42.35,clip=.057,ev=.841)
