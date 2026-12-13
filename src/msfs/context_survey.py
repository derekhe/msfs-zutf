"""Normalize publicly mapped context around the airport. ODbL, see assets/ODbL.md."""
import xml.etree.ElementTree as ET
import json
from collections import defaultdict
from survey import ROOT,xy
import shapely as sh
def convert():
    tree=ET.parse(ROOT/'research/fullfield.osm')
    nodes={e.get('id'):xy(float(e.get('lon')),float(e.get('lat')))for e in tree.findall('node')}
    data=defaultdict(list)
    for way in tree.findall('way'):
        t={a.get('k'):a.get('v') for a in way.findall('tag')}
        kind=sub=None
        if t.get('building') and t.get('building') not in ['construction','roof']:kind,sub='building',t['building']
        elif t.get('man_made')=='storage_tank':kind,sub='tank',''
        elif t.get('natural')=='water':kind,sub='lake',''
        elif t.get('landuse') in ['industrial','commercial','grass','forest']:kind,sub='land',t['landuse']
        elif t.get('natural')=='wood':kind,sub='land','forest'
        elif t.get('waterway') in ['river','stream','drain','canal']:kind,sub='channel',t['waterway']
        elif t.get('highway')=='bus_guideway':kind,sub='guideway','PRT'
        elif t.get('highway') and t.get('highway') not in ['path','cycleway','footway','construction']:kind,sub='road',t['highway']
        if kind is None or 'tunnel' in t and t['tunnel']!='no':continue
        p=[nodes[x.get('ref')]for x in way.findall('nd')]
        if len(p)<(2 if kind in ['channel','road','guideway'] else 4):continue
        if kind in ('channel','road','guideway'):
            geom=sh.LineString(p)
            if geom.length<3:continue
            p=geom.simplify(.27).coords[:]
        else:
            geom=sh.Polygon(p).buffer(0)
            if geom.area<6 or geom.geom_type!='Polygon':continue
            p=geom.simplify(.18).exterior.coords[:]
        if not geom.intersects(sh.box(-5200,-5800,6400,4900)):continue
        data[kind].append([sub,int(t.get('building:levels','0')) if t.get('building:levels','').isdigit() else 0,p])
    (ROOT/'assets/district.json').write_text(json.dumps({'credit':'© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright','data':data},separators=(',',':')),'utf8')
    print({k:len(a) for k,a in data.items()})
    for typ,h,p in data['building']:
        g=sh.Polygon(p)
        if g.area>12000 or typ!='yes':print(typ,h,*(int(v)for v in g.bounds))
if __name__=='__main__':convert()
