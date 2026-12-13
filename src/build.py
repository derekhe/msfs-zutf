"""Generate TFU architectural geometry, the public movement layer, and views."""
import sys
from plan import *
from roof import roof
from envelope import envelope
def main():
    D.camera('01   双楼总览  |  South aerial',[0,-1740,953],[0,-118,8],43,clip=4)
    D.camera('02   东南鸟瞰  |  Apron',[1320,-1410,958],[65,-103,8],39,clip=2)
    D.camera('03   屋面正投影  |  Roof plan',[0,-.001,2450],[0,0,0],38,2230,clip=10)
    D.camera('04   T2 屋面  |  East wing',[1316,-138,801],[190,16,0],31,clip=2)
    D.camera('17   南侧全貌  |  South perspective',[0,-1580,645],[0,-119,8],36.5,clip=3)
    D.camera('18   交通中心  |  North approach',[-71,1310,675],[0,130,4],33.5,clip=3)
    D.camera('19   蜀锦双翼  |  Crowns',[746,-871,376],[8,-62,12],51,clip=1.8)
    D.camera('20   T1 指廊  |  Southwest pier',[-570,-824,144],[-231,-379,15],38,clip=1)
    D.camera('21   蓝调全景  |  Dusk',[0,-1550,733],[0,-174,18],36,clip=3,ev=.83)
    D.camera('22   夜色双翼  |  Blue hour',[-1225,-1286,815],[-5,-129,0],36,clip=2,ev=.8)
    D.camera('23   灯下连廊  |  Hotel and link',[0,-695,199],[0,-111,9],39,clip=1,ev=.58)
    # Scene 106 follows the public CSWADI south view. Parameters are recorded
    # to avoid moving the camera while the geometry is being refined.
    for key,ev in [('106   双楼 · 南侧对照  |  South court',.213),('107   双楼 · 南侧夜景  |  South at dusk',.85)]:
        D.camera(key,[-5.278,-1383.693,382.798],[-7.584,-33.662,12.109],31.886,clip=2.,ev=ev)
    D.camera('108   银色天窗与双翼  |  West crown',[-526.,-712.,314.],[-216.,45.,27.],39.5,clip=1.85,ev=.154)
    for key,ev in [('109   西侧全景  |  West overview',.197),('110   西侧夜景  |  West at dusk',.68)]:
        D.camera(key,[-1860.,-86.,622.],[-68.,0.,35.],38.86,clip=3.,ev=ev)
    D.camera('111   交通中心与站前  |  Forecourt',[14.,1218.,321.],[0.,65.,14.],32.9,clip=1.6,ev=.179)
    # Additional comparison against the east-facing oblique used in research/fit.py.
    D.camera('132   双楼余晖  |  Golden hour',[1401.13,-75.73,549.05],[88.61,31.96,73.98],28.349,clip=2.3,ev=.02)
    D.camera('133   银翼灯带  |  East roof lights',[1123.,312.,488.],[205.,-31.,18.],26.44,clip=1.8,ev=.779)
    # CSWADI built-project night oblique, derived by resection at twelve pier corners.
    D.camera('144   双翼流光  |  Southern lights',[-2.844,-1176.782,511.896],[-22.548,-167.524,0.],27.885,clip=2.33,ev=.956)
    D.camera('145   酒店北侧  |  Crescent after dark',[42.282,259.694,108.84],[-13.314,-182.72,16.055],51.854,clip=.633,ev=.681)
    D.camera('146   东向灯带  |  North forecourt',[-431.,1271.,338.441],[41.,23.,18.242],34.7,clip=1.692,ev=.822)
    D.camera('147   机坪晨光  |  East dawn',[765.638,-612.411,23.117],[444.571,-374.136,12.119],64.7,clip=.421,ev=.276)
    for k in [-1,1]:
        with terminal(k):
            print('Terminal',tn(k),flush=True)
            roof(k)
            envelope(k)
            from hall import departure
            from levels import core
            core(k)
            departure(k)
            from piers import concourses
            concourses(k)
            from courts import court
            court(k)
            if k>0:
                D.camera('05   车道边  |  T2 door 21',[187,-159,L4+1.78],[225,-66,L4+6.2],23,ev=.48)
                D.camera('24   T2 夜景  |  Departures',[179.35,-150.7,L4+1.63],[219,-90,L4+9.91],20.5,ev=.53)
                D.camera('06   空侧  |  Boarding bridges',[453,333,14.8],[310,215,9.7],33,ev=.2)
    D.group(SITE,'站坪')
    from apron import apron
    apron()
    from transit import connections
    connections()
    from urban import urban
    urban()
    from paths import airport_paths
    airport_paths()
    D.export()
if __name__=='__main__':main()
