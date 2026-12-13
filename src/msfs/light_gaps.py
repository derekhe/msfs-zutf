"""Photometric infill for the darker sides of the passenger concourses."""
from mast_fit import *
from plan import normal,unit
from floodlight import layout
def fit_closer(g,S):
    roads=route_graph(g,S)
    fixed_list=fixed(g,S,roads)
    occupied=[Point(p).buffer(.96)for p in layout()]
    # OSM buildings sometimes depict full roof footprints, and bridge buffers
    # deliberately omit the free pavement towards the head.
    check=STRtree([obj for name,obj in fixed_list if name not in ('central','approach')]+occupied)
    prior=np.array([list(obj.centroid.coords)[0]for name,obj in fixed_list if name.startswith('mast')])
    add={};chosen=[]
    for k in [-1,1]:
        for label,(p,d,a,span) in anchors(k).items():
            i=int(label[:3])
            if i%2 or 141<=i<=145:continue
            head=p+d*(span-.1)
            xy=site(k,head)
            directions=np.array([[x,y*s] for x in np.arange(-8.,-18.3,-1.15) for y in np.arange(14.,28.82,1.22)for s in [-1.,1.]])
            cand=site(k,head+directions[:,:1]*d+directions[:,1:]*normal(d))
            dist=cdist(cand,np.vstack([prior,np.array(chosen).reshape(-1,2)])).min(axis=1)
            ok=dist>45.
            ok[check.query(sh.points(cand),predicate='dwithin',distance=2.51)[0]]=False
            cost=abs(directions[:,0]+8.)*.26+abs(abs(directions[:,1])-19.)*.112-.072*np.minimum(dist,84.)
            cost[~ok]=1.e4
            if not ok.any():
                print('skip',label);continue
            idx=cost.argmin();chosen.append(cand[idx])
            add[label]=dict(at=cand[idx].round(4).tolist(),local=directions[idx].round(4).tolist())
    print('filled',len(add),sorted(add))
    (ROOT/'assets/infill.json').write_text(json.dumps(add,indent=1),'utf8')
if __name__=='__main__':fit_closer(*build_network())
