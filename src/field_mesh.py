"""Blender presentation of the same facility network used by the simulator."""
from plan import *
def designator(text):
    # Long optical proportions of runway numerals, with the concrete visible in the counters.
    def glyph(p):
        return Polygon([(a*3.,-b*1.13)for b,a in p])
    zero=glyph([(-4,1),(-3,0),(3,0),(4,1),(4,9),(3,10),(-3,10),(-4,9)])
    inner=glyph([(-2,.91),(2,.91),(2,9.09),(-2,9.09)])
    digits={
      '0':zero.difference(inner),
      '1':glyph([(-2.84,8.84),(.19,10),(1.8,10),(1.8,0),(-.27,0),(-.27,8.7),(-2.84,7.91)]),
      '2':glyph([(-4,0),(4,0),(4,.91),(-2,.91),(-2,1.73),(4,7.41),(4,9),(3,10),(-3,10),(-4,9),(-4,7.67),(-2,7.67),(-2,9.09),(2,9.09),(2,7.76),(-4,2.26)]),
      '9':zero.difference(glyph([(-2,5.16),(2,5.16),(2,9.09),(-2,9.09)])).difference(glyph([(-5,1.81),(2,1.81),(2,4.28),(-5,4.28)])).difference(glyph([(-2,.91),(2,.91),(2,2.61),(-2,2.61)]))}
    for j,d in enumerate(text):
        with D.frame([74.,(1-j*2)*6.31,0]):D.poly('traffic',digits[d],.048)
def touchdown_marks(width,seed):
    rng=np.random.default_rng(seed)
    for y in [-1,1]:
        for _ in range(79):
            start=float(rng.triangular(168,359,663))
            end=start+rng.uniform(7,107)
            lateral=(rng.normal(3.91,.76) if rng.random()<.76 else rng.normal(6.73,.92))*y
            D.box('rubberMark' if rng.random()<.68 else 'slabJoint',[(start+end)*.5,lateral,-.013+rng.random()*.006],[end-start,rng.uniform(.057,.246),.003])
    D.box('asphalt2',[-37,0,-.134],[74,width+.17,.091])
    for x in [-72.,-51.,-30.]:
        for y in [-1.,1.]:
            D.beams('runyellow',[[x,width*.46*y,-.071]],[[x+11.8,0,-.071]],.91,.013)
def draw(g,stands,field):
    D.group(SITE+'/03  跑道及滑行道','机坪边界与道肩')
    from facility import aprons,runway_axes,meta
    from aerodrome import axis_lamps,approach,taxilights,skid
    from xml.etree.ElementTree import Element
    poly=aprons(Element('Airport'),stands)
    voids=[Polygon(site(k,np.asarray(rect(u-2.1,v-2.3,u+2.1,v+2.3).exterior.coords))) for k,u,v in [(1,333,-27),(-1,270,-105)]]
    from interchange import holes
    voids.append(holes().buffer(.86))
    poly=poly.union(rect(-458,-288,458,307)).difference(sh.union_all(voids))
    D.slab('apron',poly,-.091,.71)
    # Flush apron shoulder. No solid curbstone across vehicles or taxiways.
    D.poly('concrete',poly.buffer(.657,quad_segs=2).difference(poly),-.104)
    D.group(SITE+'/03  跑道及滑行道','滑行通道 · 混凝土')
    # Clip intersecting ribbons together. Duplicate coplanar edges used to cast black
    # facets across apron junctions in long aerial views.
    strips=[LineString(field.P[ii]).buffer(12.,cap_style=2,join_style=1,quad_segs=4) for _,ii in field.W['taxiway']]
    paving=sh.union_all(strips).buffer(4.85,quad_segs=3).buffer(-4.85,quad_segs=3).simplify(.135)
    D.poly('asphalt2',paving.buffer(6.,quad_segs=3).simplify(.35),-.257)
    D.poly('apron',paving,-.138)
    for v in [.51,.92]:
        for outline in outlines(paving.buffer(-v,quad_segs=3).simplify(.22)):
            D.ribbon('runyellow',outline,.163,-.111)
    for n,ii in field.W['taxiway']:
        p=field.P[ii]
        if np.min(np.linalg.norm(p,axis=1))>1060:
            D.ribbon('joint',p,.56,-.058)
            D.ribbon('runyellow',p,.323,-.05)
    taxilights(field,paving,poly)
    D.group(SITE+'/03  跑道及滑行道','远机坪引入线')
    for s in stands.values():
        if s['kind']=='gate':continue
        a,b,c=s['lead']
        p=np.array([a,b,c])
        D.ribbon('joint',p,.519,-.057)
        D.ribbon('runyellow',p,.33,-.021)
    for ref,p,q,v in runway_axes():
        D.group(SITE+'/03  跑道及滑行道','RWY '+ref.replace('/',' · '))
        length,width=meta['runways'][ref]
        c=(q+p)/2
        with D.frame([*c,0],atan2(v[1],v[0])):
            D.box('asphalt',[0,0,-.245],[length+136.,width+21.,.23])
            D.box('apron',[0,0,-.122],[length,width,.198])
            xs=np.arange(-length/2+172.,length/2-172,60.)
            D.boxes('traffic',np.stack([xs,xs*0,xs*0+.024],axis=1),[30.,1.14,.015])
            for side in (-1,1):
                D.box('traffic',[0,side*(width*.5-.93),.016],[length,.96,.02])
            axis_lamps(length,width)
            ends=meta['visual_profiles'][ref]['arrival_ends']
            for i,name in enumerate(ref.split('/')):
                with D.frame([(i-.5)*length,0,0],pi*i):
                    D.group(SITE+'/03  跑道及滑行道','RWY '+name+' · 入口')
                    designator(name)
                    if not ends:continue
                    for y in (-1,1):
                        yy=np.arange(2.8,width*.5-1.,3.53)
                        D.boxes('traffic',[[28.,y*t,.018] for t in yy],[38.6,1.79,.019])
                        D.box('traffic',[338.,y*13.1,.018],[49.,7.31,.019])
                        for d in (160,481,625,784,918):
                            for t in range(3 if d<300 else 2 if d<650 else 1):
                                D.box('traffic',[d,y*(12.1+2.7*t),.018],[24.1,1.36,.021])
                    touchdown_marks(width,int(name))
                    approach(name,width,*ends[i][1:])
                    skid(name)
    D.camera('32   全场布局  |  Field',[1601,-5412,9627],[1601,-1085,0],36.9,clip=5)
    D.camera('33   航站区与机坪  |  Infield',[-1828,-1965,1478],[-13,23,0],38.5,clip=3,ev=.19)
    D.camera('34   西侧跑道  |  01',[-1193,-3840,114.],[-1082,-1830,12.],48,clip=2)
