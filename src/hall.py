"""Departure processing hall. The large suspended diamonds are actual folded panels."""
from plan import *
from transit import board,guard,escalator
from urban import trees
def featherceiling(k):
    group(k,UNDER,'大厅 · 折面竹叶吊顶')
    # Slightly bowed diamond leaves, with discrete perforated end panels and black reveals.
    def at(u,v):
        x,h=profiles(v)
        r=(u-200.61)/108.28
        axis=x[2]+1.174+r*(x[3]-x[2]-2.348)
        z=min(37.48-6.6*(v/205.)**2-.00112*(u-254.)**2,float(ceiling(axis,v))-.46)
        return [axis,v,z]
    marks=[];spots=[]
    for row in range(7):
        u=214+13.45*row
        for i in range(-19,20):
            v=10.8*i+5.4*(row%2)
            if abs(v)>179.9:continue
            a=np.array(at(u-13.39,v));b=np.array(at(u,v+5.36));c=np.array(at(u+13.39,v));d=np.array(at(u,v-5.36))
            o=np.array(at(u,v))-Z*.77
            def leaf(t):
                start=a*.978+o*.022;end=c*.978+o*.022
                qa=bez(start,start*.77+t*.23-Z*.28,t*.73+start*.27-Z*.13,t,7)
                qb=bez(t,t*.68+end*.32-Z*.08,end*.84+t*.16-Z*.35,end,7)
                return join(qa,qb)
            left=leaf(b);right=leaf(d)
            mid=np.linspace(a,c,13)-np.sin(np.linspace(0,pi,13))[:,None]*Z*.79
            for side,edge in enumerate((left,right)):
                D.strip('plaster' if (row+side)%2 else 'silk',mid,edge,rev=side==0,sm=True)
                D.bars('slot',edge-Z*.083,.144,.128)
                low=edge[4:8].copy()
                low[:,0]+=.84;low[:,1]+=(1 if side else -1)*.39
                D.strip('aluminium',edge[4:8]-Z*.117,low-Z*.41)
                D.bars('silk',low-Z*.411,.052,.063)
            D.bars('silver',mid-Z*.042,.05,.05)
            marks.extend([a,c])
            for x in (a,c):
                spots.extend([x-Z*.23-Y*.24,x-Z*.23+Y*.24])
    D.boxes('slot',marks,[.736,.8,.124])
    D.tubes('downlight',spots,np.asarray(spots)-Z*.101,.108,8)
    for y in [-165,-123,-81,-40,0,40,81,123,165]:
        D.light(tn(k)+' · 天光',[258,y,30.4-3.2*(y/165)**2],[249,y,L4],4580,36,(1,.97,.92),20)
    # The clerestory blades between the high roof and the canopy.
    for side in (-1,1):
        v=np.arange(-184,186,4.1)
        x,h=profiles(v)
        i,j=(1,2)if side<0 else(4,3)
        b=xyz(np.stack([x[:,i],v],axis=1),h[:,i]-2.472)
        cap=xyz(np.stack([x[:,j],v],axis=1),h[:,j]-2.692)
        D.beams('white',b,cap,.187,.82)
def deskrow(letter,human=False,inside=1):
    # Curved sculptural plywood headboard, silk edge and warm metal reveal.
    p=A([[0,-11.35],[.99,-12.17],[4.88,-12.28],[6.23,-11.95],[6.55,-10.78],[6.55,10.78],[6.23,11.95],[4.88,12.28],[.99,12.17],[0,11.35]])
    shape=rounded(3.55,0,7.65,24.56,1.43)
    D.slab('white',shape,4.56,.51,'white')
    D.slab('silver',shape.buffer(-.17),4.69,.116,'metal')
    D.slab('walnut',shape.buffer(-.644),5.99,1.35,'walnut')
    D.slab('gold',shape.buffer(-.54),6.077,.093)
    D.slab('white',shape.buffer(-.47),6.31,.24,'white')
    # Flared, canted side cheeks.
    for sign in (-1,1):
        h=np.linspace(0,1,18)
        y=(9.25+2.32*h**1.72)*sign
        x=1.5-.71*h
        a=xyz(np.stack([x,y],axis=1),4.29*h)
        b=a+4.62*X
        D.strip('white',a,b)
        D.strip('white',a,a-Y*.61*sign)
        D.strip('walnut',a-Y*.61*sign,b-Y*.61*sign)
        D.bars('linear',a-Y*.43*sign-Z*.03,.047,.07)
    # Bowed timber face and joint pattern.
    a=np.linspace(-8.95,8.95,36)
    sub=np.stack([2.07+.0035*a*a,a],axis=1)
    D.strip('walnut',xyz(sub,.12),xyz(sub-.55*A([1.,0]),4.092))
    for h in np.arange(.27,4.05,.338):
        D.bars('darkwood',xyz(sub-.56*A([1,0])*h/4.07,h),.021,.023)
    D.box('linear',[.35,0,4.064],[.068,19.57,.063])
    D.box('white',[.56,-1.68,.62],[1.43,11.35,1.13])
    D.box('stone',[.535,-1.65,.13],[1.56,11.54,.215])
    D.box('pearl',[.526,-1.65,1.24],[1.63,11.54,.105])
    D.box('joint',[1.27,-1.68,2.83],[.32,12.79,1.09])
    for z in [-6.5,-3.22,.06,3.34]:
        D.label([1.095,z,2.83],[-1,0],3.07,.892,letter+'   值机服务   Check-in','blue')
    for side in [-1,1]:
        if side==inside:D.label([.237,side*8.67,5.336],[-1,0],2.02,1.50,letter,'island')
        D.label([3.3,side*11.654,5.35],[0,side],2.01,1.2,'TFU','island')
    # Flush media panel in the upper timber fascia. Printed infill and
    # a thin edge between the timber plies, as seen from the central aisle.
    v=-1.646*inside
    D.box('metal',[.318,v,5.329],[.11,5.566,1.345])
    D.artwork([.258,v,5.33],[-1,0],5.48,1.29,'cityscreen')
    for q in np.arange(-9.133,9.336,1.105):
        D.box('darkwood',[.363,q,5.329],[.017,.016,1.291])
    D.box('linear',[.05,0,4.858],[.089,21.07,.064])
    for t in [-1.,1.]:
        D.box('silver',[.922,8.54*t,3.912],[.279,.733,.076])
        D.box('downlight',[.923,8.54*t,3.87],[.21,.513,.019])
    # The indoor counters have continuous kickboard reflections and slots
    # for passport readers and bag tags, with a real worktop overhang.
    D.box('aluminium',[-.25,-1.645,.177],[.087,11.487,.126])
    for j in range(5):
        w=-6.331+2.354*j
        D.box('joint',[-.168,w-.95,.712],[.02,.015,.993])
        D.box('metal',[.789,w,1.384],[.203,.451,.171])
        D.box('slot',[.798,w,1.541],[.081,.678,.243])
        D.box('navy',[.355,w+.266,1.331],[.311,.394,.067])
        D.box('silver',[.175,w+.266,1.379],[.189,.027,.074])
        D.box('linear',[.775,w,1.381],[.34,.172,.047])
    D.box('darkwood',[3.042,inside*10.25,1.515],[4.56,.119,2.931])
    D.artwork([3.042,inside*10.322,1.518],[0,inside],4.48,2.853,'shu' if letter in 'ADG' else 'silkroad')
    # Counter belts, desks, display monitors and bag kiosks.
    D.box('walnut',[22.2,0,1.69],[31.62,6.2,3.35])
    D.box('pearl',[22.16,0,3.5],[31.81,6.92,.32])
    for sign in (-1,1):
        y=sign*6.64
        D.box('rubber',[22.,y*.586,.67],[30.6,1.86,.39])
        D.box('silver',[22.,y,.29],[30.54,1.91,.56])
        D.box('white',[22.12,y,3.59],[30.59,2.88,.36])
        D.box('linear',[22.12,y+sign*1.32,3.412],[30.2,.11,.047])
        for j in range(12):
            x=8.3+j*2.51
            D.box('pearl',[x,y,.746],[1.28,1.81,1.35])
            D.box('metal',[x,y,1.453],[1.4,2.01,.111])
            D.box('rubber',[x+1.22,y,.65],[1.11,2.52,.12])
            D.box('slot',[x,y,1.762],[.84,.248,.49])
            D.box('white',[x,y*.873,2.644],[.12,.14,1.79])
            number=letter+str(1+j+12*(sign>0)).zfill(2)
            board([x,y+sign*.626,2.73],[0,sign],1.76,.994,number,'desk')
            if not human and j%2==0:
                D.box('white',[x,y+sign*3.96,.72],[.71,.74,1.37])
                D.box('navy',[x,y+sign*3.96,1.47],[.61,.65,.67])
                D.label([x,y+sign*4.304,1.5],[0,sign],.58,.5,'TFU','desk')
        for x in [10.53,23.02,33.1]:D.post('white',x,y,0,3.421,.072,8)
def queue(x,y,length=23,rows=3,pitch=2.6):
    for i in range(rows):
        xs=np.linspace(x,x+length,1+int(length/2.82));ys=y+i*pitch
        a=xyz(np.stack([xs,np.full_like(xs,ys)],axis=1),.0)
        D.tubes('silver',a,a+Z*.98,.039,7)
        D.tubes('metal',a,a+Z*.066,.182,9)
        D.tubes('navy',a+.87*Z,a+Z*1.004,.061,7)
        D.box('blue',[x+length/2,ys,.888],[length,.024,.079])
def departure(k):
    group(k,DEP,'值机岛与托运设备')
    for no,v in enumerate(A([-101.,-27.,27.,101.])*k):
        label=('ABCD' if k<0 else 'EFGH')[no]
        group(k,DEP,'值机岛  '+label)
        with D.frame([245.,v,L4]):
            deskrow(label,no in (0,3),-np.sign(v))
            for i in (-1,1):queue(8.,i*17.-1.48,26.,3,1.6)
    group(k,DEP,'岛间公共服务与地面导向')
    # Polished floor accents and textured guiding paths.
    for v in [-164.,-65.,0.,65.,164.]:
        u=float(wallfront(v))
        # The middle of the F/G cross-aisle is polished stone. Keep
        # guidance strips to its sides, away from the information desk.
        for strip in ([-8.616,8.616] if v==0 else [v]):
            D.box('tile',[(u+329)/2.,strip,L4+.009],[329-u,.447,.014])
            for delta in [-.093,.0,.093]:
                D.box('warmhotel',[(u+329)/2.,strip+delta,L4+.021],[329-u,.042,.016])
        if abs(v)<90:
            D.slab('white',sh.affinity.translate(rounded(257.,v,4.82,10.7,2.12),0,0),L4+1.21,1.16,'white')
            D.slab('silver',rounded(257.,v,5.02,10.92,2.23),L4+1.34,.144)
            D.box('metal',[258.,v,L4+4.65],[.44,.5,7.42])
            D.box('navy',[257.56,v,L4+9.314],[.536,1.286,6.583])
            board([257.21,v,L4+8.431],[-1,0],1.355,2.614,'问讯|?  i|Information','way',suspend=10.281)
            D.box('aluminium',[257.992,v,L4+5.874],[.776,.773,.212])
            for i in [-1.,1.]:
                D.box('slate',[258.649,v+i*2.01,L4+2.44],[.207,3.907,1.804])
                D.artwork([258.535,v+i*2.01,L4+2.44],[-1,0],3.848,1.758,'cityscreen')
            if v==0:
                D.label([254.58,v,L4+.77],[-1,0],4.36,.61,'问讯    Information','pale')
            for s in [-1,1]:D.box('navy',[256.1,v+s*2,L4+1.66],[.169,.76,.52])
    # Pin columns on the 36 m grid, set away from the cross-aisle at the vestibules.
    group(k,DEP,'大厅 · 白钢柱与显示屏')
    for u in [230,263,301]:
        for v in [-162,-81,-45,-18,18,45,81,162]:
            if abs(v)==18 and u!=230:continue
            hh=min(34.,float(ceiling(u,v)))-1.
            D.post('white',u,v,L4,hh+.67,.643,20,.512)
            D.post('metal',u,v,L4,L4+.24,.717,16)
            high=min(float(ceiling(u,v))+.44,36.95-6.6*(v/205.)**2)
            if high>hh+.69:D.post('white',u,v,hh,high,.51,14)
    # Centre columns are embedded in the headboard and emerge above it.
    for v in [-18.21,18.21]:
        u=250.189
        z=min(37.109,float(ceiling(u,v))-.16)
        D.tubes('white',[u,v,L4+5.964],[u,v,z],.629,26,.557,sm=True)
        D.post('metal',u,v,L4+6.306,L4+6.351,.684,24)
    for v in [-61.,61.,-12.5,12.5]:
        for u in [238.,287.]:
            if abs(v)<20 and u<250:continue
            D.slab('white',rounded(u,v,3.66,1.67,.76),L4+.71,.69)
            D.slab('soil',rounded(u,v,3.41,1.49,.72),L4+.757,.131)
            rng=np.random.default_rng(352)
            for t in np.linspace(-1.1,1.1,6):
                base=np.array([u+t,v,L4+.719])
                for m in range(16):
                    a=rng.uniform(-pi,pi)
                    h=rng.uniform(.48,1.36)
                    vec=np.array([cos(a),sin(a),0])
                    mid=base+vec*.21+Z*h
                    end=base+vec*rng.uniform(.32,.75)+Z*(h-.125)
                    wid=np.cross(vec,Z)*.084
                    D.send(['tree1','tree2','tree3'][m%3],[base,mid+wid,(mid+base)*.5+.2*Z,mid-wid,end],[[0,1,2],[0,2,3],[1,4,2],[2,4,3]],True)
    for v in [-167,-79,79,167]:
        for i in range(3):
            board([229,v+(i-1)*2.47,L4+2.57],[-1,0],2.35,2.63,'航显'+str(i),'fids')
        D.box('metal',[229.12,v,L4+1.35],[.34,7.6,2.54])
    from departures_portal import entrance
    entrance(k)
    group(k,DEP,'出发层 · 导向灯箱')
    for v in ([82,-82] if k<0 else [0,82,-82]):
        board([285.,v,L4+5.18],[-1,0],10.5,1.59,'↑  国际、港澳台出发|International Departures' if k<0 else '↑  国内出发    27–60   119–145   201–252|Domestic Departures','way',suspend=9.3)
        D.label([285.084,v,L4+5.18],[1.,0],10.395,1.519,'↑   值机柜台    出口   21–24   ↑|Check-in     Exit' if k>0 else '↑   值机柜台    出口   ↑|Check-in     Exit','way')
    D.camera(('07   T2 值机  |  Domestic hall' if k>0 else '08   T1 值机  |  International hall'),[211.6,0,L4+1.62],[266,0,L4+10.06],12.6,ev=1.02)
    if k>0:
        D.camera('09   F 岛  |  Self check-in',[234.3,-5.7,L4+1.68],[257.1,-24,L4+4.27],24,ev=1.11)
        D.camera('121   F、G 岛中央  |  Departure axis',[211.682,0,L4+1.694],[262.,0,L4+1.694],11.929,shift=.162,ev=.915)
        D.camera('122   值机大厅  |  Check-in islands',[231.33,-.683,L4+1.74],[264.,-23.354,L4+3.625],21.773,ev=.868)
        D.camera('123   问讯处  |  Concierge',[246.02,4.182,L4+1.653],[257.623,-.117,L4+4.081],22.405,ev=.843)
        D.camera('124   G 岛与采光带  |  Timber and light',[231.86,13.66,L4+1.626],[257.32,33.487,L4+6.695],21.928,ev=.912)
    featherceiling(k)
