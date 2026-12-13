"""Circular high mast headframes and apron floodlights.
A single lamp family is instanced AGL at all remote aprons.
"""
from plan import *
def layout():
    return json.loads((ASSETS/'floods.json').read_text('utf8'))
H=26.417
def tower(model,level):
    m=model
    high=H
    n=(14,10,7,4)[level]
    # Keep the entire shaft present at every distance, even across LOD transitions.
    m.post('metal',0,0,-.32,high+.083,.299+level*.039,n,.145+level*.049)
    m.post('joint',0,0,high-.211,high+.136,1.922,n if level<3 else 6)
    if level==3:
        m.post('apronLED',0,0,high-.274,high+.121,2.063,6)
        return
    m.post('concrete',0,0,-.42,.845,.861,n,.703)
    m.post('silver',0,0,high-.069,high+.38,.756,n)
    m.post('silver',0,0,high+.132,high+3.339,.067,max(4,n-4),.028)
    m.post('amber',0,0,high+.38,high+.824,.127,6)
    if level==2:
        m.post('apronLED',0,0,high-.319,high-.216,2.176,8)
        return
    for a in np.linspace(0,TAU,12,endpoint=False):
        with m.frame(angle=a):
            m.beams('joint',[1.931,0,high+.008],[2.437,0,high+.687],.757,.198)
            m.beams('apronLED',[2.043,0,high-.083],[2.545,0,high+.612],.695,.044)
            if level:continue
            m.box('metal',[1.807,0,high+.085],[.983,.071,.181])
            m.beams('silver',[2.137,-.396,high+.114],[2.137,.396,high+.114],.088)
            m.beams('silver',[1.91,-.329,high+.131],[1.924,-.329,high+.52],.057)
            m.box('joint',[.367,0,.913],[.135,.083,.144])
            m.post('metal',.523,0,.817,.944,.051,6)
    if level==0:
        m.box('silver',[.314,0,1.781],[.242,.495,.827])
        m.box('zincDark',[.44,0,1.782],[.031,.385,.733])
        m.box('marker',[.466,0,1.873],[.041,.177,.106])
        m.post('joint',0,0,.819,.9,.604,14)
        for h in (8.815,17.81,24.73):
            m.post('silver',0,0,h,h+.203,.361-h*.005,12)
        t=np.linspace(0.,TAU,15)
        m.rail('silver',np.stack([1.783*np.cos(t),1.783*np.sin(t),high+0.*t+.201],1),.05,6)

def draw():
    for i,p in enumerate(layout()):
        D.group('06  空港建筑/03  远机坪灯光','高杆灯 %03d'%i)
        with D.frame([*p,0]):
            tower(D,0)
            # Broad area sources for the night study. The simulator uses
            # two overlapping flood beams from one instanced model.
            for t in (-1,1):
                D.light('夜景 · 远机坪 %03d'%i,[t*1.913,0,H-.695],[t*24.,0,0],14603,9.11,(1.,.789,.617),8.14)
