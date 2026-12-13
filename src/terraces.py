"""GTC terrace, glazed roof lantern and the planted decks of the two parking structures.
The planted strips and access paths are traced approximately from the built view looking south.
"""
from plan import *
TOP=14.12
def lightwell():
    return rounded(0,169,36,158,11.85)
def curb(g,z,mat='stone',width=.16,depth=.19):
    for p in outlines(g):
        D.bars(mat,xyz(p,z),width,depth)
def intake(x,y,z,w,d,h,vent=True):
    D.box('zincDark',[x,y,z+.08],[w+.39,d+.39,.29])
    D.box('soffit',[x,y,z+.16+h*.5],[w,d,h])
    D.box('pearl',[x,y,z+h+.22],[w+.37,d+.37,.13])
    if vent:
        for side in [-1,1]:
            D.box('mullion',[x+side*w*.5,y,z+h*.5+.15],[.052,d-.34,h*.666])
            for t in np.arange(-.29,.318,.145):
                D.box('silver',[x+side*(w*.5+.035),y,z+h*(.5+t)+.15],[.093,d-.3,.045])
def center(base):
    T=TOP
    # The top of the glazed lantern is a half barrel with rounded ends.
    well=lightwell()
    curb(base,T+.285,'pearl',.27,.62)
    # Sunken strips and the service walk return along the head of the T.
    D.slab('tile',rect(-123.,-24.5,123.,-19.5),T+.22,.19)
    for x in range(-97,102,22):
        intake(x,-13.8,T+.134,8.,4.27,1.145)
    for x in (-91.,91.):
        for r,h in [(32.1,.19),(25.1,.165),(16.,.142)]:
            p=arc(x,49.,r,179,363,36,ry=r*1.31)
            g=LineString(p).buffer(2.27).intersection(base.buffer(-3.07))
            for part in polygons(g):D.slab('sedum' if r!=25.1 else 'hedge',part,T+h,h-.04,'tile')
        for s in (-1,1):
            intake(x+s*10,5.,T+.172,5.4,6.38,1.08)
    D.slab('tile',rect(-23.,2.,23.,23.),T+.21,.18)
    D.slab('silver',rounded(0,12.,38.,16.,4.86),T+1.08,.94)
    D.slab('skylight',rounded(0,12.,36.85,14.75,4.4),T+1.38,.32)
    D.boxes('white',[[x,12.,T+1.417]for x in np.arange(-15,15.01,2.5)],[.124,15.1,.108])
    D.box('pearl',[0,12.,T+1.427],[37.6,.221,.145])
    gutter=well.buffer(3.17)
    D.slab('cement',gutter-well,T+.26,.228,'stone')
    D.slab('metal',well.buffer(.75)-well,T+.98,1.04,'silver')
    curb(gutter,T+.39,'silver',.22,.27)
    curb(well.buffer(.4),T+1.02,'pearl',.78,.313)
    r=np.linspace(-1,1,31)
    heights=T+1.05+2.82*(1-r**2)
    d=79.-11.9+np.sqrt(np.maximum(0.,11.9**2-np.maximum(0.,abs(r*18)-6.10)**2))
    v=np.linspace(-1,1,53)[:,None]
    a=xyz(np.stack(np.broadcast_arrays(r*18.,169.+v*d),axis=2),heights)
    D.grid('skylight',a,True,True)
    for i,row in enumerate(a):
        D.bars('pearl' if i%4==0 else 'mullion',row,.214 if i%4==0 else .075,.275 if i%4==0 else .081)
        if i%4==0:
            D.bars('white',row-[0,0,.46],.247,.286)
            for j in range(1,len(row)-2,2):D.beams('white',row[j]-[0,0,.48],row[j+1],.091)
    for j,row in enumerate(a.transpose(1,0,2)):
        D.bars('silver' if j%3 else 'white',row,.074 if j%3 else .125,.147)
    for row in (a[-1],a[0]):
        D.wall('skylight',row[:,:2],T+.86,row[:,2])
        D.beams('white',xyz(row,T+.86),row,.132)
    for s in (-1,1):
        with D.frame(mirror=s):
            # Paired walks join the low terrace above the interchange.
            for x,width,mat,z in [(26.,6.2,'sedum',.17),(30.4,2.32,'chartreuse',.18),
                                 (33.3,2.62,'tile',.14),(37.78,5.82,'grass',.15),
                                 (43.,3.22,'sedum',.175),(48.92,6.27,'asphalt',.1),(53.,1.35,'tile',.131)]:
                ln=spline([(x*2.52,-14),(x*1.62,12),(x*1.125,55),(x,90.),(x,187),(x,251),(x,303)],3.3)
                grass=LineString(ln).buffer(width*.5).intersection(base.buffer(-.65)).difference(gutter)
                for g in polygons(grass):D.slab(mat,g,T+z,z,'cement')
            for y in (14.,82.8,254.,305.):
                D.slab('tile',rect(0,y-1.32,53.57,y+1.32),T+.199,.15)
            for y in (46,279.):
                for j in (0,1):
                    x=13.+12.3*j
                    intake(x,y,T+.176,8.75,32.,1.42)
                    D.box('zinc',[x,y,T+1.94],[7.3,30.35,.34])
                    D.box('skylight',[x,y,T+2.15],[6.9,29.75,.193])
                    for i in range(-5,6):
                        D.box('white',[x,y+i*2.915,T+2.251],[7.33,.107,.118])
                    D.box('white',[x,y,T+2.247],[.121,30.55,.137])
            v=np.arange(87.,308.,16)
            D.boxes('traffic',[[49.,y,T+.117] for y in v],[.133,4.3,.022])
            for y in (104.,138.,203.,237.,276.):
                D.box('stone',[39.8,y,T+.173],[10.9,1.43,.1])
                intake(40.1,y+3,T+.18,1.76,2.8,.89)
            # Recessed outdoor lanes have their own floor and two balustrades.
            D.box('asphalt',[61.62,199,1.08],[16.34,220.,1.67])
            for x in [55.,61.58,68.1]:
                D.box('traffic',[x,199,1.935],[.148,219.,.025])
            for x in [53.71,69.67]:
                D.box('white',[x,201.,T+.35],[.365,220.,.96])
                D.box('linear',[x,201.,T+.81],[.25,220.,.045])
                D.box('silver',[x,201.,T+1.31],[.099,220.,.114])
                D.boxes('metal',[[x,y,T+1.03] for y in range(93,312,3)],[.091,.093,.63])
    D.camera('59   绿廊  |  GTC and planted decks',[5.6,650.,201.8],[0,148.,9.],41.5,clip=1.5,ev=.14)
    D.camera('60   天光  |  Railway lantern',[-62.55,311.7,59.1],[31.,150.2,12.7],48.,clip=.25,ev=.14)
    D.camera('61   花径  |  Terrace garden',[152.86,209.27,21.41],[101.91,236.5,15.28],32.05,clip=.18,ev=.1)
def terraces(poly,side,trees):
    T=14.08
    inner=poly.buffer(-2.7)
    D.slab('tile',poly-inner,T+.072,.07)
    curb(poly,T+.33,'pearl',.5,.778)
    curb(inner,T+.158,'cement')
    D.slab('grass',inner,T+.087,.085)
    obstacles=[]
    for y,w in ((104.,51.),(222.5,57.),(300.,51.)):
        x=111. if y==104 else 118.
        building=rounded(x,y,w,9.55,3.3)
        pad=building.buffer(2.07)
        D.slab('stone',pad,T+.162,.15)
        D.slab('window',building,T+4.86,4.7)
        for p in outlines(building.buffer(.057)):
            q=samples(p,2.17)
            D.beams('silver',xyz(q,T+.12),xyz(q,T+4.82),.126)
        for v in (1,-1):
            D.box('metal',[x,y+v*4.823,T+2.69],[w-6.2,.112,.122])
            D.box('linear',[x,y+v*4.82,T+4.54],[w-7.1,.167,.079])
        D.slab('pearl',building.buffer(1.02),T+5.13,.48,'white')
        curb(building.buffer(.89),T+5.277,'white',.19,.36)
        for j in np.arange(x-w*.43,x+w*.45,3.4):
            D.box('jointRoof',[j,y,T+5.149],[.068,9.68,.033])
        for off in (-9.3,9.3):
            intake(x+off,y,T+5.17,2.8,2.6,.64)
        obstacles.append(pad)
    lawn=inner.buffer(-.95)-sh.union_all(obstacles)
    paths=[]
    for i,(x,y,r) in enumerate([(151.,209.,80.),(163.,291.,66.)]):
        for j in range(7):
            rho=r-j*8.8
            # The changes of curvature are visible from the arrival viaduct.
            seg=arc(x,y,rho,176,285,56,ry=rho*1.12)
            strip=LineString(seg)
            for offset,material,width,h in ((0,'sedum',6.16,.258),(3.44,'chartreuse',1.54,.286),(-3.96,'hedge',.76,.39)):
                g=strip.offset_curve(offset).buffer(width/2).intersection(lawn)
                for part in polygons(g):D.slab(material,part,T+h,h-.07,'soil')
            if j in [1,4]:
                paths.append(strip.offset_curve(-2.56).buffer(.94))
    paths.extend([rect(78.,91.,80.3,304.),rect(73.,163.,162.,165.1),rect(74.,251.,165.,252.9),rect(74.,275.,164.,276.79)])
    track=sh.union_all(paths).intersection(lawn)
    D.slab('stone',track,T+.407,.34,'tile')
    curb(track,T+.417,'silver',.076,.062)
    for x,y in [(83,121),(83,206),(83,235),(83,289),(139,195),(145,241),(142,265),(123,282)]:
        D.box('tile',[x,y,T+.418],[6.19,5.32,.098])
        intake(x,y,T+.475,4.3,3.81,1.28)
    for x,y in [(85,162),(141,162),(90,255),(141,255)]:
        for i in range(3):intake(x+2.91*i,y,T+.406,2.34,2.56,.76,False)
    trees([(76,y) for y in np.arange(113,297,8.)]+[(x,216.)for x in range(85,145,9)],.375,T+.189,621+side)
    for y in range(104,299,14):
        D.post('metal',80.42,y,T+.19,T+1.25,.104,8)
        D.post('linear',80.42,y,T+1.19,T+1.38,.123,8)
    face=side<0
    D.label([115,314.44,11.8],[0,1],7.5,2.45,'P1' if face else 'P2','metro')
    D.box('metal',[115,314.31,11.8],[7.83,.21,2.7])
