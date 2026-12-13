"""Report protruding interiors against the analytical outer roof."""
from plan import *
def verify():
    path=WORK/'scene.json'
    from retail import eye
    skin=roofplan.difference(eye().buffer(.164))
    results=[];total=0
    with open(WORK/'geometry.bin','rb')as fp:
        for group,desc,sm,slots,n,nf,tex in json.loads(path.read_text('utf8'))['meshes']:
            v=np.fromfile(fp,dtype=np.float32,count=n*3).reshape(-1,3)
            fp.seek(3*nf*4+nf*2+(8*n if tex else 0),1)
            if not group.startswith(('01  ','02  ')):continue
            if not group.split('/')[1].startswith(('02  ','05  ','06  ','07  ','10  ')):continue
            v=v[v[:,2]>18.]
            if not len(v):continue
            u,y=local(-1 if group.startswith('01')else 1,v[:,:2]).T
            z=v[:,2]
            inside=sh.contains_xy(skin,u,y)
            u,y,z=(q[inside]for q in (u,y,z))
            h=edgez(u,y)
            x,top=profiles(np.clip(y,-V,V))
            for j in range(6):
                t=(u-x[:,j])/(x[:,j+1]-x[:,j])
                dz=4*t*(1.-t)*[.18,0,1.725,0,.34,0][j]*(1-ease((abs(y)/V-.82)/.18))
                panel=(1-t)*top[:,j]+t*top[:,j+1]+dz
                h=np.where((t>=-.00003)&(t<=1.00003)&(abs(y)<V),panel,h)
            hits=z-h>.106
            total+=len(hits)
            if np.any(hits):
                i=np.argmax(z-h)
                results.append(dict(name=desc,count=int(hits.sum()),max=float((z-h)[i]),uvz=np.round([u[i],y[i],z[i]],3).tolist()))
    assert fp.closed
    (ROOT/'docs/roof_check.json').write_text(json.dumps(dict(vertices=total,thresholdM=.106,scope='Terminal soffits and public interior meshes above z=18 against main roof. Excludes six open courtyards, the central raised skylight and its 164 mm perimeter frame.',exceptions=results),ensure_ascii=False,indent=2),'utf8')
    print('Inside roof',total,'vertices.',len(results),'protruding units')
    for item in results[:8]:print(item['name'],item['count'],round(item['max'],2),item['uvz'])
if __name__=='__main__':verify()
