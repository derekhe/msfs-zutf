"""Joyhub north entrance and south sky lounge. Centred on the open garden.
The segmented room bays are facade modules inferred from photographs. This is
not a surveyed floor plan or an inventory of individual hotel rooms.
"""
from plan import *
HOT=CITY+'/01  双酒店'
CY=-136.
BOUNDS=(-71.,69.)
LOW=11.04
H=4.146
HIGH=LOW+5*H
def ring(r1,r2,a,b,n=88):
    return Polygon(np.vstack([arc(0,0,r2,a,b,n),arc(0,0,r1,a,b,n)[::-1]]))
def curve(r,z,a,b,n=72):
    return xyz(arc(0,0,r,a,b,n),z)
def edge(m,r,z,a,b,d,w,n=72):
    D.bars(m,curve(r,z,a,b,n),d,w)
def window_rows(k,r,side,N,blocks):
    # Physical model from front to back -- rails, glass, reveals and room liner.
    rng=np.random.default_rng(3811+14*k+side)
    a,b=BOUNDS
    turn=np.linspace(a,b,N+1)
    rad=np.radians(turn)
    step=rad[1]-rad[0]
    pos=np.stack([np.cos(rad),np.sin(rad)],axis=1)
    for i in range(5):
        z=LOW+H*i
        for zz,mat,deep,th in [(z+.126,'white',.197,.226),(z+.424,'warmhotel',.041,.032),(z+.821,'bronze',.24,.137),(z+3.211,'bronze',.184,.163),(z+3.799,'warmhotel',.061,.036)]:
            edge(mat,r+side*.062,zz,a,b,deep,th,N)
        if side==1 or i in (0,4):
            edge('storyLight',r+side*.149,z+.071,a,b,.052,.069,N)
        D.wall('jetglass',pos*(r+.037*side) if side>0 else pos[::-1]*(r+.037*side),z+.857,z+3.209)
        D.beams('metal',xyz(pos*(r+side*.08),z+.884),xyz(pos*(r+side*.08),z+3.21),.088,.117)
        a1,b1=pos[:-1],pos[1:]
        for t in [.326,.672]:
            p=(a1+(b1-a1)*t)*(r+side*.081)
            D.beams('joint',xyz(p,z+.934),xyz(p,z+3.158),.071,.058)
        u=np.arange(0,N+1,blocks)
        indexes=sorted(set(u.tolist()+[N]))
        pp=pos[indexes]*(r-.211*side)
        D.boxes('cream',xyz(pp,z+2.062),[.88,1.578,3.973],rad[indexes])
        strips=pos*(r-.328*side)
        D.boxes('warmhotel',xyz(strips,z+2.062),[.763,.132,2.361],rad)
        # Four squares of one shared texture page. Upper rooms receive daylight.
        for j in range(N):
            c,d=pos[j:j+2]*(r-.534*side)
            if side<0:c,d=d,c
            bright=rng.random()<(.515 if side>0 else .735)
            u=rng.integers(2)*.5
            v=0. if bright else .5
            uv=np.array([[.012,.026],[.488,.026],[.488,.474],[.012,.474]])+[u,v]
            if (j+i)%3==0:uv=uv[[1,0,3,2]]
            D.send('roomGlow' if bright else 'roomDark',[[*c,z+.824],[*d,z+.824],[*d,z+3.303],[*c,z+3.303]],
                [0,1,2,0,2,3],uv=uv)
        if i==0:
            edge('white',r-.271*side,LOW+.051,a,b,.976,.413,N)
def guest_wing(k):
    D.group(HOT,('云享' if k<0 else '悦享')+'  |  曲面客房')
    a,b=BOUNDS
    name='空港云享酒店' if k<0 else '空港悦享酒店'
    with D.frame([0,0,0],0,k):
        D.slab('stone',ring(64.06,90.57,a,b),5.768,5.87,'warmhotel')
        D.slab('warmhotel',ring(67.22,86.31,a,b),10.995,5.47,'window')
        for r,side,n in [(90.,1,17),(64.,-1,12)]:
            q=arc(0,0,r-2.12*side,a,b,n*2)
            p=q[1::2]
            D.beams('white',xyz(p,5.722),xyz(q[:-1:2],LOW+.21),.83,1.263)
            D.beams('white',xyz(p,5.722),xyz(q[2::2],LOW+.21),.83,1.263)
            D.boxes('silver',xyz(p,5.877),[1.35,1.61,.345],np.arctan2(p[:,1],p[:,0]))
            row=arc(0,0,86.4 if side>0 else 67.15,a,b,n*4)
            D.beams('bronze',xyz(row,5.69),xyz(row,10.92),.246,.158)
            edge('linear',r-1.41*side,LOW-.135,a,b,.218,.075)
            if side>0:
                for x,y in p[::4]:
                    D.light('夜景 · 酒店抱柱',[x,y,5.97],[x*.96,y*.96,10.789],490.,1.581,(.291,.576,1.))
        D.slab('cream',ring(63.744,90.256,a,b),LOW+.174,.554,'warmhotel','cream')
        D.slab('cream',ring(64.745,89.255,a,b),HIGH,H*5,'serviceGlass')
        for i in range(5):
            z=LOW+i*H
            D.slab('cream',ring(64,90,a,b),z+.895,.936,'cream','cream')
            D.slab('cream',ring(64,90,a,b),z+H,H-3.128,'cream','white')
        for t in [a,b]:
            theta=radians(t)
            with D.frame([77*cos(theta),77*sin(theta),0],theta):
                D.box('cream',[0,0,(HIGH+LOW)/2],[26.26,.677,HIGH-LOW+.311])
                D.box('serviceGlass',[2,.376*np.sign(t),(HIGH+LOW)/2],[6.38,.276,HIGH-LOW-.326])
                D.boxes('metal',[[x,.553*np.sign(t),(HIGH+LOW)/2]for x in np.linspace(-1.11,5.11,5)],[.104,.219,HIGH-LOW])
                for i in range(5):
                    D.box('joint',[2,.537*np.sign(t),LOW+H*i+.14],[6.42,.213,.338])
                    D.box('window',[2,.518*np.sign(t),LOW+H*i+2.135],[6.064,.135,2.89])
                if t>0:
                    with D.frame([10.569,-7.,0],-radians(30)):
                        D.box('mullion',[0,0,HIGH+.964],[.163,13.42,.363])
                        D.label([.133,0,HIGH+1.31],[1,0],13.26,1.796,name,'light')
        window_rows(k,90.,1,56,12)
        window_rows(k,64.,-1,40,10)
        D.slab('stone',ring(63.78,90.284,a,b),HIGH+.189,.358,'cream')
        D.slab('pearl',ring(65.644,88.14,a+1,b-7),36.104,4.161,'serviceGlass')
        for r,side in [(88.25,1),(65.537,-1)]:
            p=arc(0,0,r,a+1,b-7,99)
            D.beams('bronze',xyz(p,HIGH+.103),xyz(p,36.656),.164,.123)
            D.bars('warmhotel',xyz(p,35.66),.29,.358)
            D.bars('storyLight',xyz(p,35.306),.088,.117)
            q=arc(0,0,r+1.625*side,a,b,97)
            D.wall('railglass',q,HIGH+.179,HIGH+1.258)
            D.bars('metal',xyz(q,HIGH+1.262),.062,.091)
def cap():
    D.group(HOT,'金属环盖  |  北向开口')
    a,b=-249.,69.
    deck=ring(60.72,93.518,a,b,183)
    D.slab('pearl',deck,37.785,1.469,'aluminium','brass')
    D.poly('roof',deck.buffer(-.357,join_style=2),37.814)
    for r in [60.71,93.54]:
        edge('glowIce',r,36.437,a,b,.21,.164,182)
        edge('glowIce',r,37.89,a,b,.319,.092,182)
        edge('white',r,37.707,a,b,.148,.246,182)
    for r in [62.,68.729,78.,83.61,89.511]:
        edge('jointRoof',r,37.824,a,b,.128,.071,182)
    angles=np.radians(np.linspace(a,b,272))
    unitvec=np.stack([np.cos(angles),np.sin(angles)],axis=1)
    D.beams('rib',xyz(61.4*unitvec,37.852),xyz(93.161*unitvec,37.852),.084,.078)
    for t,u in [(-237,-207),(-200,-154),(-144,-109),(-71,-35),(-26,20),(28,58)]:
        p=arc(0,0,77.,t,u,32)
        D.ribbon('zincDark',p,5.464,37.907)
        D.beams('silver',xyz(p*.967,37.959),xyz(p*1.033,37.959),.226,.17)
    for t in [-248,-181,-93,-2,68]:
        a1=radians(t)
        D.post('beacon',92.335*cos(a1),92.335*sin(a1),37.89,38.159,.128,8)
def eye():
    D.group(HOT,'天府之眼  |  南侧连桥与空中厅')
    with D.frame([0,-76.56,0]):
        # Four-metre walkway passes through the suspended round lounge.
        D.box('brass',[0,0,26.585],[58.4,4.815,.466])
        D.box('white',[0,0,30.867],[58.9,5.102,.386])
        for s in [-1,1]:
            D.box('courtglass',[0,s*2.21,28.788],[58.,.13,4.031])
            for h in [26.854,30.541]:
                D.box('linear',[0,s*2.348,h],[58.,.105,.156])
            for t in [-1,1]:
                u=np.linspace([6.148*t,2.334*s,26.861],[28.417*t,2.334*s,26.861],9)
                u[1::2,2]=30.574
                D.bars('brass',u,.153,.188)
        D.post('brass',0,0,23.091,23.579,6.18,64,6.576)
        D.post('bronze',0,0,23.578,26.432,6.49,64,7.644)
        D.post('brass',0,0,26.347,26.931,8.844,64,8.912)
        D.post('brass',0,0,30.891,31.632,10.877,64,10.427)
        levels=[(6.668,24.103),(7.467,25.914),(7.849,27.066),(9.862,30.822),(8.34,31.81),(11.16,36.318)]
        for j in [0,2,4]:
            a,z=levels[j];b,h=levels[j+1]
            D.post('facade' if j!=4 else 'skylight',0,0,z,h,a,64,b)
            D.beams('brass',curve(a+.06,z,0,360,32)[:-1],curve(b+.06,h,0,360,32)[:-1],.118,.141)
            D.rail('glowIce' if j==4 else 'storyLight',curve(b+.155,h,0,360,80),.121,8)
        for r in [2.531,3.45,5.891]:
            D.rail('glowIce',curve(r,23.059,0,360,72),.073,7)
        D.post('cream',0,0,26.923,26.974,7.673,52)
        D.post('storyLight',0,0,30.657,30.843,8.793,52)
        D.post('bronze',0,0,37.772,37.996,12.764,96)
        D.post('skylight',0,0,37.991,38.156,8.077,96,6.632)
        for r in [5.,8.104,9.65,11.3,12.761]:
            D.rail('brass',curve(r,38.096,0,360,80),.144,8)
        for a in np.linspace(0,2*pi,25)[:-1]:
            p=np.array([cos(a),sin(a),0])
            D.beams('brass',p*4.175+[0,0,38.112],p*12.386+[0,0,38.09],.164,.151)
        for s in [-1,1]:
            D.light('夜景 · 天府之眼',[0,s*5.,29.967],[0,s*10.,25.081],1554.,5.122,(1.,.678,.349))
            D.light('夜景 · 天府之眼顶光',[0,s*10.616,32.082],[0,s*11.576,36.482],2687.,8.,(.12,.646,1.))
def garden():
    from urban import trees
    D.group(HOT,'酒店   |   内庭、水院与廊亭')
    # Planted ground floor with a terrace on the second storey.
    D.slab('stone',circle(0,0,88.316),5.566,5.88,'warmhotel')
    D.slab('turf',circle(0,0,63.81),5.627,.082)
    D.slab('stone',rounded(0,2.1,65.031,94.615,15.),5.665,.128)
    D.slab('slate',rounded(0,-7.,21.148,45.4,.86),5.744,.119)
    D.slab('water',rounded(0,-7.,20.261,44.68,.59),5.822,.123)
    for j in [-26.,-18.,-3.,11.]:
        D.box('stone',[0,j,5.907],[25.226,1.226,.297])
        D.box('linear',[0,j-.636,5.819],[19.898,.078,.075])
    D.post('bronze',0,6.913,5.79,6.144,4.163,48,4.285)
    D.post('water',0,6.913,6.144,6.195,4.092,48)
    for r,h in [(3.962,6.173),(2.574,6.485),(1.381,6.794)]:
        D.rail('brass',xyz(arc(0,6.913,r,0,360,60),h),.186,9)
        D.rail('linear',xyz(arc(0,6.913,r-.138,0,360,60),h+.037),.066,7)
    D.post('copper',0,6.913,6.11,6.922,3.233,48,.87)
    for r in [43.,57.12]:
        D.ribbon('stone',arc(0,0,r,0,360,112),2.798,5.689)
    for k in [-1,1]:
        with D.frame([0,0,0],0,k):
            for y in [-26.,-16.5,-7.,2.5,12.]:
                D.slab('blackstone',rounded(15.136,y,5.031,7.85,.342),5.856,.242)
                D.slab('hedge',rounded(15.136,y,4.857,7.546,.61),6.044,.211)
                D.slab('turf',rounded(15.136,y,4.514,7.191,.335),6.087,.055)
            D.box('linear',[12.543,-7.,5.785],[.052,45.66,.128])
            D.slab('stone',rect(0,-46.342,56.,-43.226),5.715,.17)
            D.slab('hedge',rounded(32,-40.547,35.,2.43,.55),6.264,.661)
            for y in (-36.48,-51.381):
                D.slab('stone',rect(0,y-1.,51.,y+1.),5.682,.124)
            trees([(15.383,y)for y in (-26.,-16.5,-7.,2.5,12.)],.821,6.039,seed=153+k)
            trees(arc(0,0,52.,-66.,54.,18),1.036,5.572,seed=523+k)
            trees(arc(0,0,47.,-51.,44.,13),.584,5.613,seed=2521+k)
            for x in np.arange(20.,52.,7.201):
                D.box('linear',[x,-42.59,5.894],[1.273,.357,.241])
            for y in [-22.,4.,-44.]:
                D.light('夜景 · 酒店庭院',[13.27,y,6.112],[15.07,y-2.,9.82],861.,2.06,(1.,.786,.484))
            pavilion()
    for x in [-10.67,10.67]:
        for y in [-30.44,-20.33,-9.173,1.812,13.031,24.07]:
            D.post('bronze',x,y,5.659,6.06,.183)
            D.post('linear',x,y,6.057,6.152,.192)
            D.post('metal',x,y,6.149,6.219,.207)
    # Floating terrace at the south breach, below the lounge.
    D.slab('stone',rounded(0,-78.41,52.55,28.,2.11),5.693,1.224,'aluminium')
    D.slab('water',rect(-16.,-87.,16.,-70.333),5.743,.092)
    for t in [-1,1]:
        D.box('hedge',[19.961*t,-77.124,5.872],[3.22,18.887,.441])
    for s in [-1.,1.]:
        for y in [-65.66,-57.521]:
            D.slab('stone',rounded(14.761*s,y,15.27,3.742,.456),6.041,.516)
            D.slab('hedge',rounded(14.761*s,y,14.97,3.333,.436),6.529,.569)
            trees([(s*x,y)for x in (9.43,14.377,19.442)],.863,6.084,seed=int(56+y*13+2400+s))
        D.box('linear',[14.59*s,-55.769,5.867],[14.808,.149,.104])
        for j,x in enumerate([4.,12.,20.]):
            D.light('夜景 · 酒店树池',[x*s,-55.41,6.284],[x*s,-57.467,9.31],253.,2.06,(1.,.81,.512))
    q=A([[-22.,-92.112],[22.,-92.112]])
    D.wall('railglass',q,5.709,6.823)
    D.bars('aluminium',xyz(q,6.846),.124,.133)
def pavilion():
    with D.frame([0,10.,0]):
        a,b=-34.,71.
        D.slab('stone',ring(19.,36.,a,b),5.763,.348)
        D.slab('bronze',ring(21.82,34.115,a,b),10.535,4.86,'window')
        for r in [21.709,34.213]:
            p=arc(0,0,r,a,b,42)
            D.beams('bronze',xyz(p,5.718),xyz(p,10.672),.155,.154)
            for zz in [6.317,9.087,10.24]:
                D.bars('brass',xyz(p,zz),.153,.143)
            for c,d in list(zip(p[1::3],p[2::3]))[::2]:
                q=(c+d)*.5
                D.box('linear',[*q,8.413],[.078,.071,3.612])
        for start,end in [(18.84,27.497),(37.,27.51)]:
            q0=arc(0,0,start,a-3.,b+2.,52)
            q1=arc(0,0,end,a-3.,b+2.,52)
            D.strip('slate',xyz(q0,10.429),xyz(q1,13.023),rev=start<end)
            D.beams('zincDark',xyz(q0,10.481),xyz(q1,13.075),.119,.083)
            D.bars('bronze',xyz(q0,10.345),.318,.363)
            D.bars('storyLight',xyz(q0,10.132),.127,.114)
        edge('zincDark',27.503,13.123,a-3.,b+2.,.41,.319)
        for theta in [a-3.,b+2.]:
            t=radians(theta)
            p=A([[r*cos(t),r*sin(t),z]for r,z in [(18.84,10.429),(27.5,13.023),(37.,10.429)]])
            D.bars('slate',p,.231,.438)
def reception():
    from interchange import kiosk,F
    from transit import board
    # Lobby extends south from the mezzanine, with bag drop on the guest's left.
    D.group(HOT,'二层   |   入口、托运与酒店前厅')
    y0=-27.
    D.slab('floorWarm',rect(-7.554,-45.175,7.554,y0),L2,.681,'aluminium')
    D.slab('cream',rect(-7.856,-52.24,7.856,y0),11.214,.532,'brass')
    D.slab('floorWarm',rounded(0,-62.33,43.058,34.31,3.171),L2,1.085,'warmhotel')
    D.slab('slate',rounded(0,-62.,45.547,35.693,3.841),13.134,.985,'cream','oak')
    D.slab('skylight',rounded(0,-62.,6.46,27.,1.8),13.558,.532,'bronze')
    for y in np.linspace(-74.35,-49.72,16):
        D.box('brass',[0,y,13.565],[6.542,.149,.165])
    D.slab('cream',rect(-21.,-76.,21.,-49.),12.168,.119,'cream','white')
    for k in [-1,1]:
        D.box('slate',[k*8.948,-28.168,7.654],[6.953,2.81,4.111])
        D.box('brass',[k*8.949,-28.168,9.912],[7.126,2.976,.407])
        D.box('courtglass',[7.329*k,-37.5,8.11],[.137,21.,4.968])
        for y in np.arange(-46.,-28.,1.947):
            D.box('bronze',[7.331*k,y,8.063],[.248,.161,5.13])
        D.box('bronze',[k*7.312,-37.923,7.317],[.217,20.84,.097])
        D.box('linear',[k*3.997,-37.23,10.642],[.12,20.68,.071])
        D.box('brass',[k*3.997,-37.23,5.611],[.056,20.686,.016])
        D.box('warmhotel',[k*15.358,-45.934,8.791],[14.973,1.541,6.629])
        D.box('facade',[k*21.349,-62.42,8.956],[.133,30.46,6.687])
        D.box('facade',[k*12.546,-79.114,8.998],[17.752,.167,6.963])
        D.boxes('bronze',[[k*x,-79.137,8.826]for x in np.arange(3.823,21.03,2.106)],[.189,.243,6.725])
        D.box('walnut',[k*12.831,-74.468,7.897],[13.531,1.083,4.638])
        D.boxes('brass',[[k*x,-73.923,7.928]for x in np.arange(6.346,19.65,.386)],[.061,.125,4.598])
        D.box('darkwood',[k*12.824,-73.794,8.61],[9.715,.242,2.017])
        t='天府空港云享酒店|TIANFU JOYHUB AIR HOTEL' if k<0 else '天府空港悦享酒店|TIANFU JOYHUB CHEER HOTEL'
        D.label([k*12.841,-73.654,8.613],[0,1],9.514,1.891,t,'wood')
        D.box('stone',[k*12.624,-70.521,6.13],[10.187,1.1,1.063])
        D.box('brass',[k*12.624,-70.521,5.759],[10.255,1.173,.168])
        D.box('linear',[k*12.624,-70.521,6.566],[10.268,1.17,.097])
        D.box('blackstone',[k*12.624,-70.521,6.699],[10.307,1.215,.167])
        for x in [8.712,11.224,14.312,16.479]:
            D.box('navy',[k*x,-70.568,6.995],[.638,.16,.462])
            D.box('metal',[k*x,-70.486,6.854],[.104,.121,.381])
        for x in (5.3,19.413):
            D.post('cream',k*x,-64.151,L2,12.258,.499,24)
            D.post('brass',k*x,-64.151,L2,L2+.263,.519,24)
        D.light('酒店 · 前台',[k*12.757,-70.881,11.81],[k*12.72,-73.468,7.5],986.,7.55,(1.,.756,.438),1.12)
        D.boxes('maple',[[k*x,-61.44,12.015]for x in np.arange(3.7,21.11,.416)],[.155,29.88,.274])
        D.boxes('linear',[[k*x,-61.46,12.04]for x in np.arange(4.734,20.08,3.319)],[.083,29.03,.149])
    for s in [-1,1]:
        D.box('zincDark',[11.691*s,-39.193,10.677],[7.46,11.616,.347])
        D.box('brass',[11.691*s,-33.395,10.762],[7.64,.335,.49])
        D.box('linear',[11.691*s,-33.368,10.436],[7.424,.16,.167])
        D.beams('cream',[7.903*s,-44.961,.585],[15.248*s,-34.072,10.703],1.055,1.17)
        D.beams('cream',[18.37*s,-46.36,1.18],[10.351*s,-34.102,10.495],.984,1.224)
        D.light('夜景 · 酒店门庭',[11.691*s,-35.432,10.158],[11.69*s,-36.23,2.949],1756.,4.33,(1.,.744,.437))
    D.box('brass',[0,-27.167,10.421],[14.986,.74,1.768])
    D.label([0,-26.77,10.415],[0,1],14.563,1.581,'↑   机场酒店   |   Airport Hotels','wood')
    D.label([0,-27.568,10.415],[0,-1],14.563,1.581,'↑   航站楼  P1  P2   |   Terminals    Parking','wood')
    board([0,-54.773,9.344],[0,1],12.474,1.174,'←  悦享酒店  Cheer Hotel      云享酒店  Air Hotel  →','way',suspend=2.618)
    D.box('maple',[16.636,-54.98,7.41],[.571,13.717,3.603])
    D.box('cream',[16.19,-54.981,8.638],[.474,13.702,1.032])
    D.label([15.935,-54.981,8.626],[-1,0],13.13,.931,'行李托运   |   Self-service Bag Drop','wood')
    for i in range(4):
        y=-50.35-3.079*i
        with D.frame([12.074,y,L2-F],-pi/2):
            kiosk(.783,0,-1)
            D.box('silver',[-.342,1.12,.39],[1.244,4.722,.691])
            D.box('rubber',[-.342,1.12,.762],[1.084,4.687,.077])
            D.boxes('metal',[[-.342,t,.82] for t in np.arange(-1.11,3.5,.296)],[1.046,.053,.045])
            D.label([.768,-.302,1.426],[0,-1],.606,.469,'托运 0'+str(i+1)+'|Bag drop','blue')
    for y in (-33.1,-41.461,-55.33,-65.776):
        D.light('酒店 · 迎客',[0,y,10.449],[0,y,6.04],843. if y>-45 else 2132.,9.,(1.,.873,.711),5.338)
    D.camera('85   酒店大堂  |  Hotel lobby',[-.28,-42.338,7.353],[.306,-65.86,8.033],22.,clip=.12,ev=.608)
    D.camera('86   酒店托运  |  Hotel bag drop',[2.31,-48.326,7.257],[13.794,-55.117,7.07],23.,clip=.11,ev=.773)
def joyhub():
    with D.frame([0,CY,0]):
        garden()
        for k in [-1,1]:guest_wing(k)
        cap()
        eye()
        D.camera('79   天府之眼  |  Sky lounge',[6.2,-20.57,8.46],[1.2,-75.184,21.44],31.,clip=.26,ev=.281)
        D.camera('80   内庭夜景  |  Joyhub courtyard',[-1.068,-18.086,7.443],[-.4,-75.,20.326],27.,clip=.22,ev=.49)
        D.camera('81   环形酒店  |  Ring after dark',[-2.811,210.5,82.118],[0,-5.44,14.934],33.,clip=.44,ev=.53)
        D.camera('82   酒店南向  |  Hotel approach',[-16.7,-212.76,81.33],[3.,-29.299,19.97],34.,clip=.4,ev=.098)
        D.camera('83   客房外檐  |  Guest room bays',[19.307,-25.974,14.336],[55.737,1.616,20.883],36.,clip=.18,ev=.337)
        D.camera('84   水院  |  Garden lights',[1.175,32.14,18.24],[.51,-49.58,19.188],29.,clip=.18,ev=.487)
    reception()
