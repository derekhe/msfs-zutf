"""Airside central court. Heights and proportions from multiple passenger photographs.
The public T1 images show the cube sculpture, ring floor and two levels of retail.
"""
from plan import *
from transit import guard,board,escalator
from planting import sprays
U=387.45
def eye():
    return corner(Polygon([(376.7,0.),(388.6,-10.57),(398.97,0.),(388.6,10.57)]),1.98)
def crown():
    # Ribbon glazing seen in the overhead footage, with a shallow crossed
    # space frame below. The display stays suspended from the lower ties.
    g=eye()
    def rooflight(x,y):return edgez(x,y)+.678+.18*(1.-(y/10.57)**2)
    D.surface('skylight',g,rooflight,1.09)
    for p in outlines(g,.9):
        b=xyz(p,edgez(*p.T)-2.416)
        a=xyz(p,rooflight(*p.T))
        D.strip('plaster',b,a)
        D.band('pearl',b,.26,.322)
        D.band('silver',a,.244,.163)
        D.band('mullion',a-.314*Z,.231,.355)
    for y in np.arange(-9.,9.1,2.25):
        a=LineString([(370.,y),(407.,y)]).intersection(g)
        if a.length<1.:continue
        p=np.asarray(a.segmentize(1.28).coords)
        q=xyz(p,rooflight(*p.T))
        D.bars('mullion',q,.127,.236)
        D.bars('silver',q+Z*.137,.126,.054)
        D.bars('white',q-Z*.553,.139,.172)
        D.bars('white',q-Z*1.29,.085,.116)
        alt=q-Z*(.515+.821*(np.arange(len(p))%2))[:,None]
        D.tubes('white',alt[:-1],alt[1:],.053,7)
    for x in np.arange(378.,399.,2.61):
        a=LineString([(x,-13.),(x,13.)]).intersection(g)
        if a.length<1.:continue
        p=np.asarray(a.segmentize(1.35).coords)
        q=xyz(p,rooflight(*p.T))
        D.bars('metal',q,.069,.096)
        D.bars('white',q-Z*.516,.092,.115)
    for sign in (-1,1):
        for dx in np.arange(-8.8,8.801,2.93333):
            c=np.array([388.6+dx,0.])
            v=np.array([1.,sign*.964])
            line=LineString([c-v*16,c+v*16]).intersection(g)
            p=np.asarray(line.segmentize(2.3).coords)
            q=xyz(p,rooflight(*p.T)-1.33)
            D.tubes('white',q[:-1],q[1:],.044,7)
    for x in (U-3.7,U+3.7):
        D.beams('metal',[x,-5.6,24.695],[x,5.6,24.695],.154,.178)
        for y in (-3.7,3.7):
            D.post('white',x,y,24.67,float(rooflight(x,y)-.403),.084,10)
    for d in [1.57,4.92,8.14,11.31]:
        for p in outlines(g.buffer(d,quad_segs=13),1.63):
            z=edgez(*p.T)-2.4
            D.bars('silver',xyz(p,z-.05),.421,.14)
            D.bars('linear',xyz(p,z-.129),.203,.063)
            if d<6:
                q=samples(p,2.41)
                h=edgez(*q.T)-2.4
                D.tubes('joint',xyz(q,h-.31),xyz(q,h-.144),.058,8)
    for d in np.arange(.4,12.41,1.04):
        for p in outlines(g.buffer(d,quad_segs=11),1.9):
            D.bars('jointRoof',xyz(p,edgez(*p.T)-2.448),.019,.026)
def lantern(k):
    """Wrap each emissive image across one face and around two half-corners."""
    g=rounded(U,0.,10.76,10.76,1.)
    z0,z1=16.49,21.08
    D.slab('slot',g,z1,z1-z0,'navy','metal')
    for z in [z0-.045,z1+.046]:
        for p in outlines(g.buffer(.033)):
            D.bars('zincDark',xyz(p,z),.133,.144)
    for s in [1,-1]:
        for t in [1,-1]:
            D.post('metal',U+3.7*s,3.7*t,z1,24.742,.063,8)
            D.beams('silver',[U+3.7*s,3.7*t,z1+.03],[U-1.3*s,t*6.8,23.87],.112)
    for i in range(4):
        with D.frame([U,0,0],i*pi*.5):
            b=join(arc(-4.38,4.38,1.059,135,180,9),
                np.linspace([-5.439,4.38],[-5.439,-4.38],12),arc(-4.38,-4.38,1.059,180,225,9))
            u=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(b,axis=0),axis=1))]
            u=u/u[-1]
            if D.flip:u=1-u
            v=np.stack([xyz(b,z0),xyz(b,z1)],axis=1).reshape(-1,3)
            uv=np.stack([np.column_stack((u,u*0+.003)),np.column_stack((u,u*0+.997))],axis=1)
            f=np.arange(len(u)-1)[:,None]*2+[0,2,3,0,3,1]
            tex='silkroad' if k<0 or i%2 else 'panda'
            D.send('display_'+tex,v,f,True,uv.reshape(-1,2))
    for s in np.arange(-5.1,5.2,.511):
        D.box('joint',[U+s,0,z0-.019],[.039,9.68,.043])
def pot(x,y,z,rng):
    D.post('pearl',x,y,z,z+.38,.17,14,.226)
    D.post('soil',x,y,z+.38,z+.398,.21,14)
    p=[x,y,z+.374]
    q=p+rng.uniform(-1.,1.,(8,3))*[.249,.249,.17]+[0,0,.289]
    D.tubes('hedge',p,q,.009,4)
    sprays(q,rng.normal(0,1,(8,3)),rng.uniform(.464,.698,8),rng)
def artwork(k):
    # Gallery installation seen opposite T1 duty-free. Pixel walls are physical frames.
    z=L3+.049
    with D.frame([U,0.,z]):
        D.box('blackstone',[0,0,.066],[1.37,3.992,.131])
        D.box('navy',[0,0,.421],[.73,3.54,.73])
        for s in [-1,1]:
            D.label([s*.379,0,.435],[s,0],3.41,.527,'I   ♥   ChengDu','chengdu')
        for j,(x,y,w,h,b,m) in enumerate([
         (0,-1.42,1.61,.798,.812,'amberglass'),(.016,-.22,.778,.798,.812,'amberglass'),
         (0,.598,.778,.798,.812,'amberglass'),(0,1.824,1.606,.798,.812,'art'),
         (0,-.42,1.624,.74,1.64,'cellred'),(0,.762,.716,.74,1.64,'cellred'),
         (0,-1.493,1.628,.748,2.411,'amberglass'),(0,-.266,.773,.748,2.411,'frost'),
         (0,.53,.766,.748,2.411,'frost'),(0,1.757,1.624,.748,2.411,'cellred'),
         (0,-.271,.769,.73,3.194,'cellred'),(0,.536,.769,.73,3.194,'amberglass'),
         (0,-.271,.772,.593,3.951,'frost'),(-.515,-.236,.945,.949,1.547,'mask')]):
            y=y*(-1 if k<0 else 1)
            c=b+h*.5
            D.box('navy',[x,y,c],[.709,w,h])
            for s in (-1,1):
                D.box('metal',[x+s*.356,y,c],[.043,w-.033,h-.042])
                if m in ('mask','art'):D.artwork([x+s*.39,y,c],[s,0],w-.091,h-.094,'shu' if m=='mask' else 'silkroad')
                else:D.box(m,[x+s*.387,y,c],[.032,w-.102,h-.102])
                D.box('amberglass',[x,y+s*(w*.5+.002),c],[.61,.013,h-.1])
        rng=np.random.default_rng(821)
        for s in (-1,1):
            for a in (-1,1):pot(.142*s,2.214*a,0.,rng)
        border=rounded(0,0,3.73,6.92,.44)
        for p in outlines(border):
            q=samples(p,1.63)
            D.tubes('metal',xyz(q,.04),xyz(q,.921),.033,7)
            D.tubes('slot',xyz(q,.01),xyz(q,.057),.181,12)
            D.tubes('metal',xyz(q,.874),xyz(q,.958),.052,7)
            for a,b in zip(q,np.roll(q,-1,axis=0)):
                mid=(a+b)*.5
                D.bars('blue',np.array([[*a,.862],[*mid,.73],[*b,.862]]),.026,.083)
def flooring(k):
    for w,mat,z in [(21.38,'slate',.007),(21.27,'stone',.01),(18.7,'cream',.014),
        (15.5,'metal',.018),(15.41,'agategrey',.022),(7.85,'silver',.027),
        (7.75,'cream',.031),(5.4,'granite',.037),(5.33,'stone',.042)]:
        D.poly(mat,Polygon(arc(U,0,w,n=128)),L3+z)
    for a in np.arange(0,360,10):
        v=[cos(radians(a)),sin(radians(a))]
        D.beams('tile',xyz(A([U,0])+A(v)*15.63,L3+.025),xyz(A([U,0])+A(v)*21.23,L3+.025),.014,.006)
    if k<0:artwork(k)
    else:
        D.slab('walnut',rounded(U,0.,5.,6.,2.3),L3+.671,.627)
        D.slab('white',rounded(U,0.,5.32,6.31,2.47),L3+.742,.127)
        D.slab('soil',rounded(U,0.,4.03,5.,1.92),L3+.844,.21)
        from urban import trees
        trees([(U-.653,-1.052),(U+.762,.061),(U-.498,1.075)],.638,L3+.769,891)
def shelf(x,y,z):
    rng=np.random.default_rng(int(abs(x*98+y*11)))
    D.box('walnut',[x,y,z+.252],[.789,2.314,.484])
    for i in range(2):
        h=z+.56+i*.42
        D.box('silk',[x,y,h],[.96,2.381,.083])
        D.box('linear',[x-.482,y,h-.01],[.023,2.366,.026])
        for n in range(12):
            hue=['maple','gold','cream','silk','bronze','jade','ice','navy'][int(rng.integers(0,8))]
            w=rng.uniform(.096,.163)
            h1=rng.uniform(.134,.278)
            D.box(hue,[x-.266,y+.183*(n-5.5),h+.04+h1/2],[.113,w,h1])
        D.box('white',[x,y,h+.145],[.077,2.258,.267])
def store(k,side):
    # All openings face the plaza. Keep the continuous public bypass clear.
    with D.frame([406.,side*10.43,L3]):
        label='cdf   免税店   DUTY FREE' if k<0 else '天府好礼   CHENGDU GIFTS'
        D.box('oak',[6.86,0,2.06],[.29,12.71,4.16])
        D.box('stone',[3.38,0,.056],[6.94,12.8,.105])
        D.box('silk',[3.38,0,3.86],[6.94,12.806,.176])
        for s in [-1,1]:
            D.box('walnut',[3.39,s*6.33,1.945],[6.92,.244,3.89])
            D.artwork([6.693,s*3.074,1.94],[-1,0],6.096,3.331,'fragrance')
            D.artwork([3.47,s*6.19,1.92],[0,-s],6.21,3.33,'fragrance')
            D.box('linear',[3.44,s*3.15,3.731],[6.4,.104,.09])
            D.box('bronze',[-.012,s*6.288,2.218],[.597,.291,4.437])
            D.box('darkwood',[.119,s*5.587,1.116],[.821,1.091,2.205])
            D.box('brass',[-.341,s*5.587,1.116],[.097,1.086,2.093])
            D.box('light',[-.41,s*5.587,1.622],[.046,.863,.822])
            for j in (1.02,3.868):shelf(j,s*3.12,.104)
        D.light('免税店 · 柜台',[2.96,0,3.612],[3.,0,.0],685,5.55,(1.,.878,.78),10.8)
        D.box('bronze',[0,0,4.207],[.979,12.8,1.39])
        D.box('navy',[-.48,0,4.217],[.124,12.4,1.127])
        D.label([-.556,0,4.234],[-1,0],10.72,.861,label,'duty')
        D.box('linear',[-.567,0,3.684],[.061,12.345,.035])
        for y in [-6.34,6.34]:
            for a in np.arange(0.,6.4,.778):
                D.box('brass',[a,y,2.19],[.058,.29,4.382])
        D.box('white',[3.17,0,4.759],[7.854,12.787,.469])
        for j in range(3):
            D.box('cedar',[6.418,0,5.63+1.67*j],[.677,12.74,1.652])
        for y in range(-6,7,2):D.box('brass',[6.056,y,7.229],[.055,.072,4.877])
        guard([[-.361,-6.391],[-.361,6.391]],5.)
        D.box('navy',[5.7,0,7.836],[.257,10.18,1.219])
        D.label([5.54,0,7.812],[-1,0],9.54,.918,'茶舍   ·   SICHUAN TEA' if side<0 else '咖啡    ·    COFFEE','shop')
        D.box('darkwood',[4.5,0,5.61],[2.1,9.167,1.17])
        D.box('cream',[4.45,0,6.195],[2.4,9.389,.079])
        D.box('linear',[4.47,0,9.552],[.21,10.84,.116])
        D.box('stone',[3.3,0,10.695],[7.69,12.838,2.068])
def sides(k):
    for side in (-1,1):
        store(k,side)
        # Corner stairs connect to the level above the retail bays.
        y=side*19.43
        escalator([396.2,y,L3],[405.,y,L4],3.887)
        D.box('pearl',[409.277,y,L4-.266],[8.596,5.894,.532])
        guard([(405.,y+side*2.927),(413.59,y+side*2.927)],L4)
        D.post('white',411.,y+side*2.409,L3,22.2,.625,16)
        D.box('window',[413.21,y,15.648],[.299,5.44,10.307])
        # Retail sign supported by the ring balustrade at L4.
        g=corner(Polygon(A([(359.,27.1),(372.,22.94),(386.,24.81),(393.,31.2),(406.,40.46),(401.,49.),(378.,39.),(360.,38.)])*[1,side]),2.79).difference(openings.buffer(2.21))
        D.slab('floor',g,L4,.51,'pearl','plaster')
        for p in outlines(g):
            guard(p,L4)
            D.bars('linear',xyz(p,L4-.493),.176,.09)
        for i in (-1,1):D.post('white',372.+i*11.,side*(32.+i*2.56),L3,22.94,.571,18)
        with D.frame([372.,side*(28.9 if k>0 or side>0 else 22.82),L3],side*.019):
            for y0 in (8.16,9.41):D.box('oak',[0.,y0*side,1.912],[23.2,.196,3.845])
            D.box('metal',[0.,side*7.55,2.044],[22.,1.47,4.043])
            for x in (-7.,0.,7.):
                D.artwork([x,side*6.756,1.88],[0,-side],6.851,3.446,'fragrance')
                D.box('bronze',[x-3.457,side*6.71,1.911],[.126,.676,3.823])
            board([0.,side*6.26,3.88],[0,-side],16.9,.738,'国际精品    BOUTIQUES' if k<0 else '天府伴手礼   SOUVENIRS','shop','bronze')
            for x in range(-9,10,3):
                D.box('oak',[x,side*7.,7.96],[2.978,3.007,5.92])
                D.box('linear',[x,side*5.47,5.83],[2.937,.123,.061])
        title=('登机口   Gates  101–122' if side>0 else '登机口   Gates  123–145') if k<0 else ('登机口   Gates  201–216' if side>0 else '登机口   Gates  230–252')
        board([373.,side*23.06,L4-.275],[0,-side],10.7,.44,title,'gold','white')
    D.box('metal',[406.548,0.,L4+.247],[2.74,8.112,2.16])
    D.label([405.16,0.,L4+.275],[-1,0],7.89,1.877,'与天府 · 遇世界|Explore the world from TFU','blue')
    D.box('pearl',[409.,0.,L4-.084],[7.36,8.35,.385])
    D.box('linear',[405.26,0.,L4-.787],[.121,8.35,.123])
    guard([(405.76,-4.07),(405.76,4.07)],L4+.13)
def orientation(k):
    if k<0:
        with D.frame([373.12,5.91,L3],.13):
            D.post('metal',0,0,.021,3.535,.119,12)
            D.post('silver',0,0,.028,.174,.38,12)
            for f in [-1,1]:
                for j,txt in [(-1,'↑   20–26|←   123–145'),(1,'101–122   →|航班信息  ·  服务')]:
                    D.box('slot',[0,j*1.661,2.967],[.23,3.31,1.39])
                    D.label([f*.13,j*1.661,2.967],[f,0],3.199,1.249,txt,'intsign')
            D.camera('69   分流标志  |  International gates',[-6.,.35,1.773],[0.,0.,2.91],26.3,clip=.15,ev=.843)
    else:
        board([364.,8.,L3+3.65],[-1,0],9.5,1.27,'← 201–216   ↑ 217–229|230–252  →    T1   APM  ↘','gate',suspend=6.82)
def plaza(k):
    group(k,BOARD,'中央商业庭 · 天光与悬屏')
    crown()
    lantern(k)
    flooring(k)
    group(k,BOARD,'中庭 · 双层商廊')
    sides(k)
    orientation(k)
    from concourse_frontage import frontages
    frontages(k)
    D.light(tn(k)+' · 中庭',[382.,0.,21.72],[383.,0.,L3],4590,28.,(.89,.97,1.),28.)
    for x in (371.,398.):
        for y in (-14.,14.):
            D.light(tn(k)+' · 中庭带灯',[x,y,21.68],[x,y,11.],2590,13.,(1.,.893,.762),11.)
    if k<0:
        D.camera('67   国际商业庭  |  T1 gallery',[345.2,-4.02,15.25],[387.15,1.05,15.73],30.5,ev=-.205)
        D.camera('68   成都留影  |  Cube installation',[377.09,.325,L3+1.58],[387.,0.,L3+2.416],27.54,ev=-.34)
        D.camera('70   天光之下  |  Duty-free',[380.,-20.2,L3+2.32],[393.,1.39,16.39],21.65,ev=.556)
        D.camera('71   免税店  |  Boutique',[397.191,6.4,L3+1.617],[408.632,11.941,L3+2.297],26.886,ev=.32)
    else:D.camera('13   中央商业庭  |  Atrium',[362.,-7.,L3+1.71],[390.,2.6,L3+5.94],20.58,ev=.865)
