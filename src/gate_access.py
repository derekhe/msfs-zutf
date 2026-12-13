"""Geometry QA for all gate portals. Probe routes are not published directions."""
from paths import *
def probes():
    for k in [-1,1]:
        for n,(p,v,a,l)in anchors(k).items():
            for f in [3,2]:
                q=at_gate(k,n,FLOORS[f])
                define(n+' L'+str(f),'gate','routeN',globalize(k,q),'',[])
            if k<0 and int(n[:3])>=129:
                define(n+' L4','gate','routeN',globalize(k,xyz([p-12*v,p-3.76*v],L4)),'',[])
if __name__=='__main__':
    probes()
    (WORK/'access_probe.json').write_text(json.dumps(dict(routes=D.paths),ensure_ascii=False),'utf8')
