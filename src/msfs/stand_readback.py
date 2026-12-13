"""Compare ZUTF screen positions and associations through the official facility API."""
from live_check import *
from georef import xy
sys.path.insert(0,str(ROOT/'src'))
from stand_ids import identifier
import statistics
def query_displays(h,request_id=83):
    fields='PARKING_NUMBER PARKING_GATE PARKING_SUFFIX PARKING_INDEX LATITUDE LONGITUDE ALTITUDE'.split()
    request(h,['OPEN AIRPORT','N_VDGS','OPEN VDGS',*fields,'CLOSE VDGS','CLOSE AIRPORT'],request_id)
    rows={};errors=[]
    for t,b in messages(h,20):
        if t==1:errors.append(struct.unpack_from('<III',b,12))
        if t==28:
            rid,uid,parent,kind,islist,num,n=struct.unpack_from('<7I',b,12)
            if rid==request_id and islist:
                row=struct.unpack_from('<iiiiddd',b,40)
                rows[num]=(*row[4:],*row[:4])
        if t==29 and struct.unpack_from('<I',b,12)[0]==request_id:break
    print('Display records',len(rows),'SDK exceptions',errors[:4],flush=True)
    if not rows or errors:return
    (ROOT/'work/screen_readback.json').write_text(json.dumps(rows,indent=1),'utf8')
    return rows
def analyse(rows):
    def key(number,suffix):return str(number)+(chr(suffix-12+65) if 12<=suffix<=37 else '')
    def pos(e):return xy(float(e.get('lat')),float(e.get('lon')))
    ap=ET.parse(ROOT/'MSFS2024/PackageSources/Scene/zutf-airport.xml').find('Airport')
    expected={identifier(t,'parkingNumber'):pos(t.find('SceneryObject'))for t in ap.findall('VDGS')}
    recorded={key(n,s)for lat,lon,alt,n,gate,s,idx in rows.values()}
    found={key(n,s):xy(lat,lon)for lat,lon,alt,n,gate,s,idx in rows.values() if 29.<lat<31. and 103.<lon<106.}
    diff={k:round(math.dist(p,expected[k]),4)for k,p in sorted(found.items()) if k in expected}
    lookup=json.loads((ROOT/'work/ground_readback.json').read_text('utf8'))['71']
    mismatch={}
    for _,_,_,n,gate,s,idx in rows.values():
        other=lookup.get(str(idx))
        if other is None or key(n,s)!=key(*other[1:3]):mismatch[key(n,s)]=None if other is None else key(*other[1:3])
    version=json.loads((ROOT/'docs/msfs_live_check.json').read_text('utf8')).get('installedVersion')
    result=dict(version=version,airport='ZUTF',rawRows=len(rows),distinctIDs=len(recorded),comparedIDs=len(expected.keys()&recorded),validCoordinatePairs=len(diff),
        missing=sorted(expected.keys()-recorded),extra=sorted(recorded-expected.keys()),parkingIndexMismatch=mismatch,
        maxDisplacementM=max(diff.values(),default=None),medianDisplacementM=statistics.median(diff.values()) if diff else None,
        revisedStandsM={k:diff.get(k)for k in ('108L','120','139','204')},allDisplacementsM=diff,
        interpretation='Facility records vs XML. Coordinates outside the region are invalid and excluded. No displacement can be reported if validCoordinatePairs is zero. This does not verify active guidance.')
    print({k:v for k,v in result.items()if k not in ('interpretation','allDisplacementsM','parkingIndexMismatch')},'index mismatches',len(mismatch))
    (ROOT/'docs/screen_readback.json').write_text(json.dumps(result,indent=2),'utf8')
    return result
if __name__=='__main__':
    if '--saved' in sys.argv:
        rows=json.loads((ROOT/'work/screen_readback.json').read_text('utf8'))
    else:
        h=connect(15)
        try:rows=query_displays(h)
        finally:close(h)
    if rows:analyse(rows)
    else:sys.exit(2)
