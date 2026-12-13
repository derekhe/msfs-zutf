"""Original low-floor airside shuttle, electrical service and apron equipment.
Roof colour, body bands and the charging bay use the public south-tower photographs.
"""
from plan import *
def wheels(xs,w,r=.479,count=14):
    # Rubber arch lip, tyres, hubs, and concentric axle caps.
    for t in (-1,1):
        def row(key,h,start,end,R,n):
            D.tubes(key,[[x,t*start,h]for x in xs],[[x,t*end,h]for x in xs],R,n)
        row('slot',r,w-.18,w+.028,r*1.125,count)
        row('rubber',r,w-.235,w+.115,r,count)
        row('metal',r,w+.097,w+.127,r*.637,count)
        row('aluminium',r,w+.12,w+.141,r*.478,count)
        row('zincDark',r,w+.134,w+.158,r*.18,8)
def yellowlight(x,y,z):
    D.post('metal',x,y,z,z+.075,.13,9)
    D.post('amber',x,y,z+.075,z+.226,.088,9,.074)
def plates(x,front,h,serial):
    D.box('slot',[x,0,h],[.061,.584,.203])
    D.label([x+.037*front,0,h],[front,0],.535,.156,'川 A·'+str(serial),'electric')
def shuttle(serial,boarding=False):
    # Vehicle local X runs forwards.
    if boarding:
        from bus_cabin import body
        body()
    else:
        D.box('rubber',[0,0,.36],[12.92,2.72,.291])
        D.slab('carWhite',rounded(0,0,13.806,3.012,.423),1.12,.893)
        D.slab('slot',rounded(-.045,0,13.686,2.991,.443),2.789,1.685)
    D.slab('carWhite',rounded(-.085,0,13.712,3.06,.484),2.916,.194)
    D.slab('busYellow',rounded(-.093,0,13.736,3.079,.471),3.087,.274)
    D.slab('busYellow',rounded(-.41,0,11.201,2.91,.513),3.247,.23)
    D.slab('gold',rounded(-.8,0,7.66,2.24,.318),3.29,.065)
    for dx in [-2.75,-1.5,1.4,2.65]:
        D.post('metal',dx,0.,3.26,3.324,.522,16)
        D.post('zincDark',dx,0.,3.314,3.346,.441,12)
    D.boxes('metal',[[x,0,3.34]for x in np.arange(-3.32,3.31,.144)],[.036,1.237,.026])
    wheels([-3.642,3.63] if boarding else [-4.26,4.375],1.487,.464,18)
    # Windows inset individually in the black wrap.
    for side in ([] if boarding else [-1,1]):
        def at(y):return side*y
        D.box('blue',[-.3,at(1.513),.762],[11.747,.039,.046])
        D.box('blue',[-.3,at(1.509),.702],[11.783,.028,.021])
        for a,b in [(-6.271,-5.748),(-4.232,-2.881),(-2.812,-1.02),(.474,1.98),(2.048,3.453),(3.52,4.196),(5.752,6.31)]:
            D.box('autoGlass',[(a+b)/2,at(1.5),1.911],[b-a,.039,1.435])
            D.box('zincDark',[(a+b)/2,at(1.521),2.36],[b-a,.007,.036])
        for a in [-4.997,-.273,4.989]:
            D.box('slot',[a,at(1.522),1.409],[1.44,.046,2.336])
            for sign in [-1,1]:
                xx=a+sign*.349
                D.box('autoGlass',[xx,at(1.549),1.623],[.606,.031,1.809])
                D.box('zincDark',[xx,at(1.57),1.074],[.587,.012,.039])
                D.box('marker',[xx-sign*.228,at(1.57),1.516],[.025,.014,.372])
                D.box('traffic',[xx,at(1.576),1.003],[.128,.011,.103])
                D.box('rubber',[xx,at(1.551),.353],[.607,.019,.074])
        for xx in (-5.98,-2.15,1.81,5.982):
            D.box('marker',[xx,at(1.541),.514],[.121,.028,.064])
        D.label([1.88,at(1.526),.942],[0,side],2.11,.317,'成都天府  |  TIANFU','vehicle')
        D.label([-2.623,at(1.524),.942],[0,side],2.146,.304,'机坪摆渡车   APRON BUS','vehicle')
        D.beams('slot',[6.272,at(1.319),2.685],[6.921,at(1.802),2.689],.087,.064)
        D.box('slot',[6.912,at(1.79),2.394],[.197,.245,.636])
        D.box('mirror',[6.805,at(1.79),2.394],[.029,.216,.542])
        D.box('carWhite',[6.349,at(1.475),1.935],[.117,.075,1.941])
        # Rear air intake.
        D.boxes('zincDark',[[-6.077,at(1.523),.582+i*.058]for i in range(8)],[.526,.027,.023])
        for j,m in enumerate(('stop','traffic','tailLamp')):
            D.box(m,[-6.867,at(1.15),.59+.163*j],[.128,.205,.119])
    if boarding:
        for side in (-1,1):
            D.label([1.741,side*1.52,.938],[0,side],2.09,.291,'成都天府  |  TIANFU','vehicle')
            D.label([-2.578,side*1.519,.94],[0,side],2.076,.295,'机坪摆渡车   APRON BUS','vehicle')
            D.beams('slot',[6.272,side*1.319,2.685],[6.921,side*1.802,2.689],.087,.064)
            D.box('slot',[6.912,side*1.79,2.394],[.197,.245,.636])
            D.box('mirror',[6.805,side*1.79,2.394],[.029,.216,.542])
            D.box('tailLamp',[-6.866,side*1.138,.666],[.071,.234,.361])
    D.box('autoGlass',[6.798,0,1.827],[.105,2.196,1.444])
    D.box('autoGlass',[-6.89,0,1.891],[.069,2.164,1.277])
    D.box('slot',[6.869,0,2.598],[.038,2.301,.29])
    D.label([6.896,0,2.593],[1,0],2.124,.236,'天府机场   摆渡车','led')
    D.box('slot',[6.891,0,.693],[.081,2.346,.343])
    D.box('white',[6.914,0,.399],[.074,2.409,.159])
    D.boxes('storyLight',[[6.944,s,.711]for s in [-1.016,-.847,.847,1.016]],[.064,.124,.143])
    for y in (-.531,.531):
        D.beams('slot',[6.866,y,1.08],[6.89,y-.328,1.612],.043,.049)
        D.beams('slot',[6.876,y-.585,1.605],[6.891,y+.137,1.624],.023,.033)
    yellowlight(5.143,.731,3.195)
    plates(6.945,1,.618,serial);plates(-6.926,-1,.532,serial)
def charger():
    D.box('metal',[0,0,.12],[1.47,.929,.211])
    D.box('white',[0,0,1.13],[1.225,.674,1.868])
    D.box('tealCar',[0,0,1.84],[1.247,.704,.168])
    D.box('slot',[0,.345,1.362],[.684,.129,.513])
    D.box('ice',[0,.414,1.436],[.39,.036,.196])
    for t in [-1,1]:
        D.post('marker',t*.947,0,-.051,1.214,.115,8)
        for i in [.201,.624,.963]:
            D.post('rubber',t*.947,0,i,i+.16,.12,8)
        u=np.linspace(0,1,14)
        cable=np.c_[t*(.513+np.sin(u*pi)*.34),.277+u*.41,1.44-1.17*np.sin(u*pi)**.66-u*.172]
        D.rail('rubber',cable,.045,7)
def van(serial):
    # Medium service truck with high catering body and foldaway forward platform.
    D.box('metal',[0,0,.738],[7.927,1.879,.471])
    D.slab('carWhite',rounded(2.864,0,2.15,2.318,.219),2.588,2.136)
    D.slab('autoGlass',rounded(2.864,0,2.186,2.344,.222),2.463,1.004)
    D.box('carWhite',[2.87,0,2.563],[2.11,2.39,.224])
    D.box('metal',[3.942,0,1.016],[.097,1.415,.479])
    D.boxes('white',[[4.,0,.857+i*.101]for i in range(4)],[.077,1.338,.043])
    D.box('zinc',[-1.04,0,1.265],[5.961,2.294,.32])
    D.box('white',[-1.062,0,2.625],[5.911,2.302,2.531])
    for t in [-1,1]:
        for x in [-3.96,1.84,2.09,3.634]:
            D.box('silver' if x<2 else 'carWhite',[x,t*1.166,2.013],[.073,.057,3.731 if x<2 else 1.466])
        D.box('serviceRed',[-1.05,t*1.172,2.042],[5.835,.05,.152])
        D.box('steelBlue',[-1.05,t*1.17,1.912],[5.835,.042,.044])
        D.label([-1.05,t*1.187,2.839],[0,t],3.82,.664,'天府航空服务    TFU','vehicle')
        D.box('rubber',[3.748,t*1.361,1.932],[.146,.199,.422])
        D.beams('metal',[3.595,t*.994,2.33],[3.72,t*1.348,2.106],.069)
        D.box('storyLight',[3.938,t*.886,.859],[.095,.348,.22])
        D.box('tailLamp',[-4.04,t*.893,.701],[.071,.298,.185])
        D.boxes('marker',[[x,t*1.066,3.566]for x in (2.,2.621,3.783)],[.049,.061,1.018])
        D.box('marker',[2.89,t*1.066,4.04],[1.91,.061,.068])
    D.box('metal',[2.89,0,3.014],[1.987,2.241,.167])
    D.box('marker',[3.852,0,3.104],[.131,2.232,.247])
    yellowlight(2.186,0,3.085)
    wheels([-2.47,2.845],1.11,.436)
    plates(4.05,1,.642,serial);plates(-4.06,-1,.838,serial)
def parking_lot(x,y,side,ident,count):
    with D.frame([x,y,0.],0 if side>0 else pi):
        D.group(SITE+'/06  设备区地面','充电区铺装')
        D.slab('bayTar',rounded(0,0,22.72,count*5.16+1.91,1.804),-.051,.216)
        y0=-count*2.58
        for i in range(count+1):
            D.ribbon('traffic',[[-9.7,y0+5.16*i],[8.74,y0+5.16*i]],.139,-.024)
        for u in [-9.7,8.74]:
            D.ribbon('traffic',[[u,y0],[u,-y0]],.153,-.019)
        for i in range(count):
            b=y0+(i+.5)*5.16
            D.group(SITE+'/01  近机位','地服 · 机坪充电场 '+str(ident))
            D.boxes('marker',[[-7.832,b+v,.061]for v in [-1.22,1.22]],[.233,.893,.192])
            if i%2==0:
                with D.frame([-9.473,b,-.039],-pi/2):charger()
            if i in (2,5,9,13):continue
            with D.frame([-.57+(i%3)*.46,b-.118,-.05],(i%4-2)*.013):
                if i%5==1:van(ident+i)
                else:shuttle(ident+i)
def fleet():
    # Insets between the mapped Y3 centreline and backs of the remote positions.
    parking_lot(695.36,-702.26,1,27301,13)
    parking_lot(623.725,-643.44,-1,27323,9)
    D.camera('46   机坪摆渡车  |  Airside shuttle',[719.05,-694.776,4.15],[692.1,-707.64,2.7],45.5,clip=.18,ev=.26)
    D.camera('47   充电区  |  Electric fleet',[710.79,-678.41,1.627],[701.12,-688.89,1.816],30.1,clip=.14,ev=.21)
