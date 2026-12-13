"""Details in the rotunda frame of a passenger boarding bridge. Each assembly
also works with the MSFS movable telescopic model and its four LODs.
"""
from modelkit import *
def ad(D,a,b,y,z0,z1,h,variant):
    # x increases to the right as seen from -Y. The upper strip is red.
    s=1 if y>0 else -1
    pts=np.array([[a,y,z0],[b,y,z1],[b,y,z1+h],[a,y,z0+h]])
    u=.5 if variant==0 else 0.
    corners=np.array([[.008,u+.012],[.992,u+.012],[.992,u+.487],[.008,u+.487]])
    if (s>0)^D.flip:corners=corners[[1,0,3,2]]
    D.send('display_bridgeads',pts,[2,1,0,3,2,0]if s>0 else [0,1,2,0,2,3],uv=corners)
    D.beams('aluminium',pts,pts[[1,2,3,0]],.068,.069)
    D.beams('pearl',pts-[0,.073*s,0],pts[[1,2,3,0]]-[0,.073*s,0],.137,.129)
def fan(D,x,y,z,fine):
    D.tubes('slot',[x-.024,y,z],[x+.044,y,z],.488,16 if fine else 10)
    D.tubes('metal',[x+.033,y,z],[x+.061,y,z],.429,18 if fine else 10)
    if not fine:return
    for j in range(5):
        t0=j*TAU/5
        a=A([cos(t0),sin(t0)])
        b=A([cos(t0+.424),sin(t0+.424)])
        p=np.array([[x+.082,*(.105*a+[y,z])],[x+.103,*(.402*a+[y,z])],
                    [x+.069,*(.399*b+[y,z])],[x+.061,*(.054*b+[y,z])]])
        D.quads('silver',p)
    D.tubes('mullion',[x+.061,y,z],[x+.131,y,z],.116,9)
    for r in [.221,.361,.477]:
        circ=arc(y,z,r,0,360,16)
        D.rail('rubber',np.c_[np.full(len(circ),x+.139),circ],.012,4)
    D.beams('metal',[[x+.133,y-.403,z-.238],[x+.133,y+.245,z-.381]],
        [[x+.133,y+.403,z+.238],[x+.133,y-.245,z+.381]],.031,.039)
def conditioner(D,x,level=0):
    # Air-conditioning unit entirely carried by the fixed barrel.
    with D.frame([x,0,-1.461]):
        fine=level==0
        D.box('white',[0,0,0],[4.388,2.119,1.12])
        D.box('zincDark',[0,0,.59],[4.32,2.033,.069])
        D.box('busYellow',[0,0,-.612],[4.463,2.147,.103])
        for t in [-1,1]:
            y=1.068*t
            D.box('mullion',[.501,y,0],[3.064,.05,.828])
            D.boxes('pearl',[[k,y,.903]for k in [-1.51,.023,1.646]],[.111,.177,.676])
            fan(D,2.219,.511*t,.015,fine)
            if fine:
                D.boxes('silver',[[.51,1.114*t,z]for z in np.arange(-.381,.411,.077)],[3.037,.054,.05])
                D.boxes('white',[[dx,1.128*t,0]for dx in [-1.012,.44,2.033]],[.103,.04,.911])
                D.box('blue',[-1.6,1.106*t,.134],[.548,.047,.119])
                D.box('metal',[-1.737,1.116*t,-.127],[.18,.04,.11])
                D.boxes('slot',[[k,1.083*t,-.618]for k in np.arange(-2.011,2.208,.223)],[.108,.012,.096])
                D.beams('white',[[k,y,.599]for k in [-1.47,.03,1.606]],[[k,1.711*t,1.097]for k in[-1.47,.03,1.606]],.097,.137)
        p=bez([2.21,1.134],[3.483,.974],[2.122,.372],[3.436,.219],16)
        a=np.c_[p[:,0],np.full(len(p),-.181),p[:,1]]
        D.rail('marker',a,.19,8)
        if fine:
            D.tubes('metal',a[:-1:2],a[:-1:2]+unit(a[1::2]-a[:-1:2])*.039,.211,8)
        D.tubes('joint',[3.435,-.183,.219],[3.762,-.183,.219],.226,9)
        D.beams('zincDark',[3.612,-.183,.359],[3.612,-.183,1.136],.183,.217)
def lattice(D,a,b,y,low,top,tilt=0.,count=5):
    x=np.linspace(a,b,count+1)
    z=np.where(np.arange(count+1)%2,top,low)+x*tilt
    D.bars('white',np.stack([x,0*x+y,z],axis=1),.072,.092)
def beacon_box(D,x,y,z):
    # A recessed apron-facing maintenance light.
    D.box('joint',[x,y,z],[.417,.254,.136])
    D.box('light',[x,y,z-.074],[.283,.208,.046])
