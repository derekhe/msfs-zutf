"""Sculptural air traffic control towers, exterior only. Public architectural references."""
from plan import *
def ring(r,z,n=64,phase=0):
    a=np.linspace(0,TAU,n+1)+phase
    return np.column_stack([r*np.cos(a),r*np.sin(a),a*0+z])
def drum(z0,z1,r0,r1,mat,n=56,split=None):
    a,b=ring(r0,z0,n),ring(r1,z1,n)
    D.strip(mat,a,b,sm=n>=48)
    if split:
        D.beams(split,a[:-1],b[:-1],.103,.142)
def top(z,r):
    D.post('slate',0,0,z-.18,z,r,44)
    for n in range(17):
        a=n*TAU/17;x,y=np.cos(a)*r*.873,np.sin(a)*r*.873
        h=[.52,.8,1.65,1.08][n%4]
        D.post('silver',x,y,z,z+h,.063,6)
        if n%4==0:D.post('tailLamp',x,y,z+h,z+h+.24,.154,9)
    D.post('silver',1,-.73,z,z+2.83,.096,8)
    D.post('tailLamp',1,-.73,z+2.83,z+3.09,.146,9)
def tower1():
    D.group('06  空港建筑/01  双塔台','南塔  |  太阳神鸟 · 裙房')
    # Low three-wing annex opening toward the terminal.
    D.slab('cement',rounded(0,-8,118,105,10),.02,1.03)
    p=rounded(0,-11,88,69,3.4).difference(rect(-22,-19,22,36))
    D.slab('zinc',p,11.5,12.15,'aluminium')
    for a in outlines(p):
        D.wall('serviceGlass',np.array(a)*1.0012,1.63,4.52)
        D.wall('facade',np.array(a)*1.0012,6.11,9.58)
        t=samples(a,2.16)
        D.boxes('pearl',xyz(t,5.65),[.23,.23,11.7])
        D.bars('pearl',xyz(a,11.46),.5,.74)
    D.slab('metal',rounded(0,-8,13.,36.,3.4),9.45,9.8,'serviceGlass')
    for i in [-1,1]:
        for k in [-5,4,14]:
            D.box('joint',[i*31,k,12.04],[8.05,6.42,1.17])
            D.box('aluminium',[i*31,k,12.71],[7.83,6.13,.34])
    D.group(D.coll,'南塔  |  旋升肋片与塔冠')
    curve=PchipInterpolator([0,15,32,47,58,66,73,80,82.6],[6.37,6.13,6.,6.52,7.52,8.99,10.71,13.29,14.36])
    def r(z):return float(curve(z))
    stages=[0,12,25,36,42,48,54,59,62,65,67.3,68.5,71.3,73.96,75.6,79.9,82.6]
    for a,b in zip(stages,stages[1:]):
        mat={67.3:'mullion',71.3:'window',75.6:'slate'}.get(a,'pearl')
        drum(a,b,r(a),r(b),mat,96)
        if mat=='mullion' or mat=='slate':
            for z in np.arange(a+.05,b,.427 if mat=='slate' else .293):
                drum(z,z+.221,r(z)+.069,r(z+.221)+.073,'silver',96)
    zz=np.linspace(.06,82.61,38)
    for n in range(48):
        a=TAU*n/48+.0058*zz+.0000133*zz**2
        rad=curve(zz)
        # Keep each fin radial even as the swept surface starts to flare.
        def skin(dr,side):
            u=a+side*.106/rad
            return np.column_stack([(rad+dr)*np.cos(u),(rad+dr)*np.sin(u),zz])
        out=.243+.491*(zz/83.)**1.85
        D.strip('aluminium',skin(-.116,-1),skin(out,-1),True)
        D.strip('white',skin(out,-1),skin(out,1),True)
        D.strip('pearl',skin(out,1),skin(-.116,1),True)
    D.post('zincDark',0,0,82.51,82.61,r(82.6),96)
    for z0,z1,r0,r1,m in [(82.61,83.15,11.2,11.44,'aluminium'),(83.15,85.97,11.44,12.53,'window'),
             (85.97,87,12.7,12.96,'zinc'),(87,89.4,12.96,7.14,'pearl'),(89.4,90.15,7.14,7.14,'aluminium'),
             (90.15,94.13,7.14,8.45,'facade'),(94.13,94.54,8.82,8.93,'silver'),(94.54,99.86,8.93,10.37,'pearl')]:
        drum(z0,z1,r0,r1,m,28,'metal' if m in ('facade','window')else None)
    for z in [95.83,97.3,98.7]:drum(z,z+.064,8.96+(z-94.54)*.27,9.+(z-94.54)*.27,'aluminium',28)
    for z,r0 in [(82.62,13.87),(85.97,12.66),(94.15,8.45)]:D.rail('linear',ring(r0,z,56),.056)
    top(99.9,10.35)
    D.camera('35   太阳神鸟塔台  |  South tower',[-92.,-212.,67.],[0.,50.,50.],42.,ev=.12)
    D.camera('36   塔冠回望  |  From tower one',[118.,-110.,91.],[-54,181,61],40.,ev=.05)
def tower2():
    D.group('06  空港建筑/01  双塔台','北塔  |  玉琮')
    D.slab('cement',rounded(0,0,53,56,5.2),.3,1.11)
    D.post('zinc',0,0,-.63,53.5,5.01,44)
    for j in range(10):
        z=.25+5.23*j
        l=11.5+1.94*(j/9)**4
        q=rounded(0,0,l,l,2.31)
        D.slab('pearl',q,z+4.49,4.42,'pearl')
        D.slab('window',q.buffer(-.284),z+5.31,.911,'window')
        for side in [-1,1]:
            for s in [-1,1]:
                D.box('silver',[side*(l*.5-.24),s*2.89,z+2.1],[.59,1.86,4.23])
    D.post('slate',0,0,52.42,54.58,7.,32,9.5)
    for a,b,c,d,m in [(54.58,55.8,9.5,10.2,'silver'),(55.8,58.7,10.2,10.5,'window'),(58.7,61.3,10.5,7.,'pearl'),(61.3,65.56,7.,8.27,'facade'),(65.56,69.,8.51,9.9,'zinc')]:
        drum(a,b,c,d,m,24,'metal' if m in ('window','facade') else None)
    top(69.,9.87)
def towers(field):
    for name,ids in field.W['tower']:
        x,y=Polygon(field.P[ids]).centroid.coords[0]
        with D.frame([x,y,0]):
            if name.startswith('1'):tower1()
            else:tower2()
