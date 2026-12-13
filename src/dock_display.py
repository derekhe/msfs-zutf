"""Individually addressable apron guidance signs. Units in metres.
For the simulator only. Blender preview uses selected example inputs.
"""
from plan import *
from stand_ids import split
ZBOX=6.72
FRONT=.29
SIMLAYER=SITE+'/08  目视泊位引导演示'
def token(label):
    n,suffix=split(label)
    return n*10+{'NONE':0,'GATE_L':1,'GATE_R':2}[suffix]
def anchor(stand):
    n=stand['number'];v=stand['axis']
    d=45.56 if n in (106,135,241)else 36.45 if stand['heavy'] else 27.71
    if (n==108 and stand['suffix']=='GATE_L') or n in (120,139,204):d=23.80
    if n==137 and stand['suffix']=='GATE_L':
        return stand['xy']-21.48*v+.535*normal(v)
    return stand['xy']-d*v
def body(label):
    h=ZBOX
    D.slab('base',rounded(0,0,1.61,1.59,.261),.181,.273)
    D.post('zincDark',0,0,.145,.421,.537,12)
    D.post('metal',0,0,.3,h-.91,.246,12,.204)
    D.post('zinc',0,0,1.881,h-.934,.257,14,.212)
    for i in range(5):D.post('marker' if i%2==0 else 'rubber',0,0,.395+i*.314,.732+i*.314,.262,12)
    D.box('silver',[-.227,0,1.824],[.464,.65,1.141])
    D.box('mullion',[-.474,0,1.843],[.058,.584,.969])
    for z in [3.711,5.127]:
        D.post('aluminium',0,0,z,z+.126,.258,12)
    D.box('zincDark',[0,0,h],[.485,3.114,2.286])
    D.box('slot',[.204,0,h],[.134,3.036,2.243])
    D.box('dgsDark',[.267,0,h],[.034,2.916,2.056])
    D.box('rubber',[.421,0,h+1.112],[.603,3.191,.094])
    D.box('metal',[.417,0,h-1.119],[.38,3.064,.066])
    D.box('autoGlass',[.279,0,h-.856],[.032,1.276,.189])
    D.boxes('slot',[[.252,y,h-.86]for y in (-.382,.382)],[.139,.293,.175])
    D.tubes('mirror',[[.294,y,h-.849]for y in (-.38,.38)],[[.334,y,h-.849]for y in (-.38,.38)],.065,10)
    for t in [-1,1]:
        D.boxes('joint',[[0,t*1.559,h+.216+j*.087]for j in range(7)],[.39,.042,.04])
        D.beams('zinc',[.03,t*.77,h-1.09],[0,0,h-2.119],.089,.144)
        D.post('metal',0,t*1.268,h+1.12,h+1.252,.154,12)
        D.post('lensOff',0,t*1.268,h+1.237,h+1.457,.134,12,.111)
        D.post('slate',0,t*1.268,h+1.457,h+1.499,.108,12)
    D.box('metal',[.087,0,h+1.46],[.364,1.958,.659])
    D.label([.281,0,h+1.46],[1,0],1.871,.595,label,'rooftop')
    D.box('rubber',[.15,0,h-1.491],[.293,1.469,.425])
    D.label([.31,0,h-1.497],[1,0],1.406,.328,'机位引导  TFU','led')
    for t in [-1,1]:
        D.post('marker',.25,t*.923,-.102,1.072,.115,9)
        for a in [.27,.682]:D.post('rubber',.25,t*.923,a,a+.192,.122,9)
def face(M,m,y,z,width,height,x=FRONT):
    a=y-width/2;c=y+width/2;b=z-height/2+ZBOX;d=z+height/2+ZBOX
    M.quads(m,[[[x,a,b],[x,c,b],[x,c,d],[x,a,d]]])
# Display code is shared with the MSFS visibility components.
def glyph(M,word,mat):
    fonts={'S':(31,16,16,31,1,1,31),'T':(31,4,4,4,4,4,4),'O':(14,17,17,17,17,17,14),
           'P':(30,17,17,30,16,16,16),'V':(17,17,17,17,17,10,4),'E':(31,16,16,30,16,16,31),
           'R':(30,17,17,30,20,18,17),'K':(17,18,20,24,20,18,17)}
    for i,s in enumerate(word):
        for j,row in enumerate(fonts[s]):
            for b in range(5):
                if row&(16>>b):face(M,mat,(i-(len(word)-1)*.5)*.639+(b-2)*.099,.204+(3-j)*.159,.091,.151)
SEGMENTS=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
def digits(M,value,y):
    for ch in SEGMENTS[value]:
        i='abcdefg'.index(ch)
        if i in (0,3,6):face(M,'dgsAmber',y,.507+{0:.313,3:-.313,6:0}[i],.292,.058)
        else:face(M,'dgsAmber',y+(.175 if i in (1,2) else -.175),.507+(.157 if i in (1,5) else -.157),.063,.249)
def layout(M,emit):
    # emit(node_id,condition,simulated visibility) selects what to draw in Blender.
    def var(key):return '(L:TFU_DGS_'+key+', Number)'
    state=var('STATE')
    show=state+' 0 > '+state+' 3 < and'
    if emit('Beacon',show+' '+var('LAMP')+' 0 > and',lambda t:t['state'] in (1,2) and t['on']):
        for s in [-1,1]:M.post('beacon',0,s*1.268,ZBOX+1.23,ZBOX+1.461,.143,12,.121)
    if emit('Stop',state+' 3 ==',lambda t:t['state']==3):glyph(M,'STOP','dgsRed')
    if emit('Over',state+' 4 ==',lambda t:t['state']==4):glyph(M,'OVER','dgsRed')
    metres=var('M')
    for pos,(code,x)in enumerate([(metres+' 10 / flr',-.926),(metres+' 10 %',-.427),(var('T'),.266)]):
        for v in range(10):
            condition=show+' '+code+' '+str(v)+' == and'
            if pos==0 and v==0:continue
            if emit('Digit'+str(pos)+'_'+str(v),condition,lambda t:t['state'] in (1,2) and int(t['num'][pos])==v):digits(M,v,x)
    if emit('Measure',show,lambda t:t['state']in (1,2)):
        face(M,'dgsAmber',-.082,.212,.083,.086)
        for p in [.692,.885,1.078]:face(M,'dgsAmber',p,.376,.054,.342)
        for p in [.789,.981]:face(M,'dgsAmber',p,.546,.139,.048)
        for i in range(13):face(M,'dgsDim',-.99+i*.165,-.57,.127,.121)
    for t,v in enumerate([-1,0,1]):
        if not emit('Arrow'+str(t),show+' '+var('STEER')+' '+str(v)+' == and',lambda q:q['state'] in (1,2)and q['steer']==v):continue
        if v==0:
            face(M,'dgsGreen',0,-.152,.078,.412)
            for i in range(5):face(M,'dgsGreen',0,.048-.045*i,.058+.077*i,.037,.301)
        else:
            face(M,'dgsAmber',v*.654,-.133,.579,.087)
            for i in range(6):
                for t in [-1.,1.]:face(M,'dgsAmber',v*(.965-i*.045),-.133+t*i*.036,.079,.063,.302)
    for n in range(13):
        if emit('Range'+str(n),show+' '+var('BARS')+' '+str(n)+' >= and',lambda t:t['state']in (1,2)and t['bars']>=n):
            face(M,'dgsGreen' if n<9 else 'dgsAmber',-.99+n*.165,-.57,.127,.121,.296)
def example(label):
    state,steer,dist={'233':(2,-1,84),'145':(3,0,0),'106':(1,1,276),'108L':(2,0,33),'245':(2,1,162),'232':(2,0,58)}.get(label,(0,0,0))
    return dict(state=state,steer=steer,num=str(dist).zfill(3),bars=max(0,12-dist//10),on=True)
def hardware(S):
    for n,s in S.items():
        if s['kind']!='gate':continue
        q=anchor(s);a=s['axis']
        with D.frame([*q,0.],atan2(a[1],a[0])):
            D.group(SITE+'/01  近机位','地服 · 目视停靠引导台')
            body(n)
            state=example(n)
            if state['state']:
                D.group(SIMLAYER,'显示示例 '+n)
                layout(D,lambda name,code,show:show(state))
            if n=='233':
                D.camera('55   泊位引导  |  233 approach',[15.644,-3.351,6.179],[0.,0.,6.432],62,clip=.1,ev=.133)
                D.camera('56   驾驶舱高度  |  From the flight deck',[21.62,.732,4.621],[-2.,.254,6.027],31.8,clip=.1,ev=.23)
                D.camera('58   入位夜景  |  Follow-in at dusk',[44.24,.111,5.618],[-4.9,-8.209,6.116],48.5,clip=.1,ev=.48)
            if n=='145':D.camera('57   停止提示  |  Stand 145',[12.92,3.696,4.536],[0.,0.,5.917],53,clip=.14,ev=.248)
