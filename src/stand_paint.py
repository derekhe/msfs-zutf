"""Apron lettering and paint layers. Solid primary lanes are native MSFS taxi links."""
from plan import *
PAINT=SITE+'/07  机位标线'
def patch(x,y,dx,dy,z,m):
    D.quads(m,[[[x-dx/2,y-dy/2,z],[x+dx/2,y-dy/2,z],[x+dx/2,y+dy/2,z],[x-dx/2,y+dy/2,z]]])
def plate(x,y,dx,dy,number,z=.026,style='gold'):
    # +X faces the incoming pilot. The lettering reads from -Y to +Y.
    key=(number,style,round(dy/dx,2))
    D.labels.setdefault(key,len(D.labels))
    p=D.world([[x+dx/2,y-dy/2,z],[x+dx/2,y+dy/2,z],[x-dx/2,y+dy/2,z],[x-dx/2,y-dy/2,z]])
    D.signs.append((D.coll,D.part,p,D.flip,key))
def dashed(path,width=.238,step=3.864,z=-.003):
    p=samples(path,step)
    for a,b in zip(p[:-1:2],p[1::2]):
        D.ribbon('runyellow',[a,b],width,z)
def secondary(n,r,alternatives,dist,depth):
    if r<29:return
    for t,letter in [(-1.,'L'),(1.,'R')]:
        if n+letter not in alternatives:continue
        # These painted options are deliberately not duplicate spawn points.
        y=t*min(19.64,r*.548)
        x=min(dist*.79,r+18.91)
        p=bez([x+2.,y*.493],[x-6.,y*.92],[x-9.,y],[x-16.,y],8)
        dash=([[-15.88,y],*p[::-1]])
        dashed(dash)
        D.ribbon('runyellow',[[-15.88,y-1.735],[-15.88,y+1.735]],.19,.002)
        plate(x-9.,y*.921,1.99,5.23,n+letter,z=.014,style='stand')
def remote(n,s,far,ids):
    r=s['radius']
    use=ids.usage(n)
    heavy=r>29.
    front=min(r+1.16,28.41 if heavy else 17.74)
    edge=min(r*.94,far*.58)
    D.group(PAINT,'远机坪 · 机位标线')
    for t in (-1.,1.):
        path=[[-front-1.,(r*.514)*t],[-front*.524,(r-.789)*t],[edge,(r-.789)*t]]
        D.ribbon('stop',path,.234,-.037)
        D.ribbon('traffic',path,.135,-.026,t*.241)
        D.ribbon('traffic',[[-front-.92,t*.42*r],[-front-.92,t*.555*r]],.149,-.019)
        if r>=29.:
            n1=np.arange(0.,4.75,.875)
            for i in n1:
                D.ribbon('stop',[[-front+i,(r-1.4)*t],[-front+i-.74,(r-3.0-i*1.07)*t]],.137,-.018)
    if use in ('freight','isolated'):
        for x1 in np.arange(-front+3.41,edge-1.,4.75):
            patch(x1,r*.785,2.37,.147,-.022,'traffic')
    # One or multiple stop bars depending on the stand envelope.
    patch(-front*.5,0.,front,.331,-.018,'runyellow')
    for dx in ([0.,3.9,7.8,11.47] if heavy else [0.,3.61]):
        patch(-front+dx,0.,.47,4.42,-.013,'joint')
        patch(-front+dx,0.,.275,4.03,-.008,'runyellow')
    p=min(r+5.54,far*.805)
    D.group(PAINT,'远机坪 · 地面号码')
    patch(p,0,4.12,8.63,-.004,'runyellow')
    plate(p,0.,3.61,8.11,n,z=.017)
def wear(n,s):
    D.group(PAINT,'机位 · 胶印')
    rng=np.random.default_rng(sum(ord(c)*3**k for k,c in enumerate(str(n))))
    if rng.random()<.141:return
    heavy=s['heavy']
    def print_at(x,y,w,h,offset=0.):
        x0,x1=x-h*.5,x+h*.5
        y0,y1=y+w*.5,y-w*.5
        z=-.063+offset
        v=[[x0,y0,z],[x0,y1,z],[x1,y1,z],[x1,y0,z]]
        uv=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
        if rng.random()<.5:uv[:,0]=1.-uv[:,0]
        if rng.random()<.5:uv[:,1]=1.-uv[:,1]
        D.send('tyres',v,[0,1,2,0,2,3],uv=uv)
    front=(28.45 if heavy else 19.4)
    print_at(-front+rng.uniform(6.13,8.46),rng.uniform(-.306,.306),4.734,15.36)
    track=rng.uniform(5.25,6.13) if heavy else rng.uniform(3.43,3.89)
    for side in (-1,1):
        print_at(rng.uniform(7.051,10.22),track*side,5.422,rng.uniform(15.48,21.58),.004)
        if heavy:print_at(rng.uniform(6.051,9.22),(track-1.467)*side,5.146,15.481,.013)
def margin_ribbon(mat,path,w,h,offset=0.):
    points=np.asarray(path,dtype=float)
    n=normal(tangents(points,np.linalg.norm(points[0]-points[-1])<.001))
    q=points+n*offset
    line=LineString(D.world(xyz(q,0))[:,:2])
    tree=D.arm_areas
    hits=tree.query(line,predicate='intersects')
    if not len(hits):
        D.ribbon(mat,points,w,h,offset)
        return
    for i in hits:line=line.difference(tree.geometries[i])
    for edge in sh.get_parts(line):
        if edge.geom_type!='LineString' or edge.length<.136:continue
        local=(np.array(edge.coords)-D.T[:2])@D.M[:2,:2]
        D.ribbon(mat,local,w,h)

def stands(g,S,data):
    import stand_ids as ids
    alt={str(v)+t for v in ids.MARS for t in 'LR'}
    for n,s in S.items():
        q=s['xy'];v=s['axis'];r=s['radius']
        far=np.linalg.norm(s['lead'][-1]-q)
        with D.frame([*q,0],atan2(v[1],v[0])):
            wear(n,s)
            D.group(PAINT,'复合机位 · 虚线')
            secondary(n,r,alt,far,0.)
            if s['kind']!='gate':
                remote(n,s,far,ids)
                continue
            front=28.45 if s['heavy'] else 19.61
            D.group(PAINT,'机位安全线及斜纹')
            for t in (-1,1):
                w=t*(r-.82);end=front+2.82
                a=A([[-end,w*.47],[-end*.38,w],[r+.15,w]])
                margin_ribbon('stop',a,.317,-.025)
                margin_ribbon('traffic',a,.173,-.019,t*.342)
                patch(-end,t*r*.56,.19,r*.393,-.02,'traffic')
                # Caution stripe on the outside of the corner.
                yard=A([[-end,.63*w],[-end*.66,.96*w],[-end,.96*w],[-end,.63*w]])
                margin_ribbon('stop',yard,.166,-.016)
                for u in np.arange(.187,.995,.182):
                    d=yard[0]+u*(yard[1]-yard[0])
                    e=yard[0]+u*(yard[2]-yard[0])
                    margin_ribbon('stop',[d,e],.161,-.01)
            x=min(r+5.61,far*.82)
            D.group(PAINT,'地面号码')
            patch(x,0,4.16,8.73,-.005,'runyellow')
            plate(x,0,3.674,8.19,n)
    D.camera('72   西北货运区  |  B25 apron',[-1192.,1393.,356.],[-1228.,2010.,0.],29.,clip=1.,ev=.053)
    D.camera('73   货运机位  |  Freight bays',[-1278.,1911.,40.22],[-1128.,2068.,.2],39.,clip=.35,ev=.122)
    D.camera('74   远机坪  |  Remote stands',[1526.,974.,173.],[1196.,1303.,0.],40.14,clip=.89,ev=.118)
    s=S['233'];v=s['axis'];q=s['xy']
    with D.frame([*q,0],atan2(v[1],v[0])):
        D.camera('50   引入线  |  Stand lead-in',[71.42,2.13,8.35],[-15.45,.18,4.956],34.,clip=.18,ev=.16)
        D.camera('51   复合机位  |  Paired markings',[97.,-64.16,83.31],[-12.694,7.31,0.],44.,clip=.35,ev=.18)
        D.camera('52   成对机位灯箱  |  233 and 233R',[3.8,-12.33,16.88],[-42.66,-22.27,13.837],66,clip=.21,ev=.23)
    D.camera('53   分开的 108L 与 108R  |  Twin stands',[-689,669,101],[-532,603,3.2],40.9,clip=.31,ev=.17)
    D.camera('54   T2 北端  |  North apron',[199,943,198],[433,603,10],41,clip=.62,ev=.21)
