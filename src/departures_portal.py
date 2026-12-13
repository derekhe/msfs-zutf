"""Public-facing departure hall, including the timber balcony and lightboxes.

The portal module is fitted to the hall axes. Repeated side bays are illustrative,
as are public furnishings and counter numbers beyond the photographed centre span.
"""
from plan import *
from transit import board,guard
from letter_faces import raised

def print_panel(p,n,w,h,index):
    f=A([*n,0]);r=np.cross(Z,f)*w*.5;t=Z*.5*h
    uv=A([[.002,.004],[.248,.004],[.248,.996],[.002,.996]])+[index*.25,0.]
    if D.flip:uv=uv[[1,0,3,2]]
    D.send('display_lightbox',A(p)+np.stack([-r-t,r-t,r+t,-r+t]),[0,1,2,0,2,3],uv=uv)

def pier(x,y,side,id):
    D.box('slot',[x,y,2.26],[4.24,2.74,4.52])
    D.box('blackstone',[x,y,.123],[4.36,2.835,.246])
    D.box('silver',[x,y,4.342],[4.361,2.85,.102])
    print_panel([x-2.132,y,2.292],[-1,0],2.539,3.932,id)
    for t in (-1,1):
        print_panel([x+.996*t,y-side*1.378,2.292],[0,-side],1.941,3.932,(id+t)%4)
        D.box('silver',[x-2.144,y+1.32*t,2.3],[.06,.041,4.123])
    D.box('frost',[x-2.15,y,.315],[.084,2.5,.024])

def line_of_posts(x):
    # Open lanes, stainless shells, glass dividers and green status lights.
    vv=np.arange(-5,6)*1.6
    def row(mat,u,z,dim):D.boxes(mat,[[x+u,v,z] for v in vv],dim)
    row('metal',0,.068,[2.48,.288,.136])
    row('silver',0,.534,[2.42,.249,.864])
    row('aluminium',-.114,.97,[2.23,.269,.063])
    row('blackstone',.15,1.014,[1.698,.26,.04])
    row('clear',.041,1.146,[.93,.027,.303])
    row('dgsGreen',-1.223,.731,[.042,.162,.076])
    row('navy',-.756,1.082,[.151,.226,.229])
    row('glowIce',-.838,1.109,[.024,.169,.102])
    for d in [-1,1]:
        D.box('clear',[x+1.3,d*8.31,1.489],[.067,.542,2.896])
        D.box('silver',[x+1.3,d*8.31,1.5],[.072,.543,.129])

def lintel(k,main,fore):
    mat='oak' if k<0 else 'walnut'
    D.box('darkwood',[0.,0.,5.465],[.73,52.,2.062])
    D.box(mat,[-.386,0.,5.457],[.086,51.981,1.98])
    for v in np.arange(-24,25,3.):
        D.box('bronze',[-.432,v,5.487],[.013,.026,1.944])
    D.box('bronze',[-.436,0.,5.445],[.024,51.986,.088 if k>0 else .165])
    D.box('champagne',[-.445,0.,4.527],[.036,51.952,.039])
    D.box('rubber',[-.127,0.,6.543],[.601,51.954,.166])
    if main:
        for z,cn,en,width,width_en in [(5.963,'安全检查','Security Check',3.01,3.896),
                                     (4.976,'国内出发' if k>0 else '国际、港澳台出发',
                                     'Domestic Departures' if k>0 else "Int’l / HK, Macao, Taiwan Departures",
                                     3.01 if k>0 else 5.712,5.757 if k>0 else 9.418)]:
            raised([-.527,k*(width_en+.238)*.5,z],[-1,0],cn,width,.655,'lemon','bronze',.107)
            raised([-.527,-k*(width+.238)*.5,z-.058],[-1,0],en,width_en,.529,'lemon','bronze',.107)
    elif k<0 and not fore:
        D.label([-.465,0,5.456],[-1,0],6.808,1.45,'国际出发|International Departures','wood')
    else:
        D.label([-.465,0,5.456],[-1,0],10.362,1.814,'国内出发' if k>0 else '国际、港澳台出发','portal')
    if k<0 and fore:
        guard([[-.31,-25.96],[-.31,25.96]],6.622)
        D.box('slot',[.406,0,6.843],[.921,51.89,.612])
        D.box('blackstone',[.43,0,7.247],[.845,51.88,.657])
        for j in range(-34,35):
            v=j*.735
            D.box(['hedge','tree1','tree2'][j%3],[.39,v,7.632],[.679,.79,.33+.122*sin(j*16.4)],.2*sin(j))
        D.box('cedar',[4.41,0.,7.99],[.43,51.959,3.142])
        for z in [8.174,9.325]:D.box('brass',[4.21,0,z],[.077,51.96,.036])
        D.box('pearl',[2.185,0.,9.603],[5.17,52.,.229])
        D.box('linear',[.417,0,9.469],[.167,51.96,.055])
        if main:
            for y in (-2.,0.,2.):
                D.box('bronze',[-.236,y,8.038],[.097,.061,1.817])
            D.box('darkwood',[-.321,.0,8.458],[.152,5.48,.124])
            raised([-.556,0,8.602],[-1,0],'天  府  巷',5.84,1.,'lemon','brass',.231)
    else:
        D.box('navy',[.027,0.,7.542],[.728,51.96,2.156])
        D.box('silver',[.024,0.,8.681],[.824,51.98,.124])
        for i,shift in enumerate([-16.86,0.,16.86]):
            D.artwork([-.347,shift,7.585],[-1,0],16.779,1.856,'cityscreen' if (i==1)==(k>0) else 'silkroad')

def module(k,v,x,fore):
    main=v==0 and fore
    with D.frame([x,v,L4]):
        # Soffit under the upper-level shop frontage. Three paired light strips.
        D.box('plaster',[5.,0.,4.662],[10.828,52.,.474])
        D.box('silver',[10.418,0.,4.674],[.111,52.,.518])
        D.boxes('stone',[[5,u,4.417]for u in range(-25,26)],[10.735,.013,.023])
        D.boxes('stone',[[u,0,4.421]for u in range(1,11)],[.017,51.989,.019])
        for u in (-14.,-6.,0.,6.,14.):
            D.box('soffit',[4.969,u,4.411],[10.691,.47,.023])
            for dv in [-.137,.137]:D.box('claimLight',[4.97,u+dv,4.38],[10.673,.097,.047])
        lintel(k,main,fore)
        line_of_posts(3.202)
        # A contrasting polished black inset appears in the foreground of the domestic hall.
        for y in [-14.26,-6.24,0.,6.24,14.26]:
            D.box('blackstone',[-3.716,y,.013],[1.644,2.646,.025])
        for s in (-1,1):
            y=s*9.886
            if k>0:pier(2.411,y,s,0 if s==1 else 3)
            else:
                D.post('white',1.983,y,.02,4.49,.773,24)
                D.post('silver',1.983,y,0,.222,.819,18)
                D.box('slate',[.328,y,1.23],[.316,1.113,2.442])
                print_panel([.157,y,1.285],[-1,0],1.018,2.174,(2 if fore else 1)+(1 if s==1 else -1))
            D.box('clear',[3.219,s*14.28,2.039],[.073,8.141,4.063])
            D.box('aluminium',[3.2,s*14.338,.728],[.172,8.18,1.423])
            D.box('silver',[3.202,s*14.338,2.072],[.094,8.18,.212])
            D.boxes('silver',[[3.213,s*(11.2+t*1.348),2.175]for t in range(6)],[.129,.082,4.381])
            D.box('plaster',[3.794,s*22.129,2.16],[6.404,7.721,4.423])
            D.box('cedar',[.546,s*22.129,2.336],[.115,7.59,3.959])
            D.box('metal',[.461,s*22.129,2.336],[.083,7.268,3.717])
            D.artwork([.401,s*22.129,2.336],[-1,0],7.15,3.572,'panda' if s*k>0 else 'shu')
            D.box('linear',[.4,s*22.129,4.317],[.209,7.352,.078])
        if fore and k<0:return
        for i in range(-3,4):
            y=3.86*i
            D.box('navy',[13.81,y,3.571],[.268,3.849,.81])
            D.label([13.656,y,3.576],[-1,0],3.79,.723,str((15 if k>0 else 10)+i*k)+'    安全检查','gold')
            for s in (-1,1):
                D.box('silver',[13.868,y+1.439*s,2.367],[.084,.127,1.829])
                D.box('aluminium',[13.892,y+1.439*s,.846],[3.582,.55,1.676])
                D.box('rubber',[13.9,y+1.439*s,1.679],[3.564,.53,.083])
            D.box('blue',[13.678,y+1.04,2.278],[.123,.662,.433])
            D.post('silver',13.71,y+1.04,1.27,2.18,.054,6)
        for s in (-1,1):
            D.post('white',13.53,s*16.41,0,7.717,.577,16)
            D.box('white',[14.576,s*21.212,2.048],[3.723,9.43,4.104])
        D.box('plaster',[13.72,0.,4.24],[6.643,51.99,.592])
        D.box('linear',[11.68,0.,3.918],[.144,51.908,.045])

def entrance(k):
    for fore,x in ([(True,290.86),(False,310.42)] if k<0 else [(True,303.49)]):
        group(k,DEP,'公共大厅 · '+('出发口与夹层' if fore else '国际出发内厅'))
        for v in (-104.,-52.,0.,52.,104.):module(k,v,x,fore)
    if k>0:
        D.camera('29   成都灯箱  |  Check-in displays',[294.164,-69.796,L4+1.68],[303.88,-74.42,L4+2.35],28.,ev=.871)
        D.camera('154   国内出发  |  Domestic departures',[289.65,.137,L4+1.618],[303.,.137,L4+3.213],25.78,ev=.836)
        D.camera('155   蜀地风光  |  Illuminated landscapes',[297.22,1.813,L4+1.566],[304.64,-5.141,L4+2.736],25.62,ev=.93)
        D.camera('157   岛后回望  |  Looking back from departures',[301.473,3.761,L4+1.59],[248.,-2.639,L4+6.432],21.8,ev=.939)
        D.camera('158   灯箱之间  |  Under the balcony',[300.891,-4.,L4+1.637],[315.,-4.0,L4+1.732],21.44,ev=.957)
    else:
        D.camera('156   天府巷  |  International departures',[276.979,.091,L4+1.59],[290.,.091,L4+4.286],23.105,ev=.897)
