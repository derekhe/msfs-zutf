"""Passenger paths from the authored gates to MSFS 2024 jetways and airport buses.
Route definition is independent of jetway movement. MSFS handles the moving section.
"""
from sdk import *
import sys
sys.path.insert(0,str(ROOT/'src'))
from georef import xy
from stand_ids import identifier
from plan import site,xyz,L2,L3,normal
from envelope import anchors
from jetway import layout
from dataclasses import dataclass,field
import math
@dataclass
class WalkGraph:
    nodes:dict=field(default_factory=dict)
    edges:dict=field(default_factory=dict)
    def vertex(self,key,q,tag=''):
        assert key not in self.nodes
        a=np.array(q,dtype=float)
        assert a.shape==(3,) and np.isfinite(a).all(),q
        self.nodes[key]=(a,tag)
        return key
    def line(self,left,right):
        k=left+'_'+right
        assert k not in self.edges and left!=right and left in self.nodes and right in self.nodes
        self.edges[k]=(left,right)
    def save(self,directory,identifier):
        # World-space nodes use lat, lon, altitude. At ZUTF the two main
        # terminal assemblies and the flattened area have the same datum.
        from scenery import DATUM
        emit=['[Version]','major = 1','minor = 0','','[MainGraph.0]','coordinate_system = world',
              'nodes = '+', '.join(self.nodes),'edges = '+', '.join(self.edges)]
        for j,(name,(point,tag))in enumerate(self.nodes.items()):
            lat,lon=ll(*point[:2])
            emit+=['',f'[Node.{j}]','name = '+name,f'pos = {lat:.11f}, {lon:.11f}, {DATUM+point[2]:.4f}']
            if tag:emit.append('tag = '+tag)
        for j,(name,(a,b))in enumerate(self.edges.items()):
            emit+=['',f'[Edge.{j}]','name = '+name,'nodeStart = '+a,'nodeEnd = '+b]
        directory.mkdir(exist_ok=True,parents=True)
        (directory/('navigation_graph_ZUTF_'+identifier+'.cfg')).write_text('\n'.join(emit)+'\n',encoding='ascii')
    def chain(self,key,points,start='',end=''):
        for j,c in enumerate(points):
            a=self.vertex(f'{key}{j}',c,start if not j else end if j==len(points)-1 else '')
            if j:self.line(b,a)
            b=a

def connect_gate(inside,directory,label,group,destination,stem):
    k=-1 if int(group[:3])<200 else 1
    p,v,ang,length=anchors(k)[group]
    width,split,c=layout(group,length)
    # Along the centre of the clear queue lane between the stanchions.
    def world(s=0.,t=0.,h=L3):
        return np.r_[site(k,p+s*v+t*normal(v)),h]
    tag='GATE_TO_STAND_'+stem
    key='F'+label
    a=inside.vertex(key+'A',world(-10.94),'')
    b=inside.vertex(key+'B',world(-6.81),'')
    out=inside.vertex(key+'C',world(-.266),tag)
    inside.line(a,b);inside.line(b,out)
    chairs=[(-13.82,-.72),(-13.82,.72),(-11.76,-.66),(-11.76,.66)]
    if label=='135':chairs[1]=(-13.59,.211)
    if label=='224':chairs[2]=(-11.89,-.285)
    for j,(s,t) in enumerate(chairs):
        seat=inside.vertex(key+'S'+str(j),world(s,t),'GATE_SEAT')
        inside.line(seat,a)
    # Match each individual rotunda including the split L/R stands.
    ref=world(c,0,L2)
    delta=destination-ref[:2]
    from jetway import pair_offset
    from stand_ids import mapping
    expected=pair_offset(int(group[:3])) if len(mapping(group))>1 else 0.
    along=(world(c+1.,0,L2)-ref)[:2]
    assert abs(np.linalg.norm(delta)-expected)<.005 and abs(delta@along)<.005,(label,delta,expected)
    # Stop on the fixed floor just before the turntable. The simulator
    # owns the travelling part and can have a different number of tunnels
    # than the architectural presentation scene.
    final=world(c-1.744,0,L2)+np.r_[delta,0.]
    approach=world(c-2.93,0,L2)+np.r_[delta,0.]
    points=np.array([world(-.266),world(.25),world(1.06,-width*.251),
                  world(split-2.21,-width*.251,L2),world(split,-width*.251,L2),approach,final])
    outside=WalkGraph()
    outside.chain('H'+label+'P',points,tag,'JETWAY_WAITING_SPOT')
    outside.save(directory,'gateToStand_'+stem)
    return points

def assign_bridges(src,airport,S):
    gate=WalkGraph()
    routes={}
    out=src/'Scene/navigation_graph'
    for obj in airport.findall('TaxiwayParking'):
        if obj.get('name')!='GATE':continue
        label=identifier(obj)
        s=S[label]
        obj.set('passengerAccessType','JETWAY')
        obj.set('apronControlIndex','0')
        stem='GATE_'+obj.get('number')+'_'+obj.get('suffix','NONE').removeprefix('GATE_')
        routes[label]=connect_gate(gate,out,label,s['group'],s['pivot'],stem)
    gate.save(out,'gate_GATE')
    return gate,routes

def zone(label):
    # Passenger gate assignment is for the simulation. Do not treat these
    # groups as the airport's actual operating schedule.
    n=int(str(label)[:3])
    if n>=600:return 51
    if n>=294:return 51
    if n>=281:return 48
    if n>=269:return 57
    if n>=261:return 59
    if n>=182:return 25
    if n>=180:return 22
    if 161<=n<180:return 27
    raise ValueError(label)

def bus_points():
    from levels import bus_data,PARKED_SHUTTLES
    return {n:(k,p,v)for k in (-1,1) for n,p,v in bus_data(k)if n in PARKED_SHUTTLES}

def assign_buses(src,airport,S,gate,routes):
    from stand_ids import usage
    from levels import PARKED_SHUTTLES
    out=src/'Scene/navigation_graph'
    a=WalkGraph()
    for n,(k,p,v) in bus_points().items():
        labels=[label for label in S if usage(label)=='remote' and zone(label)==n]
        def place(x,t=0.,z=.025):
            return np.r_[site(k,p+v*x+normal(v)*t),z]
        head=a.vertex('Q'+str(n),place(11.24))
        tail=a.vertex('T'+str(n),place(4.24,0,.047))
        a.line(head,tail)
        for j,(x,t) in enumerate([(13.05,-.86),(13.05,.86),(16.102,-.77),(16.102,.77)]):
            s=a.vertex(f'Q{n}S{j}',place(x,t),'GATE_SEAT')
            a.line(s,head)
        for j,label in enumerate(labels):
            stem='PARKING_'+label+'_NONE'
            tag='GATE_TO_STAND_'+stem
            offset=.724*((j+.5)/len(labels)-.5)
            begin=place(.41,offset,.037)
            node=a.vertex('B'+label+'C',begin,tag)
            a.line(tail,node)
            points=np.array([begin,place(-.726,offset,.0),place(-2.37,1.881+.59*offset,.0)])
            outside=WalkGraph()
            outside.chain('B'+label+'P',points,tag,'BUS_WAITING_SPOT')
            outside.save(out,'gateToStand_'+stem)
            routes[label]=points
    for obj in airport.findall('TaxiwayParking'):
        if obj.get('type')=='VEHICLE' or obj.get('name')=='GATE':continue
        label=identifier(obj)
        if usage(label)=='remote':
            obj.set('passengerAccessType','BUS')
            obj.set('apronControlIndex',str(1+PARKED_SHUTTLES.index(zone(label))))
    a.save(out,'gate_PARKING')
    assert not a.nodes.keys()&gate.nodes.keys()
    gate.nodes.update(a.nodes)
    gate.edges.update(a.edges)

def walk_check():
    from airside import pier_positions,remote_aprons
    root=Element('Airport')
    S={**pier_positions(),**remote_aprons()}
    for n,s in S.items():
        sub(root,'TaxiwayParking',name='GATE'if s['kind']=='gate'else 'PARKING',number=str(s['number']),suffix=s.get('suffix','NONE'))
    out=WORK/'bridge-check'
    gate,routes=assign_bridges(out,root,S)
    assign_buses(out,root,S,gate,routes)
    write_probe(gate,routes)

def write_probe(gate,routes):
    # Keep the geometrical tests separate from the optional public route guides.
    import networkx as nx
    g=nx.Graph(gate.edges.values())
    tests=[]
    for label,points in routes.items():
        snap=next((k for k,(p,tag)in gate.nodes.items() if tag.startswith('GATE_TO_STAND_') and
                  k.startswith(('F'+label+'C','B'+label+'C')) and np.linalg.norm(p-points[0])<.0001),None)
        assert snap,label
        for n in sorted(nx.node_connected_component(g,snap)):
            if gate.nodes[n][1]!='GATE_SEAT':continue
            path=np.array([gate.nodes[i][0]for i in nx.shortest_path(g,n,snap)]+list(points[1:]))
            tests.append(dict(name=label+' '+n,points=np.round(path+[0,0,.41],5).tolist()))
    print('Passenger checks',len(tests),'for',len(routes),'stands')
    (WORK/'passenger_probe.json').write_text(json.dumps(dict(routes=tests)),'utf8')

def bridge_check():
    from airside import pier_positions
    root=Element('Airport')
    S=pier_positions()
    for n,s in S.items():
        sub(root,'TaxiwayParking',name='GATE',number=str(s['number']),suffix=s['suffix'])
    write_probe(*assign_bridges(WORK/'bridge-check',root,S))

def extend_service(airport,curbs,points,slots,start,blank):
    from levels import PARKED_SHUTTLES
    from facility import ASPHALT,fmt,angle,llattrs,T,F
    source=json.loads((ROOT/'assets/service_routes.json').read_text('utf8'))
    # Each shared attachment is snapped to a surveyed spine node. Do not
    # silently attach to another service road if the terminal moves.
    ids={}
    for i,p in enumerate(source['points']):
        if str(i) in source['origin']:
            ix,q=curbs[tuple(source['origin'][str(i)])]
            assert np.linalg.norm(q-p)<.02,(i,p,q)
            ids[i]=ix
        else:
            ids[i]=start
            points.append(Element('TaxiwayPoint',index=str(start),type='NORMAL',orientation='FORWARD',**llattrs(p)))
            start+=1
    def line(a,b,visible=False,spur=False):
        show=T if visible else F
        sub(airport,'TaxiwayPath',type='SERVICESTAND' if spur else 'VEHICLE',surface=ASPHALT,
            centerLine=F,centerLineLighted=F,start=str(a),end=str(b),width=fmt(4.61 if spur else 6.44),
            weightLimit='0',drawSurface=show,drawDetail=show,groundMerging=F,excludeVegetationAround=F,
            excludeVegetationInside=show,name=str(blank),leftEdge='SOLID' if visible else 'NONE',
            rightEdge='SOLID' if visible else 'NONE',leftEdgeLighted=F,rightEdgeLighted=F)
    for i,j,paint in source['roads']:line(ids[i],ids[j],bool(paint))
    for i,row in source['stands']:
        role=row['role']
        attrs={}
        if role in ('PLANE','GATE'):attrs['planeStandName']='PARKING'
        if role=='PLANE':attrs.update(planeStandNumber=row['stand'],planeStandSuffix='NONE')
        slots.append(Element('TaxiwayServiceStand',index=str(start),standRole=role,standType=row['service'],
            apronControlIndex=str(1+PARKED_SHUTTLES.index(row['gate'])),**llattrs(row['point']),
            heading=fmt(angle(row['axis'])),radius=fmt(7. if row['service']=='BUS'else 5.75),**attrs))
        line(ids[i],start,False,True)
        start+=1
    assert start<65535

def lab():
    import facility
    from airside import pier_positions
    path=WORK/'zutf-gate-lab'
    package='tfu-validation-lab'
    src=project(path,pkg=package)
    definition=path/('PackageDefinitions/'+package+'.xml')
    data=ET.parse(definition).getroot()
    groups=data.find('AssetGroups')
    groups.remove(groups.find('AssetGroup'))
    groups.find('AssetGroup/Type').text='Airport'
    xml(data,definition)
    root=Element('FSData',version='9.0')
    a=facility.new_airport(root)
    sub(a,'ApronControl',airlineCodes='ASB1')
    facility.runways(a)
    S=pier_positions()
    for j,n in enumerate(['233','108L','108R']):
        s=S[n]
        sub(a,'TaxiwayParking',index=str(j),type='GATE_MEDIUM',**facility.llattrs(s['xy']),name='GATE',
            radius='19.5',heading=facility.fmt(facility.angle(-s['axis'])),number=str(s['number']),suffix=s['suffix'])
    # Separate bus / steps test, placed only in the lab project.
    for j,kw in enumerate([dict(standType='BUS',standRole='PARKING'),
            dict(standType='BUS',standRole='GATE',planeStandName='PARKING'),
            dict(standType='RAMP',standRole='PLANE',planeStandName='GATE',planeStandNumber='233',planeStandSuffix='NONE')]):
        sub(a,'TaxiwayServiceStand',index=str(3+j),**facility.llattrs([300+j*25.,-217.]),radius='6.',heading='22.',apronControlIndex='0',**kw)
    assign_bridges(src,a,S)
    xml(root,src/'Scene/zutf.xml')
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--check']:walk_check()
    elif sys.argv[1:]==['--bridges']:bridge_check()
    elif sys.argv[1:]==['--lab']:lab()
    else:raise SystemExit('Use --lab or --check')
