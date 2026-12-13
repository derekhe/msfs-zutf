"""Read-only SimConnect checks on the installed parking and taxi network.
Reported displacements compare two tangent frames, not surveyed airport errors.
"""
from live_check import *
sys.path.insert(0,str(ROOT/'src'))
from stand_ids import identifier
from georef import xy,ca,sa
import statistics
def query_network(h):
    requests={71:('N_TAXI_PARKINGS','TAXI_PARKING','NAME NUMBER SUFFIX BIAS_X BIAS_Z','iiiff'),
              72:('N_TAXI_POINTS','TAXI_POINT','TYPE BIAS_X BIAS_Z','iff'),
              73:('N_TAXI_PATHS','TAXI_PATH','TYPE START END NAME_INDEX','iiii')}
    result={j:{} for j in requests}
    for j,(count,kind,fields,fmt) in requests.items():
        request(h,['OPEN AIRPORT',count,'OPEN '+kind,*fields.split(),'CLOSE '+kind,'CLOSE AIRPORT'],j)
    done=set();errors=[]
    for t,b in messages(h,36):
        if t==1:errors.append(struct.unpack_from('<III',b,12))
        if t==28:
            rid,uid,parent,kind,islist,num,n=struct.unpack_from('<7I',b,12)
            if rid in result and islist:
                result[rid][num]=struct.unpack_from('<'+requests[rid][3],b,40)
        if t==29:
            done.add(struct.unpack_from('<I',b,12)[0])
            if len(done)==3:break
    print('Received',[(k,len(v)) for k,v in result.items()],'exceptions',errors[:4],flush=True)
    if len(done)!=3 or errors or not all(result.values()):return
    (ROOT/'work/ground_readback.json').write_text(json.dumps(result,separators=(',',':')),'utf8')
    return result

def connectivity(data,edges,idx):
    """Air and vehicle paths may share vertices. Never let one masquerade as the other."""
    import networkx as nx
    from collections import Counter
    taxi,roads=nx.Graph(),nx.Graph()
    runway=set()
    aircraft,vehicles,services=[],[],[]
    coords={k:v[1:] for k,v in data[72].items()}
    for t,a,b,name in data[73].values():
        if t==3:
            (vehicles if data[71][b][1]>=800 else aircraft).append(a)
        elif t==10:
            services.append(a)
        elif t in (1,2,4,6):
            (roads if t==6 else taxi).add_edge(a,b,distance=math.dist(coords[a],coords[b]))
            if t==2:runway.update((a,b))
        else:raise ValueError(f'Unexpected link type {t}')
    def audit(g,road):
        splits=Counter()
        counts=Counter(direct=0,split=0,merged=0,disconnected=0)
        worst=0.
        for e in edges:
            kind=e.get('type')
            if kind in ('PARKING','SERVICESTAND') or (kind=='VEHICLE')!=road:continue
            a,b=[idx[int(e.get(k))] for k in ('start','end')]
            if a==b and a in g:counts['merged']+=1
            elif g.has_edge(a,b):counts['direct']+=1
            else:
                try:distance,path=nx.single_source_dijkstra(g,a,b,weight='distance')
                except (nx.NetworkXNoPath,nx.NodeNotFound):
                    counts['disconnected']+=1
                    continue
                counts['split']+=1
                splits[len(path)-1]+=1
                worst=max(worst,distance-math.dist(coords[a],coords[b]))
        return dict(links=sum(counts.values()),**counts,segmentsPerSplit=dict(sorted(splits.items())),maxExtraLengthM=round(worst,4))
    main=nx.node_connected_component(taxi,next(iter(runway)))
    others=[c for c in nx.connected_components(taxi) if not c & runway]
    vehicleAreas=[dict(nodes=len(c),vehicleStarts=sum(a in c for a in vehicles),
                       serviceLinks=sum(a in c for a in services))
                  for c in sorted(nx.connected_components(roads),key=len,reverse=True)]
    holds={i for i,v in data[72].items()if v[0]==2}
    result=dict(aircraftNetwork=audit(taxi,False),vehicleNetwork=audit(roads,True),
                runwayNetworkNodes=len(main),runwayNodes=len(runway),runwayNodesConnected=len(main&runway),
                parkingLinks=len(aircraft),parkingLinksReachingRunways=sum(a in main for a in aircraft),
                holdPoints=len(holds),holdPointsReachingRunways=len(main&holds),
                otherTaxiComponents=len(others),otherTaxiNodes=sum(map(len,others)),
                otherTaxiNodesAlsoOnVehicleNetwork=sum(len(c&set(roads)) for c in others),
                vehicleAreas=vehicleAreas,serviceLinks=len(services),
                serviceLinksReachingVehicleStarts=sum(c['serviceLinks'] for c in vehicleAreas if c['vehicleStarts']),
                method='Undirected SimConnect paths. Aircraft and service vehicles tested separately. Split counts mean alternative local chains, not necessarily one-to-one simulator edits. No ATC, AI or pushback behavior inferred.')
    result['passed']=bool(len(main&holds)==len(holds)==36 and len(aircraft)==208 and
        all(a in main for a in aircraft) and runway<=main and
        sum(c['vehicleStarts'] for c in vehicleAreas)==len(vehicles)==12 and
        result['serviceLinksReachingVehicleStarts']==len(services)==213 and
        all(not result[k]['disconnected'] for k in ('aircraftNetwork','vehicleNetwork')))
    return result

def analyse(data):
    ap=ET.parse(ROOT/'MSFS2024/PackageSources/Scene/zutf-airport.xml').find('Airport')
    def loc(e):return xy(float(e.get('lat')),float(e.get('lon')))
    arp=json.loads((ROOT/'work/live_ref.json').read_text('utf8'))
    zero=loc(arp)
    def position(e):
        x,y=loc(e);x-=zero[0];y-=zero[1]
        return x*ca+y*sa,y*ca-x*sa
    def key(n,s):return str(n)+(chr(s-12+65) if 12<=s<=37 else '')
    led={identifier(t):position(t)for t in ap.findall('TaxiwayParking')}
    pts=[position(t) for t in ap.findall('TaxiwayPoint')]
    diff={key(n,s):math.dist((x,y),led[key(n,s)]) for typ,n,s,x,y in data[71].values() if key(n,s)in led}
    def stats(arr):
        return {k:round(z,4)for k,z in dict(median=statistics.median(arr),max=max(arr)).items()}if arr else {}
    from scipy.spatial import cKDTree
    ids=list(data[72])
    array=[data[72][i][1:]for i in ids]
    pos,idx=cKDTree(array).query(pts)
    idx={int(t.get('index')):ids[j] for t,j in zip(ap.findall('TaxiwayPoint'),idx)}
    pos=pos.tolist()
    edges=ap.findall('TaxiwayPath')
    pairs={tuple(sorted(v[1:3]))for v in data[73].values()if v[0] not in (3,10)}
    reference=[tuple(sorted((int(idx[int(e.get('start'))]),int(idx[int(e.get('end'))])))) for e in edges if e.get('type')not in ('PARKING','SERVICESTAND')]
    counts=sum(e in pairs for e in reference)
    output=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),airport='ZUTF',
       parkingIdsCompared=len(diff),parkingDisplacementM=stats(list(diff.values())),parking233M=round(diff.get('233',-1),4),
       resolvedARP=arp,matchedSourcePoints=len(pos),nearestDisplacementM=stats(pos),loadedPaths=len(data[73]),referenceLinks=len(reference),directLinks=counts,
       note='Raw SDK BIAS_X/Z relative to the airport reference point returned by SimConnect. Taxi points matched by location, network pairs compared without parking and service endpoints.')
    output['distinctMatchedNodes']=len(set(idx.values()))
    output['network']=connectivity(data,edges,idx)
    output['captureUTC']=datetime.datetime.fromtimestamp((ROOT/'work/ground_readback.json').stat().st_mtime,datetime.timezone.utc).isoformat(timespec='seconds')
    print(output['network'])
    (ROOT/'docs/ground_readback.json').write_text(json.dumps(output,indent=2),'utf8')
    if not output['network']['passed'] or len(diff)!=len(led):sys.exit(1)
if __name__=='__main__':
    if '--saved' in sys.argv:
        data={int(k):{int(i):p for i,p in v.items()}for k,v in json.loads((ROOT/'work/ground_readback.json').read_text('utf8')).items()}
    else:
        h=connect(10)
        try:data=query_network(h)
        finally:close(h)
    if data:analyse(data)
    else:sys.exit(2)
