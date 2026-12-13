"""Original articulated passenger bridge. Z-up coordinates in metres.
The moving parts are separate rigid assemblies. The game controls the arm,
head and wheel carriage with its native IK solver.
"""
from modelkit import *
from dataclasses import dataclass
@dataclass
class Joint:
    name:str
    parent:str
    offset:tuple=(0.,0.,0.)
    bank:float=0.
    yaw:float=0.
MOUNT=5.60
PIVOT=12.31
DOOR=2.847
BANK=-.052
G1=9.272
SLIDES=(1.931,1.832,1.718)
MINX=(1.14,.472,.433)
MAXX=(10.82,10.971,10.927)
LENGTH=sum(SLIDES)+PIVOT
TYRE=.588
BRACKET=.441
STRUT=MOUNT+sin(BANK)*(sum(SLIDES)+G1)-cos(BANK)*BRACKET-TYRE
def rig(model,lod=0):
    from bridge_detail import ad,conditioner,lattice,beacon_box
    D=model
    joints=[]
    def add(name,parent='',offset=(0.,0.,0.),bank=0.):
        joints.append(Joint(name,parent,offset,bank))
        D.group('TFU Jetway',name)
    near=lod<2
    fine=lod==0
    add('Foundation')
    add('FixedPost','Foundation')
    # Fixed barrel. Centre of the passenger floor is the root of the three chains.
    D.post('concrete',0,0,-.16,.282,1.59,16 if near else 8)
    D.post('silver',0,0,.259,5.169,.713,12 if near else 7)
    D.post('zincDark',0,0,4.862,5.54,1.141,12,2.043)
    D.post('pearl',0,0,5.352,5.605,2.08,22 if near else 10)
    D.post('pearl',0,0,8.418,8.923,2.145,22 if near else 10)
    if near:
        D.post('zinc',0,0,8.93,9.094,1.95,24)
        D.post('white',0,0,1.1,4.463,.77,12)
        D.post('marker',0,0,.574,.872,.744,12)
    add('Turntable','Foundation',(0,0,MOUNT),BANK)
    for sign in [-1,1]:
        p=arc(0,0,2.017,sign*90-36,sign*90+36,7 if near else 3)
        D.wall('jetglass',p,-.036,2.92)
        D.bars('aluminium',xyz(p,2.91),.186,.131)
        if near:
            D.bars('metal',xyz(p,1.),.143,.098)
            D.beams('white',xyz(p[::2],-.036),xyz(p[::2],2.924),.132,.135)
    for i in range(4):
        if i:add('Slide'+str(i),'Turntable' if i==1 else 'Slide'+str(i-1),(SLIDES[i-1],0,0))
        # Four nested galleries. A little over a metre of overlap remains at maximum throw.
        a=1.068 if i==0 else .39
        b=PIVOT+.09-i*.064
        wid=4.056-.309*i
        top=3.327-.136*i
        xmid=(a+b)*.5;span=b-a
        D.box('zincDark',[xmid,0,-.228+i*.034],[span,wid+.124,.353-i*.032])
        D.box('floor',[xmid,0,-.065+i*.032],[span,wid,.114])
        D.box('white',[xmid,0,top],[span,wid+.068,.127])
        if near:
            D.box('aluminium',[xmid,0,top+.077],[span-.196,wid-.14,.046])
            D.box('linear',[xmid,0,top-.123],[span-.33,.246,.046])
        if i==0 and near:conditioner(D,5.294,lod)
        for s in [-1,1]:
            y=s*(wid-.164)*.5
            D.box('jetglass',[xmid,y,top*.5],[span,.061,top-.11])
            D.box('pearl',[xmid,y,.243],[span,.204,.612])
            D.box('zinc',[xmid,y,top-.166],[span,.216,.42])
            if near:
                D.box('metal',[xmid,y+s*.104,top-.395],[span,.053,.071])
                D.box('silver',[xmid,y,.756],[span,.13,.12])
                D.box('white',[xmid,y+s*.093,.516],[span,.052,.08])
                D.boxes('mullion',[[x,y,top*.52]for x in np.linspace(a,b,7)],[.083,.131,top-.272])
                D.box('pearl',[b-.08,y,top*.479],[.211,.233,top])
                D.box('brass',[xmid,y-s*.105,1.019],[span,.052,.107])
            if near:
                lattice(D,a+.068,b-.149,y-s*.057,.542,top-.382,count=7)
                if i==0:
                    ad(D,2.336,9.828,y+s*.206,.489,.489,2.403,0 if s<0 else 1)
                    beacon_box(D,11.267,y,-.419)
            if fine:
                for x in np.linspace(a+.475,b-.475,8):
                    D.box('metal',[x,y-s*.021,top-.235],[.043,.159,.218])
                    D.box('silver',[x,y-s*.146,.751],[.056,.042,.74])
                D.tubes('silver',[a,y-s*.153,1.108],[b,y-s*.153,1.108],.037,6)
                D.boxes('white',[[x,y*s*.017,top+.11]for x in np.linspace(a+.215,b-.215,11)],[.04,wid-.32,.043])
        if near:
            for y in [-.921,.921]:
                D.box('metal',[xmid,y,-.407+.024*i],[span,.187,.174])
    add('HeadPivot','Slide3',(PIVOT,0,0))
    add('Cabin','HeadPivot',(0,0,0),-BANK)
    D.post('zincDark',0,0,-.302,.012,1.824,20 if near else 8)
    D.post('white',0,0,2.721,3.054,1.921,22 if near else 8)
    D.box('granite',[1.338,0,-.11],[2.686,3.162,.22])
    D.box('silver',[1.29,0,2.831],[2.67,3.576,.181])
    D.box('rubber',[2.72,0,.015],[.256,3.31,.195])
    D.box('rubber',[2.363,0,2.622],[.939,3.55,.28])
    for s in [-1,1]:
        D.box('white',[.288,s*1.59,.537],[3.063,.199,1.263])
        D.box('serviceGlass',[.4,s*1.592,1.928],[2.912,.122,1.524])
        D.box('pearl',[1.569,s*1.507,1.355],[.472,.314,2.694])
        D.box('rubber',[2.326,s*1.646,1.287],[.952,.214,2.722])
        if near:
            D.box('metal',[.291,s*1.638,1.315],[.116,.144,2.74])
            D.box('aluminium',[-1.032,s*1.418,1.315],[.24,.614,2.785])
            for x in np.arange(1.92,2.86,.161):
                D.box('joint',[x,s*1.756,1.349],[.052,.108,2.717])
                if s<0:D.box('metal',[x,0,2.767],[.071,3.51,.094])
        if fine:
            D.box('linear',[1.087,s*1.274,2.681],[.929,.083,.09])
            D.boxes('mullion',[[.749,s*1.698,.442+.087*t] for t in range(6)],[.676,.031,.037])
            D.box('slate',[1.437,s*1.141,1.186],[.558,.613,.25])
            D.box('glowIce',[1.312,s*1.204,1.324],[.288,.342,.047])
    D.box('pearl',[.061,0,3.191],[1.729,1.806,.339])
    D.box('metal',[.051,0,3.389],[1.567,1.31,.078])
    D.post('amber',.112,1.214,3.054,3.357,.122,8)
    if near:
        for y in [-.362,.362]:
            D.post('joint',-.169,y,3.46,3.506,.329,14)
            D.post('silver',-.169,y,3.507,3.518,.23,12)
        for t in range(11):D.box('marker',[2.547,-1.488+.28*t,.032],[.18,.146,.025],.175)
    add('CabinSeal','Cabin',(DOOR,0,0))
    # Wheel assembly. In the two carriage frames local X points down.
    add('LegAxis','Slide3',(G1,0,-BRACKET),-pi/2-BANK)
    D.box('metal',[.115,0,0],[.278,4.236,1.493])
    for s in [-1,1]:
        y=s*1.633
        D.tubes('silver',[0,y,0],[2.064,y,0],.168,10 if near else 6)
        D.tubes('white',[.05,y,0],[1.62,y,0],.281,10 if near else 6)
        if near:
            D.tubes('metal',[1.61,y,0],[1.74,y,0],.284,10)
            D.tubes('joint',[.241,y,-.34],[1.59,y,-.34],.055,8)
            D.box('amber',[.281,s*2.047,-.132],[.142,.186,.182])
    add('RunningGear','LegAxis',(STRUT,0,0))
    D.box('metal',[-.493,0,0],[.546,3.829,1.052])
    for s in [-1,1]:
        # The second ram also belongs to the fixed carriage, never to the
        # spinning tyre on the opposite side. Both wheels are separate in the demo.
        if getattr(D,'roll_preview',False):D.group('TFU Jetway','RunningGear')
        y=s*1.633
        D.tubes('aluminium',[-2.626,y,0],[-.44,y,0],.147,10 if near else 6)
        D.tubes('pearl',[-1.721,y,0],[-.55,y,0],.229,10 if near else 6)
        if getattr(D,'roll_preview',False):D.group('TFU Jetway','Tyre'+('L' if s<0 else 'R'))
        D.tubes('rubber',[0,y-.447,0],[0,y+.447,0],TYRE,24 if getattr(D,'roll_preview',False) else 16 if near else 8)
        D.tubes('aluminium',[0,y-.486,0],[0,y+.486,0],.347,12 if near else 6)
        if near:
            D.tubes('joint',[0,y-.512,0],[0,y+.512,0],.184,9)
            if getattr(D,'roll_preview',False):D.group('TFU Jetway','RunningGear')
            D.box('marker',[-.564,s*1.895,0],[.191,.13,1.169])
            for side in [-1,1]:
                D.beams('silver',[-.74,y,side*.511],[-1.69,y,0],.136,.116)
        if fine:
            if getattr(D,'roll_preview',False):D.group('TFU Jetway','Tyre'+('L' if s<0 else 'R'))
            for angle in np.linspace(0,TAU,9)[:-1]:
                D.tubes('metal',[.246*cos(angle),y,.246*sin(angle)],[.246*cos(angle),y+s*.521,.246*sin(angle)],.036,6)
    add('Pavement','RunningGear',(TYRE,0,0))
    return joints

def pose(joints,extensions=SLIDES,slope=BANK,turn=0.,head=0.,wheel=STRUT):
    out={}
    for j in joints:
        v=A(j.offset);bank=j.bank;yaw=j.yaw
        if j.name.startswith('Slide'):v=A([extensions[int(j.name[-1])-1],0,0.])
        if j.name=='Turntable':bank=slope;yaw=turn
        if j.name=='Cabin':bank=-slope;yaw=head
        if j.name=='LegAxis':bank=-pi/2-slope
        if j.name=='RunningGear':v=A([wheel,0,0])
        c=cos(bank);s=sin(bank);a=cos(yaw);b=sin(yaw)
        M=np.eye(4)
        M[:3,:3]=A([[a,-b,0],[b,a,0],[0,0,1]])@A([[c,0,-s],[0,1,0],[s,0,c]])
        if j.name=='Cabin':
            M[:3,:3]=A([[c,0,-s],[0,1,0],[s,0,c]])@A([[a,-b,0],[b,a,0],[0,0,1]])
        M[:3,3]=v
        out[j.name]=out[j.parent]@M if j.parent else M
    return out
