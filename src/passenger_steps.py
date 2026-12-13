"""Self-propelled mobile boarding stairs in the Blender remote-stand scenes.
The service positions in MSFS are left vacant for animated ground services.
"""
from plan import *
from ground_service import wheels,yellowlight,plates

def steps(serial):
    # Forward end is +X, with the driver under the landing.
    D.box('rubber',[.56,0,.406],[6.93,1.947,.379])
    D.box('carWhite',[.559,0,.698],[6.943,1.892,.297])
    wheels([-2.215,2.345],1.075,.46,18)
    D.box('carWhite',[.271,0,.97],[2.034,2.26,.603])
    D.box('metal',[.732,0,1.306],[1.893,2.103,.104])
    for t in (-1,1):
        for x in [-2.25,2.36]:
            D.box('carWhite',[x,1.072*t,1.013],[1.771,.424,.194])
        for x in np.arange(-3.004,3.261,.421):
            D.box('stop',[x,t*(1.296 if abs(x)>1.345 else 1.139),1.044],[.247,.031,.091])
        for x in [-2.894,3.154]:
            D.post('joint',x,t*1.211,.321,.933,.068,10)
            D.post('busYellow',x,t*1.211,.284,.364,.147,10)
        D.box('zincDark',[.242,t*1.147,1.207],[.94,.034,.036])
        D.box('zincDark',[-1.04,t*.984,1.149],[.683,.337,.67])
        D.box('marker',[-1.04,t*1.164,1.23],[.089,.021,.11])
        D.beams('silver',[-2.4,t*.626,.956],[.926,t*.626,3.146],.103,.154)
        D.beams('zincDark',[2.184,t*.976,1.112],[.917,t*.976,3.177],.141,.131)
        D.beams('silver',[1.179,t*.843,1.11],[-.841,t*.843,2.143],.126,.133)
        D.tubes('metal',[-.016,t*.884,1.732],[-1.41,t*.884,.918],.105,10)
        D.tubes('silver',[-.16,t*.884,1.648],[1.744,t*.884,2.874],.064,10)
    D.box('white',[3.273,0,1.048],[1.77,2.256,.733])
    D.box('carWhite',[3.132,0,2.109],[1.492,2.258,1.413])
    D.box('autoGlass',[3.187,0,2.086],[1.526,2.278,1.172])
    D.beams('autoGlass',[4.112,0,1.326],[3.886,0,2.695],2.033,.135)
    D.box('zincDark',[3.927,0,1.436],[.335,2.069,.391])
    D.box('carWhite',[3.167,0,2.795],[1.779,2.341,.114])
    D.box('zincDark',[4.204,0,.84],[.182,2.284,.14])
    for t in (-1,1):
        D.beams('white',[4.11,t*1.097,1.297],[3.921,t*1.097,2.749],.143,.104)
        D.boxes('white',[[x,t*1.133,2.123]for x in [2.46,3.517]],[.086,.063,1.336])
        D.box('steelBlue',[3.369,t*1.139,1.289],[1.432,.04,.398])
        D.label([3.368,t*1.17,1.279],[0,t],1.006,.198,'TFU  '+str(serial),'vehicle')
        D.box('storyLight',[4.167,t*.769,1.1],[.087,.431,.156])
        D.beams('metal',[3.83,t*1.1,2.321],[3.992,t*1.331,2.068],.061,.059)
        D.box('joint',[3.958,t*1.355,1.991],[.094,.183,.36])
    plates(4.276,1,.867,serial+6230)
    D.box('silver',[2.538,0,3.247],[3.253,2.427,.164])
    D.box('rubber',[4.214,0,3.218],[.231,2.448,.217])
    # Nineteen individual anti-skid nosings and risers, with a raised outside edge.
    for j in range(19):
        x=.931-(j+.5)*.294
        z=3.329-(j+1)*.164
        D.box('aluminium',[x,0,z-.028],[.293,2.164,.056])
        D.box('metal',[x+.134,0,z+.049],[.031,2.164,.182])
        D.box('marker',[x-.117,0,z+.001],[.054,2.124,.017])
    for t in (-1,1):
        D.beams('silver',[-4.673,t*1.093,.083],[1.082,t*1.093,3.278],.131,.24)
        D.beams('carWhite',[-4.693,t*1.091,.631],[1.167,t*1.091,3.901],.098,.991)
        D.beams('steelBlue',[-4.575,t*1.143,.407],[1.118,t*1.143,3.58],.028,.112)
        for s,z in [(1.019,1.041),(1.12,1.218)]:
            D.tubes('metal',[-4.583,t*s,z],[1.332,t*s,z+3.297],.034,10)
        D.box('busYellow',[1.83,t*1.223,3.754],[2.726,.084,.997])
        D.label([1.913,t*1.271,3.749],[0,t],2.093,.351,'天府机场   TFU','vehicle')
        for z in [4.682,4.193]:
            D.beams('metal',[.45,t*1.212,z],[4.056,t*1.212,z],.064,.07)
        D.boxes('busYellow',[[x,t*1.218,4.435]for x in [.587,3.158]],[.084,.08,.511])
        D.boxes('metal',[[x,t*1.214,3.981]for x in [3.347,4.007]],[.069,.079,1.447])
        D.box('rubber',[4.072,t*1.213,3.973],[.104,.123,1.46])
    yellowlight(2.967,1.215,4.686)
