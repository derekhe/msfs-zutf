"""Far view context unique to Blender. Resample WGS84 Mapzen/Skadi elevations to local metres."""
import gzip
from plan import *
from scipy.ndimage import map_coordinates, gaussian_filter
file=ASSETS/'landform.npz'
def convert():
    block=gzip.decompress((ROOT/'research/N30E104.hgt.gz').read_bytes())
    h=np.frombuffer(block,'>i2')
    n=round(len(h)**.5)
    h=h.reshape(n,n).astype(np.float32)
    s=np.r_[-18600:-6000:155,-6000:6000:44,6000:18601:155].astype(np.float32)
    x,y=np.meshgrid(s.astype(float)-22.,s.astype(float)-6.)
    b=radians(22.05)
    lon=104.442+(x*cos(b)+y*sin(b))/96185.
    lat=30.314+(y*cos(b)-x*sin(b))/110858.
    alt=map_coordinates(h,[(31.-lat)*(n-1),(lon-104.)*(n-1)],order=1)
    assert alt.min()>-200.
    np.savez_compressed(file,axis=s,heights=np.rint(alt*10).astype(np.int16))
    print('Elevation range in metres',n,alt.min(),alt.max())
def terrain():
    d=np.load(file)
    s=d['axis'].astype(float)
    pts=np.stack(np.meshgrid(s,s),axis=2)
    source=json.loads((ASSETS/'airfield.json').read_text('utf8'))
    outline=Polygon(np.array(source['points'])[source['ways']['aerodrome'][0][1]]).buffer(0)
    land=outline.buffer(119).union(rect(-2280,1340,2140,3040)).simplify(6.4)
    D.group(SITE,'背景 · 绿带')
    D.slab('grass',land.difference(rect(-480,-300,480,300)),-.51,0)
    D.group(SITE,'盆地远景 · Mapzen')
    xx,yy=pts[:,:,0],pts[:,:,1]
    dist=sh.distance(land.simplify(75),sh.points(pts))
    blend=np.clip((dist-375)/1354.,0.,1.)
    blend=blend*blend*(3-2*blend)
    alt=gaussian_filter(d['heights'].astype(float)*.1,.652)
    height=-.683+blend*(alt-441.1)
    # Slightly curved for a natural distant horizon.
    height-=blend*(xx**2+yy**2)/12742000.
    # Do not run the distant catchment surface through stair and lift wells.
    rows,cols=height.shape
    k=np.arange(rows*cols).reshape(rows,cols)[:-1,:-1].ravel()
    f=k[:,None]+np.array([0,1,cols+1,0,cols+1,cols])
    mid=pts.reshape(-1,2)[f[:,[0,2]]].mean(axis=1)
    keep=(abs(mid[:,0])>354.)|(mid[:,1]<-156.)|(mid[:,1]>318.)
    D.send('basin',xyz(pts,height),f[keep],True)
if __name__=='__main__':convert()
