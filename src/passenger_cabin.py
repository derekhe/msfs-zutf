"""Static front vestibule and open door, exclusively for the walkable 233 exhibit.
Original exterior and the animated docking study retain their closed doors.
"""
from airliner import *
from pathlib import Path

def cut_door(v,f,mid,opening):
    # Clip the curved fuselage and its painted stripes to an opening in
    # elevation. Interpolate depth in each triangle, retaining its winding.
    xyz=v[f].astype(float)
    mask=(xyz[:,:,1].mean(1)<-.79)&(xyz[:,:,0].min(1)<-12.14)&(xyz[:,:,0].max(1)>-13.37)
    mask&=(xyz[:,:,2].min(1)<5.46)&(xyz[:,:,2].max(1)>3.45)
    vertices=[v];faces=[f[~mask]];mats=[mid[~mask]]
    n=len(v)
    for vs,material in zip(xyz[mask],mid[mask]):
        q=vs[:,[0,2]]
        g=Polygon(q)
        if g.area<1e-11:
            if opening.contains(Point(q.mean(0))):continue
            new=vs
        elif opening.disjoint(g):new=vs
        else:
            remain=g.difference(opening)
            t=sh.constrained_delaunay_triangles(remain)
            if t.is_empty:continue
            pts=sh.get_coordinates(t).reshape(-1,4,2)[:,:3]
            if g.exterior.is_ccw:pts=pts[:,::-1]
            p=pts.reshape(-1,2)
            bary=np.c_[p,np.ones(len(p))]@np.linalg.inv(np.c_[q,np.ones(3)])
            assert abs(bary).max()<=1.0001
            new=bary@vs
        vertices.append(new)
        faces.append(np.arange(len(new)).reshape(-1,3)+n);n+=len(new)
        mats.append(np.full(len(new)//3,material))
    return np.vstack(vertices).astype('f'),np.vstack(faces).astype('i'),np.concatenate(mats).astype('H')

def vestibule(m,opening):
    m.group('Gauge','样机 · 前舱入口')
    outer=on(A(opening.exterior.coords),-1,.0)
    inner=outer.copy();inner[:,1]=-1.012
    m.strip('cream',outer,inner)
    m.rail('rubber',outer,.024,8)
    m.rail('aluminium',outer+[0.,.057,0],.032,8)
    m.rail('white',inner,.039,8)
    for delta in [.354,.481,.727]:
        lap=outer.copy();lap[:,1]=-2.+delta
        m.rail('pearl',lap,.024,6)
    with m.frame([-12.75,0.,3.5]):
        # A small, original foyer. Relative to the first boarding door.
        m.box('navy',[0,0.,-.068],[2.827,3.967,.128])
        m.box('metal',[0.,-1.691,-.017],[1.136,.822,.042])
        m.box('amberglass',[0.,-1.945,.013],[1.14,.039,.018])
        for side in (-1,1):
            m.box('cream',[side*1.152,-.097,1.134],[.084,2.46,2.27])
            m.box('metal',[side*1.104,.021,.066],[.021,2.117,.126])
            m.box('cream',[side*.947,-1.102,1.076],[.797,.159,2.21])
            m.box('silver',[side*.946,-1.188,.792],[.728,.067,.04])
            m.box('leather',[side*1.167,.113,1.512],[.022,1.826,.059])
            m.box('carWhite',[side*.733,-1.263,1.104],[.24,.138,1.754])
        # The outer seal follows the changing cabin radius.
        for s in (-1,1):
            m.box('rubber',[s*1.457,-1.648,1.295],[.153,.849,2.581])
            m.boxes('joint',[[s*1.361,-1.401-.094*j,1.277]for j in range(7)],[.097,.043,2.553])
        m.box('rubber',[0,-1.51,2.295],[2.932,.835,.528])
        m.box('aluminium',[0,-1.45,2.091],[1.246,.043,.152])
        # Galley modules, recessed latches, countertop and under-cabinet lights.
        m.box('base',[-.963,.041,1.036],[.37,1.802,2.06])
        for j in (-1,0,1):
            y=.084+j*.566
            m.box('silver',[-.711,y,1.615],[.248,.543,.857])
            m.box('wall',[-.576,y,1.615],[.048,.492,.814])
            m.box('joint',[-.538,y+.094,1.346],[.034,.191,.082])
            m.box('pearl',[-.52,y+.084,1.349],[.019,.124,.045])
            m.box('linear',[-.669,y,1.176],[.056,.464,.023])
            m.box('metal',[-.658,y,.502],[.396,.542,.923])
            m.box('soffit',[-.444,y,.559],[.054,.492,.764])
            m.box('slate',[-.403,y,.823],[.074,.283,.087])
            m.box('silver',[-.359,y,.832],[.04,.269,.026])
            m.box('bronze',[-.461,y,.112],[.079,.094,.063])
        m.box('cream',[-.702,.019,1.026],[.624,1.863,.054])
        # Service-side wall and recessed passenger window.
        m.box('white',[0,1.196,1.114],[2.42,.247,2.34])
        m.box('aluminium',[0,1.023,1.051],[1.142,.131,2.109])
        m.box('silk',[0,.929,1.049],[1.077,.097,2.041])
        m.box('pearl',[0,.873,1.227],[.329,.112,.451])
        m.box('glowIce',[0,.806,1.238],[.236,.034,.362])
        m.box('metal',[-.204,.85,.816],[.445,.07,.052])
        m.box('serviceRed',[0,.859,1.835],[.15,.061,.046])
        m.box('seat',[.797,.644,.774],[.572,.39,1.506])
        m.box('leather',[.812,.414,.792],[.536,.124,1.37])
        m.box('seat',[.81,.278,.527],[.541,.183,.814])
        m.box('warmhotel',[.81,.271,1.344],[.393,.206,.221])
        m.box('cedar',[1.017,-.467,1.036],[.135,1.17,2.042])
        for j in range(16):
            m.box('maple',[.939,-.973+j*.068,1.064],[.042,.05,1.983])
        m.box('light',[.942,-.451,1.955],[.084,.889,.046])
        m.box('plaster',[0,0.,2.186],[2.34,2.917,.26])
        m.box('linear',[0.,-.077,2.042],[.343,1.696,.025])
        for side in (-1,1):
            m.box('white',[side*.822,.037,2.059],[.566,2.071,.128])
            m.box('claimLight',[side*.546,.023,1.976],[.057,1.914,.033])
def prepare():
    src=np.load(WORK/'arm_pose.npz')
    meta=json.loads((WORK/'arm_pose.json').read_text('utf8'))
    opening=rounded(-12.75,4.459,1.087,1.946,.15)
    content={};modified={}
    for i,(name,slots,sm) in enumerate(meta['meshes']):
        if not name.startswith('样机 · 客舱'):continue
        v,f,mid=[src[p+str(i)] for p in 'vfm']
        new=cut_door(v,f,mid,opening)
        for key,arr in zip('vfm',new):content[key+str(i)]=arr
        modified[i]=[len(f),len(new[1])]
    m=Model();vestibule(m,opening)
    extra=[]
    for j,obj in enumerate(m.meshes.values(),len(meta['meshes'])):
        extra.append([obj.name,list(obj.slots.keys()),obj.smooth])
        for k,srcarr in zip('vfm',[obj.verts,obj.tris,obj.mids]):content[k+str(j)]=np.concatenate(srcarr)
    assert modified and extra
    np.savez(WORK/'open_door.npz',**content)
    (WORK/'open_door.json').write_text(json.dumps(extra,ensure_ascii=False),'utf8')
    print('233 open cabin',modified,len(extra),'entries')
if __name__=='__main__':prepare()
