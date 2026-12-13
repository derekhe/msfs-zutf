"""Landscaped air wells. Blue-grey ridges at T1, forest walkway and paifang at T2."""
from plan import *
from urban import trees
from transit import guard
import random
def stand_of_trees(q,base,seed):
    """Branch hierarchies and leaf sprays for garden cameras at walking height."""
    rng=np.random.default_rng(seed)
    for i,(x,y) in enumerate(q):
        h=rng.uniform(9.2,17.9)
        a=np.array([x,y,base])
        b=a+np.r_[rng.uniform(-.77,.77,2),h*.73]
        D.tubes('bark',a,b,.16,9,.057)
        for j in range(11):
            angle=(j*2.398+i)
            vec=A([cos(angle),sin(angle),0.])
            t=j/11
            start=(1-t*.74-.29)*a+(t*.74+.29)*b
            end=start+h*(.108+.101*rng.random())*vec*(1-t*.61)+Z*rng.uniform(1.42,3.69)
            mid=(start+end)*.5-Z*.35
            D.tubes('bark',start,mid,.083,6,.038)
            D.tubes('bark',mid,end,.038,6,.014)
            twig=end+rng.uniform(-1.,1.,(7,3))*[1.46,1.49,1.65]
            D.tubes('bark',mid,twig,.025,5,.008)
            from planting import sprays
            sprays(np.repeat(twig,3,axis=0)+rng.normal(0,.252,(21,3)),rng.normal(0,1,(21,3)),rng.uniform(1.17,1.75,21),rng)
            center=np.repeat(twig,6,axis=0)+rng.normal(0,.237,(42,3))
            axis=unit(rng.normal(0.,1.,(42,3)))*rng.uniform(.115,.246,(42,1))
            side=unit(np.cross(axis,Z))*rng.uniform(.073,.143,(42,1))
            verts=np.stack([center-axis,center+side,center+axis,center-side,center+Z*.124],axis=1)
            f=np.arange(len(verts))[:,None]*5+np.array([0,1,4,1,2,4,2,3,4,3,0,4])
            D.send(['tree1','tree2','tree2','tree3'][(j+i)%4],verts,f)
def paifang():
    # Three stepped bays with upturned eaves, turned purlins and stone plinths.
    for y in [-6.35,-2.65,2.65,6.35]:
        h=6.7 if abs(y)<4 else 4.68
        D.box('darkwood',[0,y,h*.5],[.55,.55,h])
        D.box('granite',[0,y,.43],[.84,.84,.87])
        D.box('metal',[0,y,.98],[.7,.7,.27])
        for q in [-1,1]:
            D.beams('darkwood',[0,y,h-1.52],[0,y+q*1.04,h-.45],.28,.28)
            D.box('gold',[0,y,h-.72],[.68,.66,.08])
    for y,half,z in [(-4.56,2.8,4.67),(4.56,2.8,4.67),(0,4.18,6.64)]:
        D.box('darkwood',[0,y,z-.61],[.57,half*1.83,.84])
        for t in [-.99,-.82,-.24]:D.box('metal',[0,y,z+t],[.81,half*1.82,.11])
        for s in [-1,1]:
            Y0=np.linspace(-1.,1.,35)
            Q=[]
            for r in np.linspace(0.,1.,9):
                h=z+1.25*(1-r)**2+.77*Y0**4*(r+.25)
                Q.append(xyz(np.stack([Y0*0+s*1.61*r,y+Y0*half*(.86+.14*r)],axis=1),h))
            Q=np.array(Q)
            D.grid('slate',Q,s<0,True)
            D.bars('metal',Q[-1],.21,.16)
            for row in Q.transpose(1,0,2):D.rail('mullion',row+Z*.067,.091,6)
            D.rail('metal',Q[0]+Z*.11,.173,8)
            D.box('navy',[s*.39,0,5.86],[.26,4.19,1.034])
            D.label([s*.533,0,5.86],[s,0],3.92,.94,'苍  山  幽  径','gold')
def court(k):
    group(k,GARDEN,'景观庭院 · 林下与铺地')
    rng=random.Random(105)
    for i,g in enumerate(patios):
        D.slab('soil',g.buffer(1.81),.09,.32)
        D.slab('grass',g.buffer(.61),.29,.21)
        for p in outlines(g.buffer(-2.64)):
            D.ribbon('stone',p,.86,.32)
        a,b,c,d=g.bounds
        q=[]
        for j in range(round(g.area/35)):
            x,y=rng.uniform(a,c),rng.uniform(b,d)
            if g.buffer(-1.).contains(Point(x,y)) and (i!=2 or abs(y)>9.7):
                q.append((x,y))
        if i!=2:trees(q,1.3,.27,seed=721+i)
        else:
            stand_of_trees(q[::2],.27,721)
            if k>0:
                near=[(439.,8.),(446.,-7.2),(450.,-9.),(456.2,8.6),(465.,10.7),(468.,-5.47),(473.,-4.46),(476.,12.7)]
                stand_of_trees(near,2.01,45)
                for s in [-1,1]:
                    stand_of_trees([(441.,s*16),(449.,s*17),(458.,s*17),(463.,s*13.)],3.76,345+int(s))
            trees(q,.47,.27,seed=882)
            trees([(x,y) for x,y in q if abs(y)>15],1.2,.27,seed=271)
    if k==1:
        group(k,GARDEN,'青城山意境 · 栈道与牌坊')
        p=spline([[418.,0],[431.,0],[441.,-1],[457.,0],[466.,2.5],[483.,4.42],[497.,4.78],[510.,0]],1.9)
        n=normal(tangents(p))
        sub=samples(p,.265);perp=normal(tangents(sub))
        D.beams('walnut',xyz(sub-2.101*perp,L3+.006),xyz(sub+2.101*perp,L3+.006),.016,.011)
        D.slab('maple',pathbuf(p,4.25),L3,.64,'darkwood')
        for s in [-1,1]:
            q=p+n*2.11*s
            guard(q,L3)
            close=samples(q,.22)
            D.beams('aluminium',xyz(close[1:],L3+.17),xyz(close[:-1],L3+1.12),.01,.012)
            D.beams('aluminium',xyz(close[:-1],L3+.17),xyz(close[1:],L3+1.12),.01,.012)
            D.bars('walnut',xyz(q,L3+1.19),.16,.142)
            D.bars('metal',xyz(q,L3-.53),.31,.23)
            D.beams('bark',xyz(p[::6],6),xyz(q[::6],L3-.27),.49,.51)
        D.tubes('bark',xyz(p[::6],.11),xyz(p[::6],L3-.6),.61,9)
        with D.frame([452,-.57,L3],.145):paifang()
        D.camera('16   青城山意境  |  T2 garden',[481,4.72,L3+1.65],[450,-.79,L3+3.45],35,ev=.8)
    else:
        group(k,GARDEN,'锦绣蜀山 · 五重山影')
        for j,m in enumerate(['slate','mullion','jade','hedge','tree2']):
            ys=np.linspace(-1,1,66)
            crest=9.7-1.06*j+3.4*np.sin(ys*4.3-.34*j)+1.22*np.cos(ys*12.6+j)+.69*np.sin(ys*31+1.83*j)+.25*np.cos(ys*72)
            p=np.stack([ys*0+445.+j*6,ys*(29.-2.31*j)],axis=1)
            D.wall(m,p,.05,crest)
            D.bars('cream',xyz(p,crest),.216,.21)
            D.bars('gold',xyz(p,crest-.248),.255,.17)
        D.slab('water',sh.affinity.scale(circle(431.,0,11),.66,1.7),.57,.261)
