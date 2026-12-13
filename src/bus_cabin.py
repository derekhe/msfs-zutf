"""Low floor passenger bay for the seven Blender-only bus examples.
Approximate AB14-type geometry, using published manufacturer's interior photos.
"""
from plan import *

def body():
    # Narrow floor and lined ceiling. The rear and driver cabs are separate
    # compartments. Only the three curb-side apertures are open.
    D.slab('rubber',rounded(0,0,13.676,2.933,.376),.322,.135)
    D.slab('busFloor',rounded(0,0,13.57,2.902,.363),.333,.018)
    D.slab('pearl',rounded(0,0,13.672,2.96,.402),2.744,.122)
    for x in (-6.21,6.192):
        D.box('carWhite',[x,0,.731],[1.285,2.925,.77])
        D.box('slot',[x,0,1.915],[1.19,2.926,1.62])
        D.box('silver',[x*.907,0,1.194],[.079,2.932,1.727])
        D.box('serviceGlass',[x*.897,0,1.863],[.048,2.593,.828])
        D.box('steelBlue',[x*.896,0,.614],[.128,2.62,.381])
        D.box('marker',[x*.883,0,1.037],[.031,2.603,.05])
        D.box('pearl',[x*.901,0,2.44],[.081,2.937,.32])
        side=-1 if x<0 else 1
        D.label([x*.89,0,2.427],[-side,0],1.548,.196,'请站稳扶好   Hold the handrail','led')
    for side in (-1,1):
        sign=side
        # Cabin coves, linear luminaires, air slots, end bumper rub strips.
        D.box('carWhite',[0,side*1.234,2.555],[11.136,.564,.272])
        D.box('linear',[0,side*.942,2.506],[10.88,.091,.052])
        D.box('white',[0,side*.952,2.622],[10.992,.117,.168])
        D.box('joint',[0,side*.844,2.658],[10.97,.036,.037])
        for a,b in [(-6.35,-5.722),(-4.282,-.993),(.447,4.269),(5.709,6.41)]:
            x=(a+b)*.5;w=b-a
            D.box('carWhite',[x,side*1.434,.72],[w,.143,.82])
            for z in (.703,.762):D.box('blue',[x,side*1.512,z],[w,.028,.025])
            D.box('slot',[x,side*1.45,1.096],[w,.117,.143])
            D.box('slot',[x,side*1.45,2.53],[w,.149,.42])
            D.box('busGlass',[x,side*1.462,1.729],[w,.042,1.129])
            D.box('rubber',[x,side*1.473,2.242],[w,.049,.037])
            for y in [a+.037,x,b-.037]:D.box('slot',[y,side*1.461,1.779],[.083,.113,1.418])
            D.tubes('silver',[a,side*1.311,1.16],[b,side*1.311,1.16],.021,7)
        for x in (-4.997,-.273,4.989):
            D.box('slot',[x,side*1.434,2.536],[1.532,.174,.397])
            D.box('metal',[x,side*1.414,.287],[1.47,.211,.091])
            for s in (-1,1):
                D.box('rubber',[x+s*.721,side*1.443,1.34],[.057,.141,2.251])
                if sign<0:
                    # Slim sliding leaf, stowed outside the window when open.
                    cx=x+s*1.069
                    D.box('busGlass',[cx,-1.598,1.373],[.642,.038,1.991])
                    for f in (-1,1):
                        D.box('navy',[cx+f*.339,-1.599,1.353],[.057,.063,2.103])
                        D.box('slot',[cx,-1.601,1.322+f*.99],[.656,.063,.12])
                    D.box('slot',[cx,-1.599,1.049],[.62,.059,.088])
                    D.box('busYellow',[cx,-1.637,1.061],[.419,.018,.028])
                    D.box('traffic',[cx,-1.635,1.573],[.068,.011,.246])
                else:
                    cx=x+s*.353
                    D.box('busGlass',[cx,1.44,1.48],[.676,.052,2.001])
                    D.box('rubber',[cx+s*.328,1.44,1.46],[.054,.113,2.196])
                    D.box('blackstone',[cx,1.424,1.045],[.672,.113,.119])
                    D.box('rubber',[cx,1.431,.493],[.674,.118,.32])
                    D.box('marker',[cx,1.35,1.072],[.346,.068,.039])
            D.box('busYellow',[x,side*1.166,.338],[1.396,.552,.008])
            D.box('metal',[x,side*1.418,.339],[1.421,.149,.013])
            D.box('traffic',[x,side*1.47,.345],[1.398,.043,.011])
            D.box('linear',[x,side*1.407,2.318],[.97,.117,.048])
        # Wheel housings and short inward-facing seats with moulded backs.
        for x in (-3.642,3.63):
            D.box('silver',[x,side*1.186,.557],[1.178,.497,.357])
        for x in (-3.528,3.56):
            D.box('pearl',[x,side*1.178,.521],[1.446,.495,.391])
            for dx in (-.341,.341):
                D.box('steelBlue',[x+dx,side*1.157,.773],[.659,.527,.136])
                D.box('steelBlue',[x+dx,side*1.369,.981],[.653,.083,.443])
                D.box('silver',[x+dx,side*1.356,1.208],[.47,.078,.036])
    for x in (-3.112,0.,3.112):D.light('摆渡车 · 车内照明',[x,0,2.468],[x,0,.12],85.,2.29,(.881,.936,1.),1.34)
    rails()

def rails():
    # Longitudinal handrails, bowed spreaders and soft grab loops.
    for sy in (-1,1):
        y=.788*sy
        for x in (-3.057,-1.295,1.094,3.188):
            D.post('silver',x,y,.327,2.38,.024,8)
            D.post('metal',x,y,.335,.39,.067,9,.035)
            D.post('zincDark',x,y,2.205,2.294,.046,8)
            D.post('busYellow',x,y,1.384,1.503,.026,7)
        D.tubes('silver',[-5.36,y,2.234],[5.352,y,2.234],.024,9)
        for x in np.linspace(-4.865,4.72,20):
            D.box('silver',[x,y,2.191],[.064,.049,.112])
            arc=np.array([[x+dx,y,2.146-dz]for dx,dz in [(0,0),(-.079,.152),(-.081,.199),(-.052,.227),(.051,.227),(.081,.199),(.079,.152),(0,0)]])
            D.tubes('white',arc[:-1],arc[1:],.012,6,caps=False)
    for x in (-3.057,-1.295,1.094,3.188):
        p=np.array([[x,y,2.569-.337*(abs(y)/.788)**3]for y in np.linspace(-.788,.788,11)])
        D.tubes('silver',p[:-1],p[1:],.024,8,caps=False)
        D.box('soffit',[x,0,2.604],[.163,1.336,.059])
