"""L4 arrivals by road. Continuous two-part kerbs and drop-off islands.
Follow the sweep of the glass wall, then taper back into the two bridge ends.
"""
from plan import *
from math import atan
from envelope import door_data
from trolleys import bank
from transit import board
def cross(y):
    f=wallfront(y)
    amt=ease((abs(A(y))-164.)/33.)
    inner=(f-10.884)*(1.-amt)+196.014*amt
    lim=inner-7.674-(f-209.)*.226*(1.-amt)
    outer=lim-4.41
    left=(174.98+.325*(f-209.))*(1-amt)+177.97*amt
    return f,inner,lim,outer,left

def bollard(p,h=.827,z=.105):
    p=A(p).reshape(-1,2)
    for material,bottom,top,r in [('silver',0,h,.106),('metal',.013,.071,.138),
            ('marker',.443,.528,.108),('slot',.589,.716,.109),('marker',.716,.745,.11),
            ('pearl',h,h+.033,.107)]:
        D.tubes(material,xyz(p,L4+z+bottom),xyz(p,L4+z+top),r,10)
def directory(k,v,no):
    g=k==1
    pair=[('E','F'),('E','F'),('G','H'),('G','H')][no-21] if g else [('A','B'),('A','B'),('B','C'),('B','C'),('C','D'),('C','D')][no-11]
    x0=v+14.4*k
    f,inn,lim,left,a=cross(x0)
    yaw=-atan2(float(wallfront(x0,1))*.77,1.)
    with D.frame([.5*(lim+left),x0,L4+.193],yaw):
        D.box('metal',[0,0,1.124],[.471,.416,2.232])
        D.box('slate',[0,0,.151],[.602,.593,.296])
        caption=str(no)+'/'+pair[0]+'/'+pair[1]+('/国内出发/Domestic Departures' if g else '/国际及地区出发/International Departures')
        board([0.,0,3.619],[0,-k],3.09,2.697,caption,'kerb',back='metal',both=True)
        D.box('silver',[0.,0.,4.995],[3.236,.207,.066])
        D.box('light',[0.,0.,2.218],[2.947,.125,.036])
    D.light('夜景 · 值机导向牌',[(lim+left)/2,x0,L4+2.19],[(lim+left)/2,x0,L4+.15],89.,2.3,(1.,.826,.617),.515)
def lane_lines(a,u,z):
    xy=A([u,a]).T
    D.beams('traffic',xyz(xy[:-1:2],z),xyz(xy[1::2],z),.143,.007)
def deck(k,vehicle):
    a=np.linspace(-199.95,199.95,159)
    f,inn,lim,outer,left=cross(a)
    def curve(x):return np.stack([x,a],axis=1)
    def shape(a,b):return Polygon([*curve(a),*curve(b)[::-1]])
    base=L4+.037
    D.slab('cement',shape(170.+a*0,f+1.72),L4-.142,1.529,'cement')
    D.slab('asphalt',shape(left-.418,inn+.04),base,.195,'concrete')
    D.slab('tile',shape(inn-.027,f+1.4),L4+.114,.357,'cement')
    D.slab('stone',shape(170.+a*0,left-.17),L4+.082,.258,'cement')
    D.bars('concrete',xyz(curve(left-.272),base+.34),.446,.782)
    D.rail('silver',xyz(curve(left-.272),base+.788),.075,7)
    D.bars('stone',xyz(curve(inn),L4+.068),.236,.183)
    # The transfer island finishes in splitter noses to leave merging space.
    group=curve((lim+outer)*.5)
    divider=LineString(group[13:-13]).buffer(2.18,quad_segs=8,cap_style=1)
    D.slab('floorWarm',divider,L4+.188,.252,'concrete')
    for border in outlines(divider):
        D.bars('granite',xyz(border,L4+.142),.17,.105)
    # Passenger strip, contrasting tactile ridges and slab joints.
    for u in [inn+.45,inn+.735,inn+3.491,inn+4.008]:
        D.bars('granite',xyz(curve(u),L4+.118),.074,.012)
    for w in np.arange(3.56,3.99,.082):
        D.bars('warmhotel',xyz(curve(inn+w),L4+.122),.043,.016)
    for v in np.arange(-164.,165.,1.59):
        x=float(wallfront(v))
        D.box('base',[x-5.4,v,L4+.116],[10.618,.016,.007])
    for u in [left+.35,inn-.39]:
        D.bars('traffic',xyz(curve(u),base+.006),.174,.009)
    for u in (outer-.335,lim+.335):
        D.bars('traffic',xyz(curve(u)[10:-10],base+.006),.16,.008)
    for u in [left+(outer-left)/3,left+(outer-left)*2/3,(lim+inn)/2]:
        lane_lines(a[10:-11],u[10:-11],base+.006)
    # Diagonal chevrons at the two ends of the island.
    for sign in [-1,1]:
        for v0 in np.arange(171.,189.,1.238):
            f1,b,c,d,e=cross(sign*v0)
            x=.5*(c+d);span=(189-v0)*.113
            D.bars('traffic',[[x-span,sign*v0,base+.009],[x,sign*(v0+span),base+.009],[x+span,sign*v0,base+.009]],.171,.011)
    doors=A([v for v,n in door_data(k)])
    q=A([v for v in np.arange(-165.,166.,1.71)if min(abs(doors-v))>3.53 and abs((v+18.)%36.-18.)>1.34])
    bollard(np.stack([wallfront(q)-10.028,q],1),z=.112)
    for v,no in door_data(k):
        directory(k,v,no)
        # Zebra stripes centred on each real entrance, with clear aprons on
        # either side and advance arrows in the traffic direction.
        u,curb,near,far,off=cross(v)
        for side,x0,x1 in ((1,near+.057,curb-.135),(-1,off+.07,far-.14)):
            for d in np.arange(-3.42,3.5,.668):
                _,c0,n0,f0,o0=cross(v+d)
                x,y=(n0+.11,c0-.19)if side>0 else(o0+.16,f0-.18)
                D.box('traffic',[(x+y)*.5,v+d,base+.013],[y-x,.374,.009])
            for x in np.linspace(x0+.337,x1-.337,3 if side==1 else 4):
                D.box('traffic',[x,v-k*6.328,base+.012],[.259,3.527,.009])
                D.beams('traffic',[[x+dx,v-k*5.731,base+.012]for dx in [-.61,.61]],
                        [[x,v-k*4.614,base+.012]]*2,.237,.012)
        bollard([[x,v+d]for x in np.linspace(far+.45,near-.45,3)for d in(-4.326,4.326)],z=.188)
        # Nesting trolleys behind the crossing, on the curtain-wall side.
        v0=v-12.65*k
        yaw=k*pi*.5-atan(float(wallfront(v0,1)))
        for j in range(2):
            x=float(wallfront(v0))-3.551-j*.793
            bank(x,v0,L4+.124,yaw,n=8,caption=j==1)
        for v0 in (v-8*k,v+8*k):
            x=float(wallfront(v0))-7.115
            D.box('metal',[x,v0,L4+.627],[.71,.719,1.024])
            D.box('slot',[x-.36,v0,L4+.922],[.041,.561,.211])
            D.box('silver',[x,v0,L4+1.175],[.776,.776,.081])
            D.box('jade',[x-.36,v0,L4+.613],[.03,.608,.263])
        for sign in [-1,1]:
            v0=v+sign*10.35
            if abs(v0)>168:continue
            f0,i0,n0,o0,l0=cross(v0)
            ang=pi*.5*k-atan(float(wallfront(v0,1)))
            cab=sign==-k and no in (12,14,16,21,22,24)
            vehicle(i0-1.697,v0,base+.004,ang,taxi=cab,hero=True)
            if no==21 and cab:
                with D.frame([i0-1.697,v0,base+.004],ang):
                    for key,e in [('112   出发层巡游车  |  Cab lane',.58),('113   入夜的落客层  |  Drop-off at dusk',.82)]:
                        D.camera(key,[6.337,4.118,1.318],[-.624,-1.35,1.897],29.4,clip=.052,ev=e)
                    D.camera('114   天府车道  |  Kerbside canopy',[3.612,5.028,1.47],[-1.06,-4.814,4.121],19.7,clip=.084,ev=.63)
        if no%2:
            v0=v+21.233*k
            if abs(v0)<163.:
                f0,i0,n0,o0,l0=cross(v0)
                vehicle(o0-1.813,v0,base+.004,pi*.5*k-atan(.77*float(wallfront(v0,1))),True)
    for v0 in np.arange(-163.,165.,18.36):
        if min(abs(v0-doors))<7.69:continue
        f0,i0,n0,o0,l0=cross(v0)
        frac=(.515 if v0%31<16 else .172)
        vehicle(l0+(o0-l0)*frac,v0,base+.004,pi*.5*k-atan(.48*float(wallfront(v0,1))),taxi=abs(v0+144.64)<.2 or abs(v0-75.68)<.2,hero=abs(v0+144.64)<10)
    for v in np.arange(-182,192,12.5):
        D.post('cement',193.,v,0,L4-1.5,.88,12)
    if k==1:
        D.camera('101   车道侧门厅  |  Drop-off',[211.762,-114.712,L4+1.82],[215.232,-124.379,L4+3.05],18.25,ev=.89)
        D.camera('102   22 号门  |  Door 22',[187.952,-37.702,L4+1.716],[212.766,-44.815,L4+4.854],26.6,ev=.886)
        D.camera('103   值机导向  |  Directory',[188.048,-42.768,L4+1.927],[192.,-20.247,L4+3.912],34.1,ev=.779)
        D.camera('104   晚间落客  |  Blue hour',[181.953,-148.616,L4+1.63],[212.142,-106.439,L4+9.721],20.8,ev=.735)
    if k<0:
        D.camera('105   T1 国际出发  |  Terminal 1',[176.936,51.14,L4+2.931],[215.381,24.366,L4+5.326],25.2,ev=.592)
