"""Low-relief architectural lettering. The font stays on the build host."""
from modelkit import *
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

class Rings(BasePen):
    def __init__(self,glyphs):
        super().__init__(glyphs)
        self.points=[];self.rings=[]
    def _moveTo(self,p):self.points=[p]
    def _lineTo(self,p):self.points.append(p)
    def _qCurveToOne(self,b,c):
        a=A(self.points[-1]);b=A(b);c=A(c)
        n=min(6,max(2,int(np.sqrt(np.linalg.norm(a-2*b+c)/10.))))
        self.points.extend((1-t)**2*a+2*t*(1-t)*b+t*t*c for t in np.linspace(1/n,1.,n))
    def _curveToOne(self,b,c,d):
        a=A(self.points[-1]);b=A(b);c=A(c);d=A(d)
        self.points.extend((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d for t in np.linspace(.2,1,5))
    def _closePath(self):
        if len(self.points)>2:
            p=Polygon(self.points)
            if not p.is_valid:p=p.buffer(0)
            if not p.is_empty:self.rings.append(p)
        self.points=[]
    _endPath=_closePath

@lru_cache(None)
def typeface():
    f=TTFont(os.environ.get('TFU_FONT','C:/Windows/Fonts/msyhbd.ttc'),fontNumber=0)
    return f.getGlyphSet(),f.getBestCmap()
@lru_cache(None)
def letter(c):
    atlas,mapping=typeface()
    glyph=atlas[mapping[ord(c)]]
    pen=Rings(atlas);glyph.draw(pen)
    if not pen.rings:return glyph.width,None
    p=sh.symmetric_difference_all(pen.rings).simplify(4.1)
    return glyph.width,p

@lru_cache(None)
def run(word):
    offset=0;parts=[]
    for c in word:
        advance,p=letter(c)
        if p is not None:parts.append(sh.affinity.translate(p,offset,0))
        offset+=advance
    g=sh.union_all(parts)
    lower,b,right,t=g.bounds
    return sh.affinity.translate(g,-.5*(lower+right),-.5*(t+b)),right-lower,t-b

def raised(p,facing,word,w,h,col='lemon',edge='brass',depth=.062):
    """Place solid lettering with cap centred on p, in the local vertical plane."""
    g,sx,sy=run(word)
    factor=min(w/sx,h/sy)
    t=sh.constrained_delaunay_triangles(g)
    v=sh.get_coordinates(t).reshape(-1,4,2)[:,:3]
    a,b=v[:,1]-v[:,0],v[:,2]-v[:,0]
    flip=(a[:,0]*b[:,1]<a[:,1]*b[:,0])^D.flip
    v[flip]=v[flip,::-1]
    n=unit(A([*facing[:2],0]))
    basis=np.stack([np.cross(Z,n)*(-1 if D.flip else 1),Z])*factor
    D.send(col,A(p)+v.reshape(-1,2)@basis,np.arange(v.size//2))
    lines=np.concatenate([np.stack([a[:-1],a[1:]],1) for a in outlines(sh.orient_polygons(g))])
    q=A(p)+lines@basis
    D.quads(edge,np.concatenate([q-depth*n,q[:,::-1]],1),D.flip)
