"""Three-dimensional interpretation of the airside Sanxingdui exhibition wall."""
from plan import *
from transit import board
def gilt_tree(x,y,z):
    with D.frame([x,y,z]):
        D.post('bronze',0,0,.016,.114,.849,30)
        D.post('brass',0,0,.102,.146,.766,30)
        D.post('bronze',0,0,.131,.49,.341,18,.115)
        D.post('copper',0,0,.48,4.736,.061,12,.031)
        for k in range(3):
            with D.frame(angle=TAU*k/3):
                curve=bez([.053,0,.49],[.37,0,.62],[.436,0,.152],[.743,0,.145],11)
                D.rail('copper',curve,.078,8)
        def bud(x,y,h,r=.133):
            D.post('gold',x,y,h-.052,h+.029,.073,11)
            for i in range(6):
                with D.frame([x,y,h],i*TAU/6):
                    D.rail('copper',bez([0,0,0],[r*.1,0,.114],[r*1.18,0,.17],[r,0,.124],7),.018,5)
        for j,z0 in enumerate([.47,1.67,2.89]):
            D.post('bronze',0,0,z0,z0+.15,.165,14,.108)
            D.post('brass',0,0,z0+.14,z0+.2,.125,15,.16)
            for k in range(3):
                with D.frame(angle=TAU*k/3+.48*j+.17):
                    r=.963-.074*j
                    p=bez([.02,0,z0+.13],[.154,0,z0+1.536],[r-.19,0,z0+1.616],[r,0,z0+.718],21)
                    D.rail('copper',p,.039,8)
                    D.post('brass',r,0,z0+.679,z0+.758,.084,10)
                    D.post('copper',r,0,z0+.52,z0+.682,.128,8,.044)
                    D.post('amber',r,0,z0+.516,z0+.55,.079,8)
                    bud(*p[13])
                    for side in (-1.,1.):
                        p=bez([r,0,z0+.659],[r,.185*side,z0+.59],[r,.091*side,z0+.518],[r,.177*side,z0+.457],9)
                        D.rail('copper',p,.016,5)
        bud(0.,0.,4.73,.193)
def crest(x0,width,y,z,phase):
    # Each cut acrylic profile carries a different crop of the same commissioned mural.
    count=round(width/.317)
    s=np.linspace(0,1,count+1)
    h=3.54+.896*np.sin(9.1*s+phase)+.59*np.cos(13.56*s+.52*phase)+.386*np.sin(22.41*s+phase)+.86*np.sin(pi*s)
    h*=.51+.49*np.clip(8.*np.minimum(s,1.-s),0.,1.)
    x=x0+s*width
    wave=.201*np.sin(s*TAU*2+phase)
    for j in range(count):
        a,b=x[j],x[j+1]-.049
        t0,t1=s[j],s[j+1]
        f=.5*(h[j]+h[j+1])
        front=y+.45+wave[j]
        back=y+1.38
        base=z+.115
        outline=A([[front+.28,base],[front+.096,base+.186],[front,base+.871],[front-.164,base+f*.58],[front-.180,base+f-.284],[front-.076,base+f-.064],[front+.116,base+f],[back-.18,base+f],[back,base+f-.29],[back,base]])
        # Curved leading edge. Front faces sample the continuous print; side faces
        # use the same artwork as the real installation seen at an oblique angle.
        poly=Polygon(outline)
        for side,xx in enumerate([a,b]):
            v=np.c_[np.full(len(outline),xx),outline]
            tri=np.array([[0,i+1,i]for i in range(1,len(v)-1)])
            if side==0:tri=tri[:,::-1]
            u=(v[:,1]-front)/width*(-.88 if side==0 else .88)+.027+.949*t0
            u=np.clip(u,.001,.999)
            D.send('display_shu',v,tri,uv=np.c_[u,(v[:,2]-z)/6.94])
        t=np.vstack([outline,outline[:1]])
        v=np.stack([np.c_[np.full(len(t),xx),t]for xx in [a,b]],axis=1)
        uv=np.stack([np.c_[np.full(len(t),.03+.941*k),(t[:,1]-z)/6.94] for k in (t0,t1)],axis=1)
        q=np.arange(len(outline))[:,None]*2+np.array([0,1,3,0,3,2])
        D.send('display_shu',v.reshape(-1,3),q.reshape(-1,3),uv=uv.reshape(-1,2))
        if j%2==0:
            D.rail('brass' if j%4 else 'ice',v[:7,0],.012,4)
    D.box('slate',[x0+width*.5,y+1.,z+.083],[width,1.14,.147])
def gallery(y,z,extent):
    D.group(LINK+'/01  空侧连廊','古蜀文明 · 山形展陈与神树')
    # The exhibition sits behind a stanchion line, with a clear walking band on its south.
    for j,x in enumerate(np.arange(-137,129,34.)):
        crest(x+9.67,22.9,y+3.775,z,2.9*j)
        if j in [0,3,6]:
            gilt_tree(x+2.,y+4.211,z)
        else:
            dirs=np.linspace(0,2*pi,17)
            D.post('brass',x+2.,y+4.3,z,z+.16,.774,25)
            D.post('slate',x+2.,y+4.3,z+.152,z+.94,.47,22)
            for i in range(3):
                D.rail('brass',np.stack([x+2.+(.813-i*.18)*np.cos(dirs),np.full(len(dirs),y+4.22),z+2.+(.813-i*.18)*np.sin(dirs)],1),.063,7)
        with D.frame((x+6.327,y+5.,z),0):
            # Round-ended ivory exhibit wall with a low illuminated vitrine.
            for r in [-1.,1.]:
                D.box('jade',[r*2.573,0,2.97],[.123,.4,5.28])
                D.box('linear',[r*2.553,-.21,2.926],[.068,.071,4.86])
            D.box('white',[0,0,2.99],[5.,.42,5.693])
            D.box('white',[0,0,2.98],[4.677,.476,5.96])
            board([-.563,-.293,3.35],[0,-1],3.21,1.438,['通天神树|Sacred Tree','三星堆|Sanxingdui','青铜时代|Bronze Age'][j%3],'pale','white')
            board([-.76,-.265,2.4],[0,-1],2.873,.217,'古 蜀 文 明    ·    A N C I E N T   S H U','jade','white')
            D.box('walnut',[.989,-.64,1.19],[1.91,.91,.113])
            D.box('clear',[.989,-.64,1.73],[1.889,.867,1.01])
            for n in [-1.,1.]:
                D.post('brass',.994+n*.445,-.655,1.26,1.87,.171,12,.082)
        for xx in [x+10.48,x+31.861]:
            D.box('jade',[xx,y+3.59,z+2.55],[.169,.31,3.51])
            D.box('linear',[xx,y+3.405,z+2.55],[.103,.092,3.31])
    D.group(LINK+'/01  空侧连廊','铜质围栏与展览告示')
    for x in [-137,-103,-69,-35,-1,33,67,101]:
        for i,x0 in enumerate(np.linspace(x,x+32,14)):
            t=y+2.892
            D.post('bronze',x0,t,z+.01,z+.077,.224,12,.167)
            D.post('copper',x0,t,z+.06,z+1.01,.028,8)
            D.post('brass',x0,t,z+.938,z+1.03,.044,8)
            if i%5==0:
                D.box('metal',[x0,t,z+1.26],[.326,.074,.491])
                D.label([x0,t-.045,z+1.26],[0,-1],.29,.46,'请勿进入|禁止触摸','notice')
        D.box('darkwood',[x+16.,y+2.892,z+.944],[32.04,.043,.07])
    D.group(LINK+'/01  空侧连廊','展廊吊顶 · 嵌灯与反光地坪')
    D.box('granite',[0,y+2.44,z+.013],[extent-.4,.11,.023])
    D.box('galleryFloor',[0,y,z+.006],[extent-.22,10.72,.013])
    # Perforated white shading fins opposite the artwork. Keep the glass legible from outside.
    p=np.arange(-extent*.5+.7,extent*.5-.5,.94)
    a=np.stack([p,p*0+(y-5.23)],1)
    z1=18.75+1.48*np.exp(-(p/68.)**2)-1.32
    D.beams('white',xyz(a,z),xyz(a+[.376,.41],z1),.232,.581)
    u=np.linspace(-extent*.5,extent*.5,138)
    z2=18.75+1.48*np.exp(-(u/68.)**2)-1.32
    for dy in [-3.918,-.128,2.938]:
        b=np.stack([u,u*0+y+dy,z2],axis=1)
        D.bars('metal',b-.053*Z,.171,.08)
        D.boxes('light',b[::2]-.111*Z,[.086,.083,.021])
    D.camera('37   古蜀文明  |  Gallery',[-140.5,y+.38,z+1.47],[-132.71,y+4.52,z+2.37],22.,ev=1.65)
    D.camera('38   双向步道  |  Walkway',[-143.,y-.71,z+1.5],[-96.,y+.15,z+2.553],43.,ev=1.67)
