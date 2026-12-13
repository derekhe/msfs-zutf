"""Concessions and luminous soffit under the check-in floor, at L3.
The lease lines and tenant names are illustrative. Keep all passenger routes clear.
"""
from plan import *
from transit import board,guard
from reclaim import host
from retail import shelf

def bookwall(no):
    # Undulating lit bookshelf, a reading nook and different sized book covers.
    rng=np.random.default_rng(4332+no)
    for s in (-1,1):
        D.box('warmhotel',[-5.756,3.814*s,1.819],[.41,7.6,3.529])
        D.boxes('oak',[[-5.357,y*s,1.976] for y in np.arange(.04,7.606,.25)],[.154,.09,3.92])
        for j in range(4):
            y=(.989+j*1.86)*s
            D.box('maple',[-5.207,y,1.76],[.157,1.797,3.46])
            D.box('floorWarm',[-5.093,y,1.7],[.112,1.714,3.381])
            for n in range(6):
                z=.212+.523*n
                D.box('oak',[-4.97,y,z],[.399,1.765,.061])
                D.box('frost',[-4.926,y,z-.038],[.149,1.685,.018])
                for c in (-1,0,1):
                    m=rng.choice(['gold','jade','cream','white','rose','carRed','brass','metal','ice','slate','sapphire','terra'])
                    h=rng.uniform(.27,.396)
                    yy=y+.487*c+rng.uniform(-.041,.041)
                    D.box(m,[-4.928,yy,z+h*.5+.026],[.128,.31,h])
                    D.box('silk',[-4.857,yy,z+h*.68],[.012,.228,.042])
        for j in [0,1]:
            with D.frame([-2.735,(1.97+j*2.408)*s,0],pi):
                shelf(0,0,.028)
        D.box('metal',[-1.314,s*6.42,.665],[1.157,1.784,1.27])
        D.box('cream',[-1.312,s*6.42,1.323],[1.284,1.894,.083])
        D.box('navy',[-1.361,s*6.42,1.596],[.213,1.026,.491])
    D.post('maple',-1.895,.17,.023,.143,1.389,34)
    D.post('silk',-1.895,.17,.13,.244,1.35,34)
    D.post('frost',-1.895,.17,.20,.236,1.36,34)
    with D.frame([-1.954,.184,.245],.238 if no else -.28):host(no==0)
    for t in (0.,1.):
        D.rail('brass',[[-4.748+t*3.851,y,2.751+.468*cos(y*.698)] for y in np.arange(-7.61,7.7,.24)],.055)
        for y in np.arange(-7.286,7.4,.844):
            z=2.751+.468*cos(y*.698)
            D.tubes('brass',[-4.748+t*3.851,y,z],[-4.748+t*3.851,y,3.961],.013,6)
            D.post('claimLight',-4.748+t*3.851,y,z-.128,z+.057,.122,10,.09)

def kiosk(k,y,i):
    ad=abs(i)==4
    shop=['茶舍   TEA ROOM','书屋   BOOKS','蜀地好礼   GIFTS','锦绣   SILK',''][abs(i)]
    exterior='oak' if i%2==0 else 'walnut'
    with D.frame([319.66,y,L3]):
        if ad:
            D.box('plaster',[-6.571,0.,2.114],[1.632,19.04,4.352])
            for j in range(3):
                D.box('metal',[-5.7,(j-1)*6.247,2.163],[.197,6.211,3.506])
                D.artwork([-5.589,(j-1)*6.247,2.163],[1,0],6.065,3.312,['shu','cityscreen','panda'][j])
            return
        D.box('cream',[-7.219,0,2.119],[.397,18.961,4.452])
        D.box('floorWarm',[-3.381,0,.014],[7.41,18.67,.026])
        D.box('plaster',[-3.517,0,3.923],[7.83,18.972,.276])
        D.box(exterior,[.043,0,3.793],[.872,18.994,1.186])
        D.box('brass',[.51,0,3.269],[.076,18.864,.078])
        D.box('linear',[.44,0,3.16],[.155,18.892,.042])
        board([.566,0,3.816],[1,0],7.41,.714,shop,'shop','bronze')
        for t in (-1,1):
            D.box(exterior,[-3.592,t*9.182,1.968],[7.728,.628,3.918])
            D.box('pearl',[.169,t*8.721,1.574],[.779,1.51,3.171])
            D.boxes('brass',[[.584,t*(8.171+q*.162),1.606] for q in range(8)],[.056,.052,3.113])
            D.box('linear',[-2.754,t*3.804,3.734],[.111,7.419,.071])
            D.box('clear',[.027,t*5.771,1.576],[.034,4.413,3.156])
            D.box('metal',[.054,t*3.536,1.58],[.097,.079,3.183])
            D.box('silver',[.057,t*5.792,.142],[.143,4.472,.21])
        if abs(i)==1:
            bookwall(int(i<0))
        else:
            for j in range(-1,2):
                D.box(exterior,[-6.23,j*5.79,1.836],[1.532,5.784,3.622])
                D.artwork([-5.451,j*5.79,1.926],[1,0],5.614,3.109,('fragrance','shu','panda','silkroad')[(j+i)%4])
            for t in (-1,1):
                with D.frame([-2.184,t*4.987,0],pi):
                    shelf(.0,-1.371,.038);shelf(0.,1.371,.038)
            D.box(exterior,[-3.986,0,.591],[1.18,4.643,1.112])
            D.box('cream',[-3.982,0,1.175],[1.31,4.792,.122])
            for j in (-1,1):
                D.box('navy',[-4.021,j*1.401,1.437],[.131,.553,.438])
                D.box('ice',[-3.952,j*1.401,1.467],[.014,.52,.359])
def frontages(k):
    group(k,BOARD,'夹层下 · 书屋与店铺')
    for i in range(-4,5):kiosk(k,19.*i,i)
    for s in (-1,1):
        D.box('white',[312.198,s*90.16,L3+2.204],[.284,9.774,4.407])
        guard([[230.53,s*95.087],[312.3,s*95.087]],L3)
        D.box('linear',[339.994,s*88.982,L4-.573],[.137,149.939,.133])
    group(k,BOARD,'连接区 · 导光带与顶棚边缝')
    for x in (320.85,327.,337.24):
        for t in (-1,1):
            D.box('linear',[x+t*.106,0,L4-.59],[.066,180.11,.043])
    D.boxes('soffit',[[329.727,j,L4-.56]for j in range(-88,89,2)],[20.41,.021,.028])
    D.boxes('silver',[[x,0.,L4-.557] for x in range(322,338,2)],[.018,179.41,.025])
    for y in (-66.,-38.,0.,38.,66.):
        for x in (322.,337.):
            D.light(tn(k)+' · 指廊接续',[x,y,L4-.676],[x+.5,y,L3+.726],817.,5.8,(1.,.967,.891),14.)
    for t in (-1,1):
        board([336.,t*41.46,L3+3.205],[0,-t],7.142,1.017,
              ('↑   '+(('201–216' if t>0 else '230–252') if k>0 else ('101–117'if t>0 else '129–145'))+'    登机口|Gates'),'gate',suspend=.664)
        D.label([336.,t*41.548,L3+3.205],[0,t],7.14,1.011,'↑   中央商业区    登机口|Main plaza      Gates','way')
    if k>0:
        D.camera('159   熊猫书屋  |  Bookshop',[324.998,-19.92,L3+1.574],[317.53,-18.72,L3+1.827],23.212,ev=.864)
        D.camera('160   去南指廊  |  South pier junction',[342.54,-28.347,L3+1.617],[329.51,-41.617,L3+1.823],20.53,ev=.523)
        D.camera('161   中央厅商店  |  Gallery',[332.295,4.34,L3+1.75],[318.061,23.662,L3+1.993],25.942,ev=.66)
