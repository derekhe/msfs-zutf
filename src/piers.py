"""Passenger piers. Fit gate pods to their wall normals, keep a continuous centre aisle."""
from plan import *
from transit import board,escalator,guard
from envelope import anchors
from urban import trees
from levels import plates
# Shared axes are reused by the path-checker. Court cut-outs are deliberately skirted.
NORTH=np.array([(374,0),(339,32),(335,90),(300,133),(272,184),(253,247),(245,313),(250,375),(263,430),(280,490),(292,550),(318,604)])
SOUTH=np.array([(374,0),(339,-32),(327,-79),(300,-126),(269,-184),(253,-235),(246,-280),(246,-316),(252,-379),(261,-429),(278,-489),(301,-545),(326,-604)])
MIDDLE=np.array([(374,0),(400,28),(434,59),(468,46),(506,27),(565,19),(625,24),(660,0)])
def seating(n=6):
    y=(np.arange(n)-(n-1)*.5)*.676
    D.box('metal',[0.,0,.32],[.19,n*.676,.12])
    for s in [-1,1]:
        a=xyz(np.stack([0*y+s*.325,y],axis=1),.488)
        D.boxes('seat',a,[.514,.597,.119])
        D.beams('leather' if s<0 else 'seat',a-s*.19*X,a-s*.296*X+.55*Z,.584,.094)
        for y0 in y[[0,-1]]:
            D.box('silver',[.1*s,y0,.163],[.104,.077,.326])
            D.box('metal',[.118*s,y0,.05],[.492,.112,.08])
        arms=np.arange(n+1)*.676-n*.338
        D.boxes('silver',[[s*.274,j,.717] for j in arms],[.463,.047,.057])
        D.boxes('metal',[[s*.189,j,.543] for j in arms],[.047,.046,.351])
from functools import lru_cache
@lru_cache(None)
def clearance_paths(k):
    # Keep furniture banks clear of every gate throat, including the one next door.
    return sh.union_all([LineString([p-16.27*v,p+1.12*v]).buffer(1.516) for p,v,_,_ in anchors(k).values()])
def gate(k,num,p,v,ang,span):
    n=int(num[:3])
    group(k,BOARD,'候机区 · '+str((n//10)*10)+'   |   座椅与桥口')
    with D.frame([*p,L3],ang):
        D.box('white',[-1,0,3.67],[2.45,9.18,.48])
        D.box('metal',[-2.19,0,3.64],[.27,9.25,.73])
        board([-2.376,0,3.72],[-1,0],8.2,1.108,num.replace('/','    ')+'|登机口     GATE','gate')
        for s in [-1,1]:
            a=float(ceiling(*p))-L3
            hc=min(4.01,a-.41)
            D.box('navy',[-3.36,s*6.83,hc],[.21,3.57,1.43])
            D.label([-3.49,s*6.83,hc],[-1,0],3.49,1.35,num.split('/')[0 if s*k>0 else -1],'screen')
            for off in [-1,1]:
                D.post('metal',-3.36,s*6.83+off*1.12,hc+.72,max(a,hc+.8),.041,6)
        if num=='233/234':
            D.box('oak',[-5.98,4.796,.615],[1.61,3.09,1.19])
            D.box('pearl',[-5.98,4.796,1.228],[1.65,3.17,.095])
            D.box('navy',[-5.82,4.76,1.553],[.143,.988,.55])
        for y in [-3.9,3.9]:
            D.box('aluminium',[-1.16,y,1.76],[2.26,1.1,3.48])
            board([-2.43,y,2.37],[-1,0],1.21,.9,num,'screen')
        for y in [-2.24,2.24]:
            D.box('clear',[-1.55,y,1.58],[.076,1.35,3.02])
            D.box('silver',[-1.54,y,1.14],[.12,1.35,.097])
        D.box('white',[-5.78,-4.15,.569],[1.54,3.14,1.15])
        D.box('walnut',[-5.78,-4.15,1.17],[1.62,3.24,.116])
        D.box('navy',[-5.86,-4.12,1.51],[.135,.81,.52])
        D.label([-6.61,-4.15,.72],[-1,0],2.69,.636,num,'blue')
        D.box('navy',[-3.82,5.26,1.94],[.29,1.73,3.86])
        D.label([-3.99,5.26,2.22],[-1,0],1.6,2.81,num,'screen')
        for y in [-2.21,2.21]:
            q=[[x,y,0] for x in [-4,-6,-8.1,-10.2]]
            D.tubes('metal',q,A(q)+Z*.932,.053,6)
            D.tubes('metal',q,A(q)+Z*.031,.169,8)
            D.box('blue',[-7.12,y,.863],[6.13,.036,.079])
        # Only furnish positions whose entire bank sits inside the slab.
        side=normal(v)
        for y in [-11.,11.]:
            for x in [-7.4,-10.51,-13.67]:
                q=p+x*v+y*side
                area=Point(q).buffer(2.42)
                if not plates(k)[3].contains(area) or clearance_paths(k).intersects(area):continue
                # Keep the actual entry to the cross-terminal link clear.
                if abs(q[1]+315)<6.1 and q[0]<264:continue
                with D.frame([x,y,.025]):seating(6)
        D.box('tile',[-4.45,0,.013],[9.5,5.37,.023])
        # Gentle approach lighting.
        a=float(ceiling(*(p-6.*v)))-L3-.16
        h=min(a,4.15) if k<0 and p[1]<-180 else a
        for t in [-1,1]:
            D.beams('linear',[-4.,0,h],[-10.,t*14.,h-.35],.137,.052)
    if k<0 and n>=129:
        group(k,DEP,'T1 南指廊 · 转换候机层')
        code=str(n-100)
        if '/' in num:code+='/'+str(int(num.split('/')[1])-100)
        with D.frame([*p,L4],ang):
            D.box('walnut',[-2.16,0,1.2],[.37,6.36,2.39])
            board([-2.38,0,2.26],[-1,0],6.17,.756,code+'   登机口    Gates','gate')
            D.box('white',[-3.52,3.56,.62],[.84,2.62,1.2])
def shops(k):
    group(k,BOARD,'商业街 · 木饰面与展示窗')
    for u,v,angle,lab in [(313,97,1.92,'茶  ·  蜀韵|TEA HOUSE'),(341,-123,-1.84,'蜀锦|SICHUAN BROCADE'),(271,222,1.79,'寻香里|FOOD COURT'),(278,-219,-1.86,'伴手礼|GIFTS'),(348,113,2.08,'咖啡|COFFEE'),(383,-51,2.51,'书屋|BOOKSHOP'),(535,0,.0,'天府好礼|CHENGDU'),(336,-124,-2.23,'蜀  味|BISTRO')]:
        if not building.contains(Point(u,v).buffer(8)):continue
        with D.frame([u,v,L3],angle):
            D.box('walnut',[0,0,2.174],[22.,8.7,4.33])
            D.box('silver',[0,0,4.392],[22.6,9.31,.15])
            for side in (-1,1):
                for j in [-1,1]:
                    D.box('window',[j*6.69,side*4.454,1.637],[7.58,.225,3.04])
                    D.boxes('brass',[[j*6.69+t,side*4.59,1.714] for t in [-3.04,-1.52,0,1.52,3.04]],[.04,.064,3.061])
                D.box('slot',[0,side*4.41,1.575],[4.62,.19,3.137])
                D.box('linear',[0,side*4.598,3.247],[21.86,.11,.065])
                board([0,side*4.611,3.865],[0,side],9.7,.969,lab,'shop','darkwood')
    for u,v in [(313,-79),(312,84),(363,42),(390,-32)]:
        D.slab('white',circle(u,v,2.83),L3+.73,.71)
        D.slab('soil',circle(u,v,2.47),L3+.79,.097)
        trees([[u,v]],.81,L3+.82)
def passenger_axes(k):
    group(k,BOARD,'主通道 · 收边与步道')
    for side,path in [(1,NORTH),(-1,SOUTH)]:
        a=spline(path,3.6)
        t=tangents(a);q=normal(t)
        for w in [-6.8,6.8]:
            D.ribbon('terra',a[9:],.152,L3+.012,w)
        for j in [2,4,6,8]:
            c,d=path[j],path[j+1]
            n=unit(normal(d-c))
            c=c+unit(d-c)*5+n*3.24;d=d-unit(d-c)*5+n*3.24
            if c[1]<-302 and d[1]<-315:continue
            escalator(xyz(c,L3+.016),xyz(d,L3+.016),3.3)
        for i in range(8,len(a)-3,4):
            q1=a[i]+q[i]*14.
            q2=a[i+3]-q[i+3]*14.
            if not building.contains(LineString([q1,q2])):continue
            z0=float(ceiling(*q1))-.295
            z1=float(ceiling(*q2))-.295
            if k<0 and q1[1]<-190:
                z0,z1=L4-.65,L4-.66
            D.beams('linear',xyz(q1,z0),xyz(q2,z1),.113,.07)
        for l,i in enumerate([2,4,6,8,10]):
            q=path[i];t=unit(path[i+1]-q)
            title=('201–216' if side>0 else '230–252') if k==1 else ('101–117' if side>0 else '129–145')
            if i>7:title=('201–213' if side>0 else '235–251') if k==1 else ('101–114' if side>0 else '131–144')
            board([*q,L3+3.26],-t,7.02,.967,'↑   '+title+'   登机口|Gates','gate',suspend=1.15 if k<0 and side<0 and i>=4 else 3.15)
            board([q[0]+t[0]*.256,q[1]+t[1]*.256,L3+3.26],t,6.791,.97,'↑  中转   行李提取|Transfer    Baggage Claim','way')
            board([*q,L2+3.19],t,6.9,1.02,'↑   行李提取   出口|Baggage Claim    Exit' if k>0 else '↑   入境    行李提取|Immigration   Baggage','way',suspend=1.1)
    # Bridge entrance in the south pier is opposite 233 / 234.
    title='←   T1   27–45   119–145|三星堆文化长廊    Airside link' if k>0 else '→   T2    201–252|三星堆文化长廊    Airside link'
    board([218,-315.,L3+3.47],[1,0],9.44,1.134,title,'gate',suspend=1.39)
    for x,y in [(357,17),(336,46),(333,-46),(379,83),(390,-80),(455,61),(463,-52),(516,20),(516,-20)]:
        if not building.contains(Point(x,y).buffer(1.15)):continue
        D.post('white',x,y,L2,float(ceiling(x,y)),.485,14)
        D.post('silver',x,y,L3,L3+.22,.523)
    # T1 partition between domestic and international departure sectors.
    if k<0:
        p=np.array([[250,-154],[250,-96],[278,-96],[303,-80],[324,-51],[354,-27],[392,-24],[412,-23],[420,-19]])
        D.wall('courtglass',p,L3,L3+3.81)
        for z in [L3+.21,L3+3.81]:D.bars('silver',xyz(p,z),.108,.184)
        D.wall('courtglass',[[504,14],[521,43]],L3,L3+3.81)
        for s in [-1,1]:
            guard([[222+5*s,-178],[289+10*s,-178]],L4)
        board([266,-267,L4+2.45],[0,-1],6.4,.71,'29–45   登机口|Gates','gate')
    else:
        board([332,-20,L3+3.6],[1,0],7.92,1.22,'↓  APM   捷运    27–45    119–145|Train to T1','gate',suspend=3.65)
        D.camera('10   233 登机口  |  South concourse',[264.,-314.12,L3+1.54],[287.,-315.9,L3+2.57],25.3,ev=1.35)
def retailcore(k):
    from retail import plaza
    plaza(k)
    from trolleys import provision
    provision(k)
def concourses(k):
    for num,args in anchors(k).items():gate(k,num,*args)
    shops(k)
    passenger_axes(k)
    retailcore(k)
