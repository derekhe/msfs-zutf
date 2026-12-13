"""Clip OSM public aerodrome features and align with the architectural model.
© OpenStreetMap contributors, ODbL 1.0. For flight simulation only.
"""
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,math,json
from collections import Counter,defaultdict
from sdk import ROOT,WORK
DB=ROOT/'assets/airfield.json'
def xy(lon,lat):
    a=math.radians(22.05)
    east=(lon-104.442)*96185
    north=(lat-30.314)*110858
    return round(22+east*math.cos(a)-north*math.sin(a),3),round(6+east*math.sin(a)+north*math.cos(a),3)
def convert():
    tree=ET.parse(ROOT/'research/fullfield.osm')
    def tag(e):return {t.get('k'):t.get('v') for t in e.findall('tag')}
    nodes={e.get('id'):xy(float(e.get('lon')),float(e.get('lat')))for e in tree.findall('node')}
    used={}
    points=[]
    def index(i):
        if i not in used:
            used[i]=len(points);points.append(nodes[i])
        return used[i]
    p=defaultdict(list)
    for el in tree.findall('way'):
        t=tag(el)
        category=t.get('aeroway','')
        if t.get('tower:type')=='aircraft_control':category='tower'
        if category not in ('taxiway','parking_position','apron','runway','stopway','tower','hangar','aerodrome'):continue
        line=[index(v.get('ref')) for v in el.findall('nd')]
        p[category].append([t.get('ref',t.get('name','')),line])
    attrs=defaultdict(dict)
    for el in tree.findall('node'):
        if el.find('tag') is None:continue
        t=tag(el)
        kind=t.get('aeroway')
        if kind in ('parking_position','gate','holding_position'):
            attrs[kind][index(el.get('id'))]=t.get('ref','')
    DB.write_text(json.dumps(dict(credit='© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright',origin='TFU aligned metres, survey.xy / sdk.ll',points=points,ways=p,nodes=attrs),ensure_ascii=False,separators=(',',':')),'utf-8')
def load():
    o=json.loads(DB.read_text('utf8'))
    return np.array(o['points']),o['ways'],{k:{int(i):v for i,v in d.items()} for k,d in o['nodes'].items()}
def report():
    P,W,N=load()
    net=set(i for k in ('taxiway','runway') for _,ids in W[k] for i in ids)
    ends=Counter(i for _,v in W['parking_position'] for i in (v[0],v[-1]))
    for kind in ('runway','tower'):
        for ref,idx in W[kind]:
            print(ref,len(idx),P[idx].mean(0).round(1) if kind=='tower' else P[idx][[0,-1]].round(1).tolist())
    rows=[]
    for num,(ref,idx) in enumerate(W['parking_position']):
        a,b=idx[0],idx[-1]
        label=ref or '/'.join(N['parking_position'][i]for i in idx if i in N['parking_position'])
        rows.append((num,label,'T' if a in net else ends[a],'T' if b in net else ends[b],*np.rint(P[[a,b]].flatten()).astype(int)))
    print(Counter((r[2],r[3])for r in rows))
    (WORK/'standraw.tsv').write_text('\n'.join('\t'.join(map(str,r))for r in rows))
    print('Nodes',len(P),'tagged ways',sum(bool(r[1]) for r in rows))
if __name__=='__main__':
    convert();report()
