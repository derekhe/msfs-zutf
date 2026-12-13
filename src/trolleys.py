"""Nesting airside free-use trolleys. Static meshes, sized to the public indoor banks."""
from plan import *
def bank(x,y,z,yaw,n=7,caption=True):
    with D.frame([x,y,z],yaw):
        for i in range(n):
            with D.frame([-.316*i,0,0],0):
                for side in [-1,1]:
                    # Tapered forks leave room for the next cart.
                    t=side*.252
                    p=[[.453,side*.138,.183],[-.128,t,.197],[-.271,t,.319],[-.307,t,.884],[-.411,t,1.015]]
                    D.bars('silver',p,.031,.036)
                    D.bars('silver',[[.303,t,.598],[.26,t,.857],[-.323,t,.869]],.024)
                    D.bars('silver',[[-.289,t,.596],[.303,t,.598]],.023,.026)
                    for a in np.linspace(-.235,.24,7):
                        D.beams('silver',[a,t,.6],[a-.031,t,.854],.008)
                    D.tubes('rubber',[-.182,t-.023,.082],[-.182,t+.023,.082],.077,10)
                    D.tubes('silver',[-.182,t-.027,.082],[-.182,t+.027,.082],.043,8)
                    D.beams('metal',[-.18,t,.084],[-.149,t,.2],.052)
                D.beams('silver',[.435,-.14,.182],[.435,.14,.182],.043,.038)
                D.beams('metal',[.42,0,.077],[.433,0,.185],.068,.047)
                D.tubes('rubber',[.414,-.026,.076],[.414,.026,.076],.073,10)
                D.tubes('silver',[-.415,-.264,1.018],[-.415,.264,1.018],.022,7)
                D.tubes('jade',[-.415,-.21,1.018],[-.415,.21,1.018],.029,7)
                D.box('zinc',[-.31,0,.442],[.053,.499,.273])
                D.box('blue',[-.349,0,.444],[.037,.461,.245])
                if i==n-1:D.label([-.373,0,.444],[-1,0],.441,.214,'天府国际机场|CHENGDU  TFU','blue')
                if i==0:
                    for u in np.arange(.6,.859,.044):D.beams('silver',[.402-u*.165,-.25,u],[.402-u*.165,.25,u],.011)
                    D.box('metal',[.307,0,.754],[.035,.456,.137])
                    D.label([.329,0,.754],[1,0],.412,.13,'T F U','teal')
        if caption:
            D.post('silver',.726,.04,0.,1.926,.034,8)
            D.post('metal',.726,.04,0.,.065,.158,10)
            D.box('metal',[.726,.04,1.739],[.084,.729,.448])
            D.label([.678,.04,1.739],[-1,0],.686,.408,'手推车 | Trolleys','gate')
def provision(k):
    group(k,BOARD,'候机区 · 手推车')
    for s in (1,-1):
        for j in range(3):
            bank(358.12,s*(15.35+j*.716),L3+.015,.06*s,7,j==2)
    group(k,ARR,'行李厅 · 手推车')
    for s in (-1.,1.):
        for j in range(3):
            bank(245.3,s*(14.3+.74*j),L2+.035,pi,9,j==0)
