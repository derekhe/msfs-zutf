"""Local metric tangent frame with explicit MSFS object axes.
Datum is shared by all terminal cells, fixed sections, bridges and airport marks.
No geographic library dependency, also used by Blender's offline package reader.
"""
from math import sin,cos,atan2,radians,degrees,sqrt,hypot
ALIGN=22.05
LAT,LON=30.314,104.442
X0,Y0,H0=22.,6.,441.
A=6378137.
E2=1.-(1.-1./298.257223563)**2
ca,sa=cos(radians(ALIGN)),sin(radians(ALIGN))
c0,s0=cos(radians(LAT)),sin(radians(LAT))
def radius(s):return A/sqrt(1.-E2*s*s)
r0=radius(s0)
p0,z0=(r0+H0)*c0,((1.-E2)*r0+H0)*s0
def ll(x,y):
    # Work in ECEF rotated about the polar axis to the reference meridian.
    x=float(x)-X0;y=float(y)-Y0
    east,north=x*ca+y*sa,y*ca-x*sa
    p,z=p0-s0*north,z0+c0*north
    lon=atan2(east,p)
    d=hypot(p,east)
    lat=atan2(z,(1.-E2)*d)
    for _ in range(3):
        s=sin(lat);lat=atan2(z+E2*radius(s)*s,d)
    return degrees(lat),LON+degrees(lon)
def xy(lat,lon):
    phi,delta=radians(lat),radians(lon-LON)
    s=sin(phi);n=radius(s)
    p=(n+H0)*cos(phi)
    east=p*sin(delta)
    north=(((1.-E2)*n+H0)*s-z0)*c0-(p*cos(delta)-p0)*s0
    return X0+east*ca-north*sa,Y0+east*sa+north*ca
def convergence(lon):return (lon-LON)*s0
# In MSFS at heading 0, glTF +Z is forward and +X is port.
# Authoring maps local north to -Z and east to +X.
LIBRARY_HEADING=(180.+ALIGN)%360.
def local_yaw(heading,lon):
    return radians((LIBRARY_HEADING+convergence(lon)-heading+180.)%360.-180.)
