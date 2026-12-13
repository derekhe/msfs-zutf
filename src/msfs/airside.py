"""Construct a continuous simulation taxi graph from the public alignment.
All offsets are game approximations, never real-world navigation data.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from survey import load
from sdk import ROOT,WORK,ll
from plan import site,tn,normal,gate_points
from envelope import anchors,surveyed_links
from jetway import layout,arms
from collections import defaultdict
import numpy as np,math,json
from shapely import LineString,Point,STRtree,MultiPoint
import networkx as nx
P,W,N=load()
def unit(q):
    return np.asarray(q)/max(np.linalg.norm(q),1.e-8)
def angle(v):
    return (math.degrees(math.atan2(v[0],v[1]))+22.05)%360.
def turn(d):
    return (d+180)%360-180
def links():
    for k in (-1,1):
        for n,(p,v,a,l) in surveyed_links(k).items():
            w,b,c=layout(n,l)
            root=site(k,p+c*v)
            axis=unit(site(k,p+v)-site(k,p))
            yield n,root,axis,k
def market():
    # Orient inward parking leads consistently, nose first.
    cand={}
    numbered=N['parking_position']
    for ref,idx in W['parking_position']:
        labels={i:numbered[i] for i in idx if i in numbered}
        if not labels and ref:labels={idx[-1]:ref}
        for i,m in labels.items():
            rank=idx.index(i)
            ids=(idx[rank:] if rank<len(idx)*.5 else idx[:rank+1][::-1])
            if len(ids)<2:continue
            q=P[ids]
            if m not in cand or np.sum(np.linalg.norm(np.diff(q,axis=0),axis=1))>cand[m][0]:
                cand[m]=(LineString(q).length,q[0],unit(q[1]-q[0]),ids)
    return cand
def assess():
    known=market()
    for n,root,v,k in links():
        label=n[:3]
        if label in known:
            _,q,aim,ids=known[label]
            if np.dot(q-root,aim)<-20.:aim=-aim
            delta=q-root
            print(label,'off',*(str(round(x)) for x in (delta@aim,delta@normal(aim))),'deg',round(turn(angle(aim)-angle(v))))
if __name__=='__main__':assess()

from scipy.spatial import cKDTree
from scipy.optimize import least_squares
def taxi_graph():
    g=nx.Graph()
    for kind in ('taxiway','runway'):
        for name,ix in W[kind]:
            for u,v in zip(ix,ix[1:]):
                if u==v:continue
                d=np.linalg.norm(P[v]-P[u])
                if d<.01:continue
                g.add_edge(u,v,length=float(d),name=name,kind=kind)
    for i in g:g.nodes[i]['xy']=P[i]
    return g
def angle_norm(v):return np.arctan2(v[:,1],v[:,0])
def rot(a):return np.stack([np.cos(a),np.sin(a)],-1)
def pier_positions():
    known=market()
    data=[];names=[];pivot_adjustments={}
    from jetway import pair_offset
    import stand_ids as ids
    for group,orig,base,k in links():
        children=ids.mapping(group)
        for ix,label in enumerate(children):
            n=int(group[:3])
            wing=ids.span(label)
            pitch=wing*.5+(.48 if wing>40 else 1.02)
            size={80.:43.15,68.5:40.15,65.:39.37}.get(wing,31.62)
            shift=21.4 if wing>40 else 18.65
            a=base;o=orig
            if len(children)>1:
                sense=(-1 if ix==0 else 1)*(1 if k<0 else -1)
                # Split barrel centres follow the actual fixed head, not
                # the original bearing of the outdoor aircraft lead.
                arm=anchors(k)[group][1]
                normal_axis=unit(site(k,arm)-site(k,np.zeros(2)))
                # Keep the original 2.22 m parking-fit datum so the surveyed
                # lead-ins and validated stands stay put when widening the head.
                o=orig+2.22*sense*normal(normal_axis)
                pivot_adjustments[label]=(pair_offset(n)-2.22)*sense*normal(normal_axis)
                spread={108:.546,120:.697,137:.591,139:.458,203:.625}[n]
                mean={108:.481,120:.115,137:-.24,139:.31,203:.423}[n]
                a=rot(angle_norm(base.reshape(1,2))[0]+mean+sense*spread)
            if label in known:
                _,q,aim,idx=known[label]
                if aim@a>.72:
                    a=unit(aim*.82+.18*a)
                    size=np.clip((q-o)@a+(.84*pitch),size-3.4,size+4)
                    shift=np.clip((q-o)@normal(a),shift-2.25,shift+2.55)
            names.append((label,group))
            data.append([*o,*a,size,shift,pitch])
    A=np.array(data);h=angle_norm(A[:,2:4])
    O=A[:,:2];front=A[:,4];left=A[:,5];r=A[:,6]
    def centers(s):
        x,y,z=s.reshape(3,-1)
        d=rot(h+.096*z)
        return O+d*(front+x*3.88)[:,None]+normal(d)*(left+y*2.18)[:,None],d
    ns=len(names)
    z=np.zeros(ns*3);c,v=centers(z)
    pairs=np.array(list(cKDTree(c).query_pairs(105.)))
    i,j=pairs.T
    other=[(u,v)for u,v in cKDTree(c).sparse_distance_matrix(cKDTree(O),82,output_type='dict') if u!=v]
    a,b=np.array(other).T
    # Fit parked headings to the apron, keeping adequate separation between AI bays.
    def loss(s):
        c,axes=centers(s)
        gap=np.linalg.norm(c[i]-c[j],axis=1)-r[i]-r[j]-1.1
        corners=np.linalg.norm(c[a]-O[b],axis=1)-r[a]-6.25
        return np.r_[s,2.*np.minimum(gap,0),1.28*np.minimum(corners,0)]
    from scipy.sparse import lil_matrix
    J=lil_matrix((len(loss(z)),ns*3),dtype=int)
    J.setdiag(1)
    for m,(u,v) in enumerate(pairs):J[3*ns+m,[u,u+ns,u+ns*2,v,v+ns,v+ns*2]]=1
    for m,u in enumerate(a):J[3*ns+len(i)+m,[u,u+ns,u+ns*2]]=1
    s=least_squares(loss,z,jac_sparsity=J.tocsr(),bounds=(-1.65,1.65),max_nfev=16,ftol=1.e-5).x
    c,axes=centers(s)
    for u,v in pairs:
        dist=np.linalg.norm(c[u]-c[v])
        if dist<r[u]+r[v]+.62:
            for k in sorted([u,v],key=lambda k:-r[k]):
                r[k]=min(r[k],max(18.2,dist-r[u+v-k]-.72))
    result={}
    for j,(label,n) in enumerate(names):
        result[label]=dict(number=ids.split(label)[0],suffix=ids.split(label)[1],group=n,xy=c[j],axis=axes[j],pivot=O[j]+pivot_adjustments.get(label,0.),radius=float(r[j]),heavy=r[j]>30,kind='gate')
    return result
def connect(g,stands,limit=370):
    # Intersect the straight stop line with the closest crossing taxi lane.
    edges=[(u,v)for u,v,d in g.edges(data=True) if d['kind']=='taxiway']
    L=[LineString([g.nodes[u]['xy'],g.nodes[v]['xy']])for u,v in edges]
    tree=STRtree(L)
    candidates=[]
    for n,s in stands.items():
        c,v,r=s['xy'],s['axis'],s['radius']
        best=None
        nearby=tree.query(Point(c).buffer(limit))
        for k in nearby:
            e=edges[k];u,w=e
            a,b=g.nodes[u]['xy'],g.nodes[w]['xy']
            mid=(a+b)/2
            if (mid-c)@v<r*.65 or (mid-c)@v>limit:continue
            # Prefer a lateral trunk lane or an existing lead aligned with the spot.
            d=b-a;t=normal(v)
            dot=t@d
            f=(-(a-c)@t)/dot if abs(dot)>.001 else ((c-a)@d)/(d@d)
            projected=a+np.clip(f,0.,1.)*d
            dist=(projected-c)@v;err=abs((projected-c)@t)
            if dist<r*.87 or dist>limit:continue
            score=dist+err*2.93+abs(unit(d)@v)*10
            if best is None or score<best[0]:best=(score,e,projected)
        if best is None:raise RuntimeError('Unconnected bay '+n)
        score,(u,w),target=best
        candidates.append(((u,w),n,target))
    # Split shared segments in distance order, including segments shared by several leads.
    groups=defaultdict(list)
    for e,n,p in candidates:groups[e].append((n,p))
    nextid=max(g)+1
    for (u,w),pairs in groups.items():
        start=u;end=w
        src=g.nodes[u]['xy']
        d=dict(g.get_edge_data(u,w))
        for n,x in sorted(pairs,key=lambda npair:np.linalg.norm(npair[1]-src)):
            s=stands[n]
            a,b=g.nodes[start]['xy'],g.nodes[w]['xy']
            if np.linalg.norm(x-a)<2.:join=start
            elif np.linalg.norm(x-b)<2.:join=w
            else:
                join=nextid;nextid+=1
                g.add_node(join,xy=x)
                g.remove_edge(start,w)
                g.add_edge(start,join,**dict(d,length=float(np.linalg.norm(x-a))))
                g.add_edge(join,w,**dict(d,length=float(np.linalg.norm(x-b))))
                start=join
            c=s['xy'];target=g.nodes[join]['xy']
            ahead=(target-c)@s['axis']
            s['lead']=[c,c+s['axis']*min(27.,ahead*.5),target]
            s['join']=join
    return g
def report(g,S):
    print('taxi graph',len(g),g.number_of_edges(),[len(c) for c in sorted(nx.connected_components(g),key=len,reverse=True)][:12])
    base=max(nx.connected_components(g),key=len)
    print('stands',len(S),'heavy',sum(s['heavy'] for s in S.values()),'outliers',[n for n,s in S.items() if s['join'] not in base])
    bad=[];cl=[]
    for i,(n,s) in enumerate(S.items()):
        for m,t in list(S.items())[i+1:]:
            clearance=np.linalg.norm(t['xy']-s['xy'])-s['radius']-t['radius']
            if clearance<-.01:bad.append((n,m,round(clearance,1)))
        l=LineString(s['lead'])
        for m,t in S.items():
            if m!=n and l.distance(Point(t['xy']))<t['radius']-1.:cl.append((n,m))
    print('overlaps',len(bad),bad[:9],'leads through other stands',len(cl),cl[:14])
def primary():
    S=pier_positions()
    g=connect(taxi_graph(),S)
    report(g,S)
    return g,S

def remote_aprons():
    # Primary stands are mutually exclusive with their left/right alternatives.
    import stand_ids as ids
    R={}
    def stand(n,x,y,axis,r=19.15,zone='ramp'):
        r=ids.span(n)/2+.54
        zone='cargo' if ids.usage(n)=='freight' else 'ramp'
        R[str(n)]=dict(number=n,group=str(n),xy=np.array([x,y],float),axis=unit(axis),pivot=None,radius=r,heavy=r>30,kind=zone)
    def row(start,end,p,q,outward,r=19.15,zone='ramp'):
        ns=range(start,end+1)
        radii=np.array([ids.span(n)/2+.54 for n in ns])
        spans=radii[1:]+radii[:-1]+1.1
        dist=np.linalg.norm(np.subtract(q,p))
        gaps=spans+max(0,(dist-spans.sum())/len(spans))
        chain=np.r_[0,np.cumsum(gaps)]-gaps.sum()*.5
        mid=(np.array(p)+q)*.5
        for n,position in zip(ns,chain):
            stand(n,*(mid+position*unit(np.subtract(q,p))),outward,r,zone)
    east=(1,0);west=(-1,0);south=(0,-1);north=(0,1)
    row(161,165,(-149,-894),(-319,-894),north)
    row(166,167,(-637,-944),(-743,-944),north,34.2)
    # Block between L6, L7, L8 on the west side.
    row(168,174,(-602,-724),(-602,-427),east,20.12)
    row(175,179,(-741,-435),(-741,-705),west,30.7)
    stand(180,-646,285,(-.81,-.58),19.2)
    stand(181,-678,326,(-.81,-.58),19.2)
    row(182,185,(-694,864),(-553,864),south)
    row(186,188,(-372,851),(-290,851),south)
    stand(190,-789,1151,south,28.2)
    row(261,265,(149,-892),(317,-892),north)
    row(266,268,(614,-906),(774,-906),north,33.1)
    row(269,275,(580,-715),(580,-413),west,20.25)
    row(276,280,(747,-423),(747,-706),east,33.)
    row(281,282,(792,287),(738,287),south)
    row(283,286,(684,307),(684,434),west,19.)
    row(287,288,(742,424),(792,424),north,20.)
    row(289,293,(795,696),(585,696),north,20.)
    row(294,296,(398,838),(301,838),south)
    # The north-west and north-east aprons include larger freight bays.
    row(501,503,(-805,1849),(-805,1988),west,30.,'cargo')
    row(504,512,(-894,2071),(-1518,2071),south,34.65,'cargo')
    row(513,515,(-1655,1996),(-1655,1855),east,31.5,'cargo')
    # Sole stand on the separate open-map pad south of B25. 20-9B labels it 500.
    pad=next(P[index] for _,index in W['apron'] if np.linalg.norm(P[index].mean(axis=0)-[-1413.,1915.])<50.)
    stand(500,*((pad.min(axis=0)+pad.max(axis=0))*.5),north)
    row(601,604,(1061,686),(1061,863),west,25.4,'cargo')
    row(605,607,(1071,1156),(1071,1354),east,36.,'cargo')
    row(608,612,(1219,1367),(1219,1145),west,23.7,'cargo')
    row(613,617,(1343,1145),(1343,1367),east,23.7,'cargo')
    row(618,622,(1486,1367),(1486,1145),west,23.7,'cargo')
    row(623,627,(1609,1145),(1609,1367),east,23.7,'cargo')
    row(628,634,(814,1480),(814,1842),east,27.,'cargo')
    row(635,644,(1030,1614),(1632,1614),south,29.,'cargo')
    return R
def build_network():
    S={**pier_positions(),**remote_aprons()}
    g=connect(taxi_graph(),S,435)
    report(g,S)
    return g,S
