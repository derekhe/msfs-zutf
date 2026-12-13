"""Airport XML and MSFS 2024 scenery definitions, for entertainment use only.
The installed simulator/navdata provider continues to supply instrument procedures.
"""
from sdk import *
from airside import build_network,P,W,N,angle,unit,normal,turn
from shapely import Point,Polygon,LineString,MultiPoint,STRtree
from collections import defaultdict,Counter
import shapely as sh
import networkx as nx
import csv,stand_ids
T='TRUE';F='FALSE'
meta=json.loads((ROOT/'assets/field.json').read_text('utf8'))
ELE=meta['elevation_m']
PAVEMENT='{B008C78F-E00D-4776-9AFB-3842E7C0D02F}'
ASPHALT='{85D02B2B-08A1-452E-AB07-6D5AE7F52884}'
def fmt(x):return f'{x:.6f}'
def llattrs(p):
    lat,lon=ll(*p[:2])
    return dict(lat=f'{lat:.11f}',lon=f'{lon:.11f}')
def new_airport(scene):
    # ARP is on 02/20, several km from the passenger complex.
    a=sub(scene,'Airport',region='Asia',country='China',state='Sichuan',city='Chengdu',
        name='Chengdu Tianfu Intl',ident='ZUTF',lat='30.29000000',lon='104.44333333',
        alt=fmt(ELE),magvar='2.000000',trafficScalar='1.000000',airportTestRadius='7100.00',
        applyFlatten=F,isOnTIN=F,tinColorCorrection=T,starAirport=T)
    remove='ApronLights Aprons Frequencies Runways Starts Taxiways Jetways PaintedElements TaxiwaySigns'.split()
    keep='Approaches Helipads VectorPlacement BoundaryFences ControlTowers Departures Arrivals LightSupports ILSs TerminalWaypoints TerminalNDBs'.split()
    sub(a,'DeleteAirport',**{'deleteAll'+n:(T if n in remove else F)for n in remove+keep})
    for category,channels in meta['communication_mhz'].items():
        for mhz in channels:
            alias={'APRON':'TIANFU APRON','APPROACH':'CHENGDU'}.get(category,'TIANFU')
            sub(a,'Com',frequency=fmt(float(mhz)),type=('GROUND' if category=='APRON' else category),name=alias)
    return a
def runway_axes():
    for ref,ii in W['runway']:
        a,b=P[ii[0]],P[ii[-1]]
        if ref[0]=='0' and a[1]>b[1]:a,b=b,a
        if ref=='11' and a[0]>b[0]:a,b=b,a
        yield ref,a,b,unit(b-a)
def runways(ap):
    for label,a,b,axis in runway_axes():
        length,width=meta['runways'][label]
        ends=label.split('/')
        head=angle(axis)
        mid=(b+a)*.5
        # Place the extended thresholds about the OSM surveyed middle.
        regular=T if len(ends)==2 else F
        profile=meta['visual_profiles'][label]
        elev=profile['profile_m']
        avg=elev[1]
        arrivals={k:(kind,bias,wind)for k,kind,bias,wind in profile['arrival_ends']}
        e=sub(ap,'Runway',**llattrs(mid),alt=fmt(avg),heading=fmt(head),length=fmt(length),width=fmt(width),patternAltitude='304.800000',
              surface=PAVEMENT,transparent=F,number=str(int(ends[0])),designator='NONE',
              primaryLanding=T if ends[0] in arrivals else F,primaryTakeoff=T,primaryPattern='LEFT',secondaryLanding=regular,secondaryTakeoff=regular,
              secondaryPattern='LEFT',primaryMarkingBias='0.000',secondaryMarkingBias='0.000',groundMerging=F,excludeVegetationAround=T)
        for i in (0,1,2):
            sub(e,'RunwayDeformation',alt=fmt(elev[i]),ratio=fmt(.5*i),controlPointBefore='0',controlPointAfter='0')
        sub(e,'Coloration',red='171',green='171',blue='168',alpha='255',override=T)
        sub(e,'Markings',edges=T,threshold=regular,alternateThreshold=F,fixedDistance=regular,alternateFixedDistance=F,
            touchdown=regular,alternateTouchdown=F,dashes=T,ident=T,leadingZeroIdent=T,precision=regular,alternatePrecision=F,
            edgePavement=T,singleEnd=T if regular==F else F,primaryClosed=F,secondaryClosed=F,
            primaryStol=F,secondaryStol=F,noThresholdEndArrows=F)
        sub(e,'Lights',center='HIGH',edge='HIGH')
        for side,which in enumerate(ends):
            sign=1 if side==0 else -1
            tag='PRIMARY' if side==0 else 'SECONDARY'
            if which in arrivals:
                system,bias,wind=arrivals[which]
                sub(e,'ApproachLights',end=tag,system=system,strobes='15',
                    endLights=T,touchdown=T if system=='ALSF2' else F,snapToGround=T,reil=F,offset='30.0000',spacing='30.0000',slope='0.0000')
                sub(e,'Vasi',end=tag,side='LEFT',type='PAPI4',biasX=fmt(width*.5+14.5),biasZ=fmt(length*.5-bias),
                    spacing='9.00000',pitch='3.00000')
            sub(e,'RunwayStart',end=tag,**llattrs(mid-sign*axis*(length*.5-46.)),alt=fmt(elev[side*2]),heading=fmt((head+180.*side)%360.))
        # The SDK requires all lighting groups before all starts, including
        # when there are two runway ends.
        order=['RunwayDeformation','Coloration','Markings','Lights','ApproachLights','Vasi','RunwayStart']
        e[:]=sorted(e,key=lambda c:order.index(c.tag))
def windsocks(root):
    for ref,a,b,axis in runway_axes():
        length=meta['runways'][ref][0]
        for j,(_,_,_,wind) in enumerate(meta['visual_profiles'][ref]['arrival_ends']):
            v=axis*(1.-2*j)
            loc=.5*(a+b)-(length*.5-wind)*v+normal(v)*107.
            obj=sub(root,'SceneryObject',**llattrs(loc),alt='0.0',pitch='0.0',bank='0.0',heading='0.0',
                imageComplexity='VERY_SPARSE',altitudeIsAgl=T,snapToGround=T,snapToNormal=F)
            sub(obj,'Windsock',poleHeight='6.0',sockLength='3.6',lighted=T,containerTitle='Windsock')
def split_edge(g,u,v,p,n):
    d=g.edges[u,v].copy()
    g.add_node(n,xy=p)
    g.remove_edge(u,v)
    for i in (u,v):
        g.add_edge(i,n,**dict(d,length=float(np.linalg.norm(g.nodes[i]['xy']-p))))
def add_holds(g):
    # Where a centreline crosses the offset line beside the runway, split it at
    # a mapped holding point if present. Else insert a simulation hold node.
    holds={};run_nodes=set(i for _,ix in W['runway']for i in ix)
    n=max(g)+1
    for ref,a,b,v in runway_axes():
        hold_dist=106. if ref=='01/19' else 92.
        norm=normal(v)
        length=np.linalg.norm(b-a)
        for u,w,d in list(g.edges(data=True)):
            if d['kind']=='runway':continue
            p,q=g.nodes[u]['xy'],g.nodes[w]['xy']
            s,t=(p-a)@norm,(q-a)@norm
            if max(abs(s),abs(t))<hold_dist or min(abs(s),abs(t))>=hold_dist:continue
            if abs(t)<abs(s):u,w=w,u;p,q=q,p;s,t=t,s
            if abs((q-p)@norm)<.195*d['length']:continue
            f=(np.sign(t)*hold_dist-s)/(t-s)
            x=p+f*(q-p)
            if not -60.<(x-a)@v<length+60:continue
            if np.linalg.norm(x-p)<3. or (u in N['holding_position'] and np.linalg.norm(x-p)<18):idx=u
            elif np.linalg.norm(x-q)<3. or (w in N['holding_position'] and np.linalg.norm(x-q)<18):idx=w
            else:
                idx=n;n+=1;split_edge(g,u,w,x,idx)
            if idx not in run_nodes:holds[idx]=(ref,unit(q-p),d['name'])
    return holds
def untitled(g):
    # Author a name for each short transition curve by following the most
    # nearly collinear named continuation. Avoid labelling the lead-ins.
    changes={}
    for u,v,d in g.edges(data=True):
        if d['name'] or d['kind']!='taxiway':continue
        box=[]
        for p,q in ((u,v),(v,u)):
            a,b=g.nodes[p]['xy'],g.nodes[q]['xy']
            for w,attr in g[p].items():
                if w==q or not attr['name'] or attr['kind']!='taxiway':continue
                score=np.dot(unit(a-b),unit(g.nodes[w]['xy']-a))
                if score>.52:box.append((score,attr['name']))
        if box:changes[u,v]=max(box)[1]
    for (u,v),name in changes.items():g.edges[u,v]['name']=name
    return len(changes)
def cway(e):
    if e['name'] in ('A','B','D','E','K','M','T1','T2','T3','T4','T5'):return 25.
    if e['name'].startswith(('A','B','D','E','K')):return 24.
    return 23.
def diagram(ap,g,S,holds):
    coords=nx.get_node_attributes(g,'xy')
    ids={i:j for j,i in enumerate(sorted(g))}
    nextindex=len(ids)
    names={name:i for i,name in enumerate(sorted({''}|{d['name']for u,v,d in g.edges(data=True)if d['kind']=='taxiway'}))}
    for i,j in ids.items():
        sub(ap,'TaxiwayPoint',index=str(j),type='HOLD_SHORT' if i in holds else 'NORMAL',orientation='FORWARD',**llattrs(coords[i]))
    for n,s in S.items():
        s['bend']=nextindex;nextindex+=1
        sub(ap,'TaxiwayPoint',index=str(s['bend']),type='NORMAL',orientation='FORWARD',**llattrs(s['lead'][1]))
    for n,s in S.items():
        r=s['radius']
        typ={'gate':'GATE_HEAVY' if r>=30 else 'GATE_MEDIUM' if r>=18.25 else 'GATE_SMALL',
             'ramp':'RAMP_GA_LARGE','cargo':'RAMP_CARGO'}[s['kind']]
        name='GATE' if s['kind']=='gate' else 'PARKING'
        s['idx']=nextindex;nextindex+=1
        h=angle(-s['axis'])
        sub(ap,'TaxiwayParking',index=str(s['idx']),type=typ,**llattrs(s['xy']),heading=fmt(h),radius=fmt(r),
            name=name,number=str(s['number']),suffix=s.get('suffix','NONE'),displayName=f'{name} {n}',pushBack='BOTH',
            numberMarking=F,numberBiasX='0.0',numberBiasZ=fmt(r+.5),numberHeading=fmt(h),
            has3DMesh=F,drawDirt=T,teeOffset1='9.8',teeOffset2='14.2',teeOffset3='18.45')
    for n,id in names.items():sub(ap,'TaxiName',index=str(id),name=n)
    for u,v,d in g.edges(data=True):
        r=d['kind']=='runway'
        if v in holds or u in holds:
            if v in holds:u,v=v,u
            if (coords[v]-coords[u])@holds[u][1]>0:u,v=v,u
        name=d['name']
        wide=meta['runways'][name][1] if r else cway(d)
        info=dict(number=str(int(name[:2])),designator='NONE') if r else dict(name=str(names[name]))
        attrs={} if r else dict(centerLineLighted=T,leftEdgeLighted=T,rightEdgeLighted=T,
                               leftEdge='SOLID',rightEdge='SOLID',enhanced=T if u in holds or v in holds else F)
        sub(ap,'TaxiwayPath',type='RUNWAY' if r else 'TAXI',surface=PAVEMENT,centerLine=F if r else T,
            start=str(ids[u]),end=str(ids[v]),width=fmt(wide),weightLimit='0',drawSurface=F if r else T,
            drawDetail=F if r else T,groundMerging=F,excludeVegetationAround=T,excludeVegetationInside=T,**info,**attrs)
    for n,s in S.items():
        for k,i,j in [('PATH',ids[s['join']],s['bend']),('PARKING',s['bend'],s['idx'])]:
            sub(ap,'TaxiwayPath',type=k,surface=PAVEMENT,centerLine=T,centerLineLighted=F,start=str(i),end=str(j),
                width='18.0',name=str(names['']),weightLimit='0',drawSurface=F,drawDetail=T,
                groundMerging=F,excludeVegetationAround=F,excludeVegetationInside=T)
    vehicle_routes(ap,g,S,ids,nextindex,names[''])
    return ids
def vehicle_routes(ap,g,stands,ids,start,blank):
    from service_lanes import WIDTH,route_graph,report
    lanes=route_graph(g,stands)
    report(g,stands,lanes)
    points=[];slots=[];curb_indices={}
    def road(a,b,width=WIDTH,parking=False):
        sub(ap,'TaxiwayPath',type='PARKING' if parking else 'VEHICLE',surface=ASPHALT,
            centerLine=F,centerLineLighted=F,start=str(a),end=str(b),width=fmt(width),
            weightLimit='0',drawSurface=T,drawDetail=T,groundMerging=F,excludeVegetationAround=T,excludeVegetationInside=T,
            name=str(blank),leftEdge='SOLID',rightEdge='SOLID',leftEdgeLighted=F,rightEdgeLighted=F)
    for k,p,joins,bays in lanes:
        for i,q in enumerate(p):
            curb_indices[k,i]=(start+i,q)
            points.append(Element('TaxiwayPoint',index=str(start+i),type='NORMAL',orientation='FORWARD',**llattrs(q)))
            if i:road(start+i-1,start+i)
        for i,j in joins:road(start+i,ids[j],7.4)
        for n,(i,bay)in enumerate(bays):
            j=start+len(p)+n
            number=str((800 if k<0 else 900)+n+1)
            slots.append(Element('TaxiwayParking',**llattrs(bay),name='PARKING',type='VEHICLE',
                heading=fmt(angle(p[i]-bay)),radius='4.1000',index=str(j),suffix='NONE',number=number,
                displayName='GSE '+number,numberMarking=F,has3DMesh=F,drawDirt=F,numberBiasX='0',
                numberBiasZ='0',numberHeading='0'))
            road(start+i,j,8.2,True)
        start+=len(p)+len(bays)
    from passengers import extend_service
    extend_service(ap,curb_indices,points,slots,start,blank)
    i=list(ap).index(ap.find('TaxiwayParking'))
    ap[i:i]=points
    j=list(ap).index(ap.find('TaxiName'))
    ap[j:j]=slots
def bridges(ap,S,model='ASO_Jetway'):
    for n,s in S.items():
        if s['kind']!='gate':continue
        obj=sub(ap,'Jetway',gateName='GATE',parkingNumber=str(s['number']),suffix=s['suffix'])
        # MSFS owns the moving jetway. The fixed building-side segment is
        # authored as part of the matching terminal model, ending at this pivot.
        # The authoring arm extends on glTF X. The MSFS object heading is along +Z,
        # with the arm facing 90 degrees to its left.
        from stand_ids import stowed_axis
        hdg=(angle(stowed_axis(s))+90.)%360. if model!='ASO_Jetway' else (angle(s['axis'])+72.)%360.
        so=sub(obj,'SceneryObject',**pos(*s['pivot'],hdg=hdg))
        sub(so,'SimObject',containerTitle=model,scale='1.000000')
def apron(ap,poly,i,mat=PAVEMENT,priority=1,base=169):
    if poly.is_empty or poly.area<12.:return
    a=sub(ap,'Apron',surface=mat,drawSurface=T,drawDetail=T,localUV=F,stretchUV=F,flipUV=F,priority=str(priority),tiling='15.0',
          heading='22.0500',falloff='-1.0',opacity='255',groundMerging=F,excludeVegetationAround=T,excludeVegetationInside=T,isRectangle=F)
    sub(a,'Coloration',red=str(base),green=str(base-1),blue=str(base-4),alpha='255',override=T)
    for pt in np.asarray(sh.orient_polygons(poly,exterior_cw=True).exterior.coords)[:-1]:sub(a,'Vertex',**llattrs(pt))
def aprons(ap,S):
    # Preserve non-paved islands; split concave regions with holes before SDK export.
    sections=[]
    for n,(name,ids) in enumerate(W['apron']):
        poly=sh.make_valid(Polygon(P[ids]))
        sections.extend([f for f in sh.get_parts(poly) if f.geom_type=='Polygon'])
    pads=[]
    # A contiguous slab between the marked stands of each remote row. Keep the
    # grass in the spaces between rows, especially the strips along V2 and V4.
    remote_pads={}
    for n,s in S.items():
        v=s['axis'];q=s['xy'];r=s['radius']
        path=LineString([q-v*(r+2),*s['lead']])
        pad=path.buffer(r+2.5,cap_style=2,join_style=3)
        pads.append(pad)
        if s['kind']!='gate':remote_pads[int(n)]=pad
    for i,j in [(161,165),(166,167),(168,174),(175,179),(180,181),(182,185),(186,188),
                (261,265),(266,268),(269,275),(276,280),(281,282),(283,286),(287,288),(289,293),(294,296),
                (501,503),(504,512),(513,515),(601,604),(605,607),(608,612),(613,617),(618,622),
                (623,627),(628,634),(635,644)]:
        pieces=[remote_pads[q]for q in range(i,j+1)if q in remote_pads]
        if pieces:pads.append(sh.union_all(pieces).convex_hull)
    from ramp_roads import pads as vehicle_pads
    pads.extend(vehicle_pads(S))
    from service_lanes import curb,site
    for k in [-1,1]:
        pads.append(LineString(site(k,curb())).buffer(17.61,quad_segs=5))
    allpoly=sh.union_all(sections+pads).simplify(.45,preserve_topology=True)
    node=sub(ap,'Aprons')
    def emit(p,depth=0):
        if p.geom_type!='Polygon':return
        if (len(p.exterior.coords)>100 or len(p.interiors)) and depth<12:
            x,y,z,w=p.bounds
            if z-x>=w-y:cut=[sh.box(x-2,y-2,(x+z)/2,w+2),sh.box((x+z)/2,y-2,z+2,w+2)]
            else:cut=[sh.box(x-2,y-2,z+2,(y+w)/2),sh.box(x-2,(y+w)/2,z+2,w+2)]
            for mask in cut:
                for part in sh.get_parts(p.intersection(mask)):emit(part,depth+1)
        else:apron(node,p,len(node))
    for f in sh.get_parts(allpoly):emit(f)
    return allpoly
def signposts(g,stands,holds):
    # Work with the inbound aircraft's basis, not the outbound leg.
    xy=nx.get_node_attributes(g,'xy')
    exclusions=[Point(s['xy']).buffer(s['radius']+4.2) for s in stands.values()]
    for u,w,d in g.edges(data=True):
        line=LineString([xy[u],xy[w]])
        width=meta['runways'][d['name']][1]/2+6 if d['kind']=='runway' else cway(d)/2+4.35
        exclusions.append(line.buffer(width,quad_segs=3))
    exclusions.extend(LineString(s['lead']).buffer(17.) for s in stands.values())
    # Keep both ends of each sign away from ramp-vehicle lanes and bus stops.
    vehicles=json.loads((ROOT/'assets/service_routes.json').read_text('utf8'))
    points=np.asarray(vehicles['points'])
    exclusions.extend(LineString(points[[a,b]]).buffer(8.05,quad_segs=3)for a,b,_ in vehicles['roads'])
    exclusions.extend(LineString([points[a],obj['point']]).buffer(9.35,quad_segs=4)for a,obj in vehicles['stands'])
    from floodlight import layout as masts
    exclusions.extend(Point(q).buffer(7.05) for q in masts())
    from service_lanes import infill
    exclusions.extend(Point(x['at']).buffer(7.05)for x in infill().values())
    tree=STRtree(exclusions)
    accepted=[]
    def clear(p):
        return not len(tree.query(Point(p),predicate='intersects')) and all(np.linalg.norm(p-r)>24. for r in accepted)
    for node,(ref,v,name) in holds.items():
        label=('l['+name+']' if name else '')+'r['+ref.replace('/','-')+']'
        for side in [-1,1]:
            for offset in [20.9,23.5,26.3]:
                q=xy[node]+normal(v)*offset*side+v*3.2
                if not clear(q):continue
                accepted.append(q)
                yield q,v,label,3
                break
    def direction(node,p):
        q=p;prev=node
        for _ in range(12):
            if np.linalg.norm(xy[q]-xy[node])>31. or g.degree[q]!=2:break
            prev,q=q,next(j for j in g[q]if j!=prev)
        return unit(xy[q]-xy[node])
    used=[]
    for node in g:
        d=g[node]
        if len(d)<3 or node in holds or any(m['kind']=='runway'for m in d.values()):continue
        if len({m['name']for m in d.values()if m['name']})<2:continue
        for j,m in d.items():
            name=m['name']
            if not name:continue
            v=direction(node,j)
            if any(v@last>.86 and np.linalg.norm(xy[node]-pos)<85 for pos,last in used):continue
            exits=set()
            for w,branch in d.items():
                out=branch['name']
                if w==j or not out or out==name:continue
                e=direction(node,w)
                delta=turn(angle(e)-angle(-v))
                arrow=['^',"'",'>',chr(92),'v','/','<',chr(96)][int(round(delta/45.))%8]
                exits.add((round(delta),out,arrow))
            parts=[];right=[]
            for delta,out,arrow in sorted(exits):
                (parts if delta<0 else right).append('d['+((arrow+out)if delta<0 else(out+arrow))+']')
            if not parts+right:continue
            label=''.join(parts)+'l['+name+']'+''.join(right)
            if len(label)>33:continue
            for distance,side in [(47.,-1),(56.,-1),(38.,-1),(47.,1),(63.,1)]:
                q=xy[node]+v*distance+normal(v)*20.75*side
                if not clear(q):continue
                accepted.append(q);used.append((xy[node],v))
                yield q,v,label,2
                break
def signs(ap,g,S,holds):
    for p,heading,text,size in signposts(g,S,holds):
        sub(ap,'TaxiwaySign',**llattrs(p),heading=fmt(angle(heading)),label=text,justification='LEFT',size='SIZE'+str(size))
def export_report(S,model='ASO_Jetway'):
    file=ROOT/'docs/msfs_stands.csv'
    with file.open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f)
        out.writerow(['MSFS','Passenger_group','Class','Latitude','Longitude','Heading_true','Radius_m','Jetway','Node','Model_use','Reference_span_m','Alternates_paint_only'])
        for n,s in sorted(S.items()):
            out.writerow([n,s['group'],s['kind'],*llattrs(s['xy']).values(),round(angle(-s['axis']),2),round(s['radius'],2),
                          model if s['kind']=='gate' else '',s['join'],stand_ids.usage(n),stand_ids.span(n),
                          n+'L/'+n+'R' if s['number'] in stand_ids.MARS else ''])
def generate(src,bridge_model='ASO_Jetway'):
    g,S=build_network()
    holds=add_holds(g)
    for i in range(25):
        if not untitled(g):break
    assert nx.is_connected(g)
    root=Element('FSData',version='9.0')
    windsocks(root)
    ap=new_airport(root)
    from passengers import assign_bridges,assign_buses,write_probe
    from levels import PARKED_SHUTTLES
    for _ in (0,*PARKED_SHUTTLES):sub(ap,'ApronControl',airlineCodes='ASB1')
    runways(ap)
    ids=diagram(ap,g,S,holds)
    gate,routes=assign_bridges(src,ap,S)
    assign_buses(src,ap,S,gate,routes)
    write_probe(gate,routes)
    bridges(ap,S,bridge_model)
    aprons(ap,S)
    signs(ap,g,S,holds)
    xml(root,src/'Scene'/'zutf-airport.xml')
    if src.parent==PROJECT:export_report(S,bridge_model)
    print(dict(Counter(c.tag for c in ap)),'holds',len(holds),'aprons',len(ap.find('Aprons')))
    return g,S
if __name__=='__main__':
    if '--scratch' in __import__('sys').argv:generate(project(WORK/'fieldtest','tianfu-field-zutf',[]))
    else:
        import articulation as arm
        generate(project(extra=[arm.GROUP]),arm.ID)
