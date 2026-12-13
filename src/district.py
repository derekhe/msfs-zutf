"""Public map context for wide views. Only airfield structures go into the simulator."""
from plan import *
def draw(field):
    data=json.loads((ASSETS/'district.json').read_text('utf8'))['data']
    rng=np.random.default_rng(18838)
    area=Polygon(field.P[field.W['aerodrome'][0][1]]).buffer(0)
    D.group(SITE+'/04  场界与路网','田块、沟渠与路网')
    focus=sh.union_all([rect(-750,-600,750,260),rect(-284,220,284,987)])
    for typ,h,q in data['land']:
        p=Polygon(q).buffer(0)
        if p.is_empty:continue
        if typ in ('commercial','industrial'):
            D.poly('cement',p,-.375)
        elif typ=='grass':
            D.poly('grass' if rng.uniform()<.83 else 'sward',p,-.418)
        elif typ=='forest':
            D.slab('tree1',p,2.8,3.3,'tree2')
    for typ,h,q in data['lake']:
        D.poly('water',Polygon(q).buffer(0),-.362)
    for typ,h,q in data['channel']:
        w={'drain':1.71,'stream':4.61,'river':28.,'canal':5.6}[typ]
        D.ribbon('hedge',q,w+2.02,-.365)
        D.ribbon('water',q,w,-.343)
    for i,(typ,h,q) in enumerate(data['road']):
        w={'motorway':14.,'trunk':12.3,'primary':10.6,'secondary':10.,'tertiary':8.,'residential':6.3,'service':5.4}.get(typ,7.31)
        for line in sh.get_parts(LineString(q).difference(focus)):
            if line.geom_type!='LineString' or line.length<1:continue
            a=np.asarray(line.coords)
            z=-.329+i%6*.007
            D.ribbon('concrete',a,w+1.73,z-.008)
            D.ribbon('asphalt',a,w,z)
            if w>7.43:
                for k in (-1,1):D.ribbon('traffic',a,.225,z+.011,k*(w/2-.52))
                if w>=10.:
                    g=samples(a,8.)
                    D.beams('traffic',xyz(g[:-1:2],z+.013),xyz(g[1::2],z+.013),.212,.011)
                if line.length>69:
                    p=samples(a,58.)[1:-1:2]
                    if len(p):D.boxes('linear',xyz(p,6.13),[.89,.92,.31])
    for k,a in enumerate(outlines(area)):
        D.ribbon('asphalt2',a,4.15,-.28)
        D.bars('mullion',xyz(a,1.03),.116,2.83)
    for i,(typ,h,q) in enumerate(data['building']):
        p=Polygon(q).buffer(0)
        if p.area<24 or p.intersects(focus):continue
        x,y=p.centroid.coords[0]
        if i in (39,41,42,43):
            from freight import warehouse
            warehouse(i,p)
            continue
        if abs(x)<450 and y<1690 and y>650:continue
        if p.area>95000 or p.area<420 and (abs(y)>2800 or x<-1700 or x>2540):continue
        sim=(area.covers(p.centroid) and y<2100 and p.area>1400) or typ=='hangar'
        group=SITE+'/05  工作区' if not sim else '06  空港建筑/02  维修与配套'
        D.group(group,'机库 '+str(i) if typ=='hangar' else '附属楼 '+str((int(x//500),int(y//400))))
        high=(h*3.87 if h else 24.6 if typ=='hangar' else 10.9 if p.area>6000 else 12.24 if p.area>1357 else 7.08)
        base='zincDark' if typ=='hangar' else 'cement'
        upper=str(rng.choice(['zinc','roofCool','plaster','pearl','zinc']))
        D.slab(upper,p,high,high+1.42,base)
        D.slab('aluminium',p.buffer(.43,join_style=2),high+.433,.534,'silver')
        D.poly(upper,p.buffer(-.46,join_style=2),high+.483)
        if high>9:
            for z in np.arange(3.,high-1.,5.1 if typ=='hangar' else 4.1):
                for a in outlines(p.buffer(.083,join_style=2)):
                    D.wall('serviceGlass' if typ!='hangar' else 'window',a,z-1.37,z+.246)
        if p.area>2200:
            for m in [-.3,0,.3]:
                x1=x+(p.bounds[2]-p.bounds[0])*m
                if p.contains(Point(x1,y)):
                    D.box('zincDark',[x1,y,high+.935],[3.7,6.54,.91])
                    D.box('aluminium',[x1,y,high+1.47],[3.82,6.71,.228])
        if typ=='hangar':
            o=sh.orient_polygons(p).exterior.coords[:]
            for a,b in zip(o,o[1:]):
                axis=A(b)-a;length=np.linalg.norm(axis)
                if length<41:continue
                with D.frame([*np.mean([a,b],axis=0),0],atan2(axis[1],axis[0])):
                    D.box('silver',[0,-.16,9.2],[length*.864,.45,18.4])
                    xx=np.arange(-length*.421,length*.424,5.26)
                    D.boxes('white',[[u,-.415,9.56]for u in xx],[.273,.14,18.74])
                    D.box('slate',[0,-.19,20.86],[length*.959,.61,1.35])
                    D.box('linear',[0,-.57,19.85],[length*.532,.22,.19])
