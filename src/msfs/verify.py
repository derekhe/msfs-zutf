"""Repeatable package and taxi topology checks. Does not start the simulator."""
from sdk import *
from collections import Counter
from itertools import combinations
import networkx as nx
import sys
sys.path.insert(0,str(ROOT/'src'))
from stand_ids import identifier,span
def check_facility(path):
    a=ET.parse(path).find('Airport')
    assert a.get('ident')=='ZUTF'
    runways=a.findall('Runway')
    assert len(runways)==3
    bynumber={int(e.get('number')):e for e in runways}
    assert set(bynumber)=={1,2,11}
    assert all([float(s.get('ratio'))for s in e.findall('RunwayDeformation')]==[0.,.5,1.] for e in runways)
    assert sum(len(e.findall('RunwayStart'))for e in runways)==5
    assert bynumber[11].get('primaryLanding')=='FALSE' and bynumber[11].get('primaryTakeoff')=='TRUE'
    assert bynumber[11].find('ApproachLights') is None and bynumber[11].find('Vasi') is None
    assert all([k.get('system')for k in bynumber[j].findall('ApproachLights')]==['ALSF2','ALSF1']for j in (1,2))
    assert sum(len(e.findall('Vasi'))for e in runways)==4
    socks=ET.parse(path).findall('SceneryObject/Windsock')
    assert len(socks)==4
    names={n.get('index')for n in a.findall('TaxiName')}
    pts={p.get('index'):p for p in a.findall('TaxiwayPoint')}
    parking={p.get('index'):p for p in a.findall('TaxiwayParking')}
    vehicles={n for n,p in parking.items() if p.get('type')=='VEHICLE'}
    assert len(parking)-len(vehicles)==208 and len(vehicles)==12
    north=[int(p.get('number')) for k,p in parking.items() if k not in vehicles and 500<=int(p.get('number'))<600]
    assert sorted(north)==list(range(500,516)), north
    assert all(float(p.get('radius'))>=span(identifier(p))/2 for n,p in parking.items()if n not in vehicles)
    service={p.get('index'):p for p in a.findall('TaxiwayServiceStand')}
    assert len(service)==213==len(a.findall('TaxiwayServiceStand'))
    assert len(set(pts)|set(parking)|set(service))==len(pts)+len(parking)+len(service)
    stands={(p.get('name'),identifier(p))for p in parking.values()}
    jetways=[(j.get('gateName'),identifier(j,'parkingNumber'))for j in a.findall('Jetway')]
    assert len(jetways)==len(set(jetways))==83
    assert not set(jetways)-stands and len(stands)==len(parking)
    g=nx.Graph();g.add_nodes_from(pts);g.add_nodes_from(parking);g.add_nodes_from(service)
    lines=a.findall('TaxiwayPath')
    for line in lines:
        s,t=line.get('start'),line.get('end')
        assert s!=t and s in g and t in g
        if line.get('type')!='RUNWAY':assert line.get('name') in names
        g.add_edge(s,t)
    assert nx.is_connected(g)
    aircraft=nx.Graph((e.get('start'),e.get('end')) for e in lines if e.get('type') not in ('VEHICLE','SERVICESTAND') and e.get('end') not in vehicles)
    assert nx.is_connected(aircraft) and parking.keys()-vehicles<=set(aircraft)
    road=nx.Graph((e.get('start'),e.get('end')) for e in lines if e.get('type') in ('VEHICLE','SERVICESTAND') or e.get('end') in vehicles)
    assert all(set(c)&set(aircraft) for c in nx.connected_components(road)) and vehicles<=set(road)
    assert all(g.degree[p]==1 for p in parking.keys()|service.keys())
    assert service.keys()<=set(road) and not set(aircraft)&set(service)
    assert set(service)=={e.get('end') for e in lines if e.get('type')=='SERVICESTAND'}
    assert len(a.findall('ApronControl'))==8
    access=Counter(p.get('passengerAccessType') for p in parking.values())
    assert access['JETWAY']==83 and access['BUS']==96
    for p in parking.values():
        if p.get('passengerAccessType')!='BUS':continue
        sector=p.get('apronControlIndex')
        target=p.get('number')
        stops={(s.get('standRole'),s.get('standType')):id for id,s in service.items() if
               s.get('apronControlIndex')==sector and s.get('planeStandNumber',target)==target}
        assert set(stops)=={('GATE','BUS'),('PARKING','BUS'),('PARKING','RAMP'),('PLANE','BUS'),('PLANE','RAMP')}
        gate=stops['GATE','BUS']
        assert all(nx.has_path(road,gate,id) for id in stops.values())
    for r in runways:
        assert any(e.get('type')=='RUNWAY'and e.get('number')==r.get('number') for e in lines)
        assert r.find('Lights') is not None
    holds=[p for p in pts.values()if p.get('type')=='HOLD_SHORT']
    assert len(holds)>0
    def xy(p):
        return np.array([(float(p.get('lon'))-104.442)*96185.,(float(p.get('lat'))-30.314)*110858.])
    clearance=min(np.linalg.norm(xy(p)-xy(q))-float(p.get('radius'))-float(q.get('radius'))for p,q in combinations(parking.values(),2))
    assert clearance>=-.02
    return dict(runways=len(runways),windsocks=len(socks),arrivalLights=4,starts=len(a.findall('Runway/RunwayStart')),com=len(a.findall('Com')),
       parking=len(parking)-len(vehicles),jetways=len(jetways),taxiPaths=aircraft.number_of_edges(),holds=len(holds),taxiSigns=len(a.findall('TaxiwaySign')),
       vehicleBays=len(vehicles),vehicleSegments=road.number_of_edges()-len(service),serviceSpurs=len(service),apronControls=8,busStands=access['BUS'],
       allParkingConnected=True,minStandCircleClearanceM=round(float(clearance),3))
def check_models(source):
    ml=source/'ZUTF_ModelLib'
    placed=ET.parse(source/'Scene/tfu-placement.xml').findall('SceneryObject')
    projected=ET.parse(source/'Scene/zutf-airport.xml').findall('Airport/ProjectedMesh/SceneryObject')
    from georef import local_yaw
    assert all(abs(local_yaw(float(s.get('heading')),float(s.get('lon'))))<1e-6 for s in placed+projected)
    geos={s.find('LibraryObject').get('name')for s in placed+projected}
    from collections import Counter
    from floodlight import layout as mast_layout
    instances=Counter(s.find('LibraryObject').get('name')for s in placed+projected)
    seen=set();refs=set();tri=lights=levels=normal_batches=0
    mast_count=0
    for p in ml.glob('TFU_*/TFU_*.xml'):
        doc=ET.parse(p).getroot()
        guid=doc.get('guid')
        assert guid not in seen and guid in geos, (p,guid)
        seen.add(guid)
        if p.stem=='TFU_FloodMast':
            mast_count=instances[guid]
            assert mast_count==len(mast_layout())
        tiers=doc.findall('LODS/LOD')
        sizes=[float(t.get('minSize')) for t in tiers]
        assert sizes==sorted(set(sizes),reverse=True) and sizes[-1]==0, p
        for j,t in enumerate(tiers):
            file=p.parent/t.get('ModelFile')
            data=json.loads(file.read_text('utf8'));levels+=1
            assert (p.parent/data['buffers'][0]['uri']).stat().st_size==data['buffers'][0]['byteLength']>0
            assert data['meshes'][0]['primitives']
            for tex in data.get('images',[]):
                assert (ml/'texture'/tex['uri']).exists()
                refs.add(tex['uri'])
            if j==0:
                tri+=sum(data['accessors'][pr['indices']]['count']//3 for pr in data['meshes'][0]['primitives'])
                lights+=instances[guid]*sum('ASOBO_macro_light' in n.get('extensions',{}) for n in data['nodes'])
            for pr in data['meshes'][0]['primitives']:
                assert {'POSITION','NORMAL','TEXCOORD_0'} <=set(pr['attributes'])
                count=data['accessors'][pr['attributes']['POSITION']]['count']
                assert 0<count<65536
                material=data['materials'][pr['material']]
                if 'normalTexture' in material:
                    assert 'TANGENT'in pr['attributes']
                    acc=data['accessors'][pr['attributes']['TANGENT']]
                    assert acc['type']=='VEC4' and acc['count']==count
                    assert 'metallicRoughnessTexture' in material['pbrMetallicRoughness']
                    normal_batches+=1
    assert seen==geos
    assert normal_batches>=4 and mast_count>0
    return dict(sceneryObjects=len(placed),projectedMeshes=len(projected),models=len(seen),LODLevels=levels,
                textures=len(refs),normalBatches=normal_batches,remoteLightMasts=mast_count,lights=lights,trianglesHighest=tri)
def check_bridge(source,package):
    from georef import xy, local_yaw
    from articulation import SUBDIR,ID,SIZES
    from airside import pier_positions
    folder=package/SUBDIR
    asset=ET.parse(folder/'model'/(ID+'.xml'))
    assert ('title='+ID).lower() in (folder/'sim.cfg').read_text('utf-8-sig').lower()
    tiers=asset.findall('LODS/LOD')
    assert [float(t.get('MinSize')) for t in tiers]==SIZES
    chains={c.get('Name'):(c.findtext('Start'),c.findtext('End')) for c in asset.findall('IKChain')}
    assert chains=={'IK_MainHandle':('Turntable','HeadPivot'),'IK_SecondaryHandle':('Cabin','CabinSeal'),
                    'IK_WheelsGroundLock':('LegAxis','Pavement')}
    required=set('Foundation FixedPost Turntable Slide1 Slide2 Slide3 HeadPivot Cabin CabinSeal LegAxis RunningGear Pavement'.split())
    count=[]
    for tier in tiers:
        path=folder/'model'/tier.get('ModelFile')
        model=json.loads(path.read_text('utf-8-sig'))
        nodes=model['nodes'];assert set(n['name']for n in nodes)==required
        skeleton=nx.DiGraph()
        for n in nodes:
            for i in n.get('children',[]):skeleton.add_edge(n['name'],nodes[i]['name'])
        assert nx.is_arborescence(skeleton) and all(nx.has_path(skeleton,a,b)for a,b in chains.values())
        for items,d in [('images','texture'),('buffers','model')]:
            for e in model[items]:
                assert e['uri']==Path(e['uri']).name and (folder/d/e['uri']).is_file()
        count.append(sum(f.get('extras',{}).get('ASOBO_primitive',{}).get('PrimitiveCount',model['accessors'][f['indices']]['count']//3)
                         for m in model['meshes']for f in m['primitives']))
    assert count==sorted(set(count),reverse=True)
    known=pier_positions()
    errors=[];angles=[]
    for elem in ET.parse(source/'Scene/zutf-airport.xml').findall('Airport/Jetway'):
        stand=known[identifier(elem,'parkingNumber')]
        sc=elem.find('SceneryObject')
        assert sc.find('SimObject').get('containerTitle')==ID
        lon=float(sc.get('lon'))
        actual=xy(float(sc.get('lat')),lon)
        errors.append(np.linalg.norm(stand['pivot']-actual))
        yaw=local_yaw(float(sc.get('heading')),lon)
        from stand_ids import stowed_axis
        angles.append(np.linalg.norm(stowed_axis(stand)-[math.cos(yaw),math.sin(yaw)]))
    assert len(errors)==len(known)==83 and max(errors)<.001 and max(angles)<.00001
    return dict(name=ID,stands=len(errors),rigNodes=len(required),IKChains=len(chains),triangles=count,
                maxXmlPivotRoundtripMm=round(float(max(errors))*1000,4),maxXmlHeadingErrorDeg=round(math.degrees(max(angles)),6))
def check_displays(source,package):
    from docking import ID,SUBDIR
    from dockmodule import read_stands,OUT
    from georef import xy
    from dock_display import FRONT
    import hashlib,re
    apt=ET.parse(source/'Scene/zutf-airport.xml').find('Airport')
    entries=apt.findall('VDGS')
    wasm=package/apt.find('WasmModule').get('name')
    assert wasm.read_bytes()==(OUT/'TianfuDock.wasm').read_bytes()==(source/'Scene/Wasm/TianfuDock.wasm').read_bytes()
    checks=json.loads((ROOT/'docs/dock_test.json').read_text('utf8'))
    assert checks['moduleSHA256']==hashlib.sha256(wasm.read_bytes()).hexdigest(), 'Test the packaged WASM again'
    assert len(checks['imports'])==6 and checks['checks']==664, 'Incomplete airport WASM tests'
    targets=read_stands(source)
    assert len(entries)==len(targets)==checks['gates']==83 and not checks['errors']
    folder=package/SUBDIR
    cfg=(folder/'sim.cfg').read_text('utf-8-sig')
    names={line.split('=',1)[1].strip()for line in cfg.splitlines()if line.lower().startswith('title=')}
    seen=set()
    mesh_files=set()
    for el in entries:
        k=identifier(el,'parkingNumber')
        title=el.find('SceneryObject/SimObject').get('containerTitle')
        assert title==ID+'_'+k and title in names and k not in seen
        seen.add(k)
        model=folder/('model.G'+k)
        tree=ET.parse(model/(title+'.xml'))
        levels=tree.findall('LODS/LOD')
        assert len(levels)==2
        for t in levels:
            path=model/t.get('ModelFile')
            data=json.loads(path.read_text('utf-8-sig'))
            pieces={p['name']for p in data['nodes']}
            for buf in data['buffers']:
                assert Path(buf['uri']).name==buf['uri'] and (model/buf['uri']).is_file()
            if t!=levels[0]:continue
            controls=tree.findall('Behaviors/Component')
            assert all(x.get('Node')in pieces for x in controls) and len(controls)==49
            selector='(L:TFU_DGS_ID, Number) '+str(targets[k]['id'])+' == '
            for x in controls:assert x.findtext('Visibility/Parameter/Code').startswith(selector)
    assert seen==targets.keys()
    return dict(indicators=len(entries),LEDGroups=len(controls),moduleSHA256=hashlib.sha256(wasm.read_bytes()).hexdigest(),
                syntheticWasmChecks=checks['checks'])
def check_files(package):
    manifest=json.loads((package/'manifest.json').read_text('utf-8-sig'))
    assert manifest['builder']=='Microsoft Flight Simulator 2024'
    layout=json.loads((package/'layout.json').read_text('utf-8-sig'))['content']
    total=0
    for e in layout:
        f=(package/e['path']).resolve()
        assert f.is_relative_to(package.resolve()) and f.stat().st_size==e['size']>0,e
        total+=e['size']
    assert int(manifest['total_package_size'])==total
    assert manifest['package_version']==ET.parse(PROJECT/'PackageDefinitions'/(BASE+'.xml')).getroot().get('Version')
    assert (package/'scenery/tianfu/zutf/ZUTF_ModelLib.BGL').stat().st_size>20000000
    assert (package/'scenery/tianfu/zutf/zutf-airport.bgl').stat().st_size>200000
    assert (package/'scenery/tianfu/zutf/tfu-placement.bgl').stat().st_size>2000
    assert len(list(package.rglob('*.ktx2')))>=10
    return dict(package=package.name,version=manifest['package_version'],layoutEntries=len(layout),bytes=total)
def check_model_paths(source,package):
    """Scan model resources independent of the SDK console warning grouping."""
    import urllib.parse
    counts=Counter()
    for stage,folder in [('source',source),('compiled',package)]:
        for model in folder.rglob('*.gltf'):
            counts[stage+'Models']+=1
            data=json.loads(model.read_text('utf-8-sig'))
            for group in ('images','buffers'):
                for entry in data.get(group,[]):
                    if 'uri' not in entry:
                        assert 'bufferView' in entry
                        continue
                    path=urllib.parse.unquote(entry['uri'])
                    assert path and path not in ('.','..') and not any(x in path for x in (':','/','\\')), (model,path)
                    counts[stage+'Uris']+=1
                    if group=='buffers':
                        assert (model.parent/path).is_file(),(model,path)
        assert counts[stage+'Models'] and counts[stage+'Uris']
    return dict(**counts,absoluteOrEscapingPaths=0)

def check_boarding(source,package):
    import configparser
    import hashlib
    before=source/'Scene/navigation_graph'
    after=package/'scenery/tianfu/zutf/navigation_graph'
    def files(folder):
        return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in folder.glob('*.cfg')}
    assert files(before)==files(after) and len(files(after))==181
    airport=ET.parse(source/'Scene/zutf-airport.xml').find('Airport')
    expected={p.get('name')+'_'+p.get('number')+'_'+p.get('suffix','NONE').removeprefix('GATE_'):
              p.get('passengerAccessType')+'_WAITING_SPOT' for p in airport.findall('TaxiwayParking') if p.get('passengerAccessType')}
    assert len(expected)==179
    targets={}
    nn=ne=0
    def read(stem):
        nonlocal nn,ne
        f=after/('navigation_graph_ZUTF_'+stem+'.cfg')
        cfg=configparser.ConfigParser(interpolation=None)
        cfg.read(f,encoding='utf-8-sig')
        graph=cfg['MainGraph.0']
        assert graph['coordinate_system']=='world'
        g=nx.Graph()
        for i,n in enumerate(map(str.strip,graph['nodes'].split(','))):
            node=cfg['Node.'+str(i)]
            assert node['name']==n and n not in g
            point=[float(x) for x in node['pos'].split(',')]
            assert len(point)==3 and 30<point[0]<31 and 104<point[1]<105 and 440.9<point[2]<452.
            g.add_node(n,point=point,tag=node.get('tag',''))
        for i,n in enumerate(map(str.strip,graph['edges'].split(','))):
            edge=cfg['Edge.'+str(i)]
            assert edge['name']==n
            s,t=edge['nodeStart'],edge['nodeEnd']
            assert s!=t and s in g and t in g and not g.has_edge(s,t)
            g.add_edge(s,t)
        assert nx.is_forest(g)
        nn+=len(g);ne+=g.number_of_edges()
        return g
    seats=0
    for kind in ('GATE','PARKING'):
        g=read('gate_'+kind)
        for component in nx.connected_components(g):
            count=sum(g.nodes[n]['tag']=='GATE_SEAT' for n in component)
            assert count==4
            seats+=count
            for n in component:
                node=g.nodes[n]
                if not node['tag'].startswith('GATE_TO_STAND_'):continue
                stem=node['tag'].removeprefix('GATE_TO_STAND_')
                assert stem.startswith(kind+'_') and stem not in targets
                targets[stem]=node['point']
    assert set(targets)==set(expected)
    for stem,terminal in targets.items():
        g=read('gateToStand_'+stem)
        assert nx.is_connected(g) and sum(g.degree[n]==1 for n in g)==2
        a,b=[g.nodes[n] for n in g if g.degree[n]==1]
        assert a['tag']=='GATE_TO_STAND_'+stem and b['tag']==expected[stem] and a['point']==terminal
    return dict(graphs=181,spawnNodes=seats,nodes=nn,edges=ne,gateLinks=len(targets),
                walkVariants=4*len(targets),sameAsSource=True)

def all_checks():
    source=PROJECT/'PackageSources'
    airport=check_facility(source/'Scene/zutf-airport.xml')
    models=check_models(source)
    files=check_files(PROJECT/'Packages'/BASE)
    bridge=check_bridge(source,PROJECT/'Packages'/BASE)
    indicators=check_displays(source,PROJECT/'Packages'/BASE)
    report={'airport':airport,'art':models,'bridge':bridge,'docking':indicators,'build':files}
    report['resourcePaths']=check_model_paths(source,PROJECT/'Packages'/BASE)
    report['boarding']=check_boarding(source,PROJECT/'Packages'/BASE)
    results=list((PROJECT/'_PackageInt').rglob('_RPTErrors.xml'))
    assert results and all(len(ET.parse(f).getroot())==0 for f in results)
    report['sdkReportedErrors']=0
    (ROOT/'docs/msfs_validation.json').write_text(json.dumps(report,indent=2),'utf8')
    print(json.dumps(report))
if __name__=='__main__':all_checks()
