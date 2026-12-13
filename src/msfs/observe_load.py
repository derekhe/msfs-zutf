"""Read-only ZUTF entry check. Never opens a flight or changes the user aircraft.

Usage: python src/msfs/observe_load.py --seconds 60
Record only airport-specific results. A responsive SimConnect or visible buildings
alone do not demonstrate successful entry, and session reports can be stale.
"""
import argparse,datetime,json,math,os,re,struct,time
from pathlib import Path
from live_check import ROOT,connect,close,messages,state
from flight_probe import add,get,require

SLUG='tianfu-airport-zutf-chengdu'
BASE=Path(os.environ['APPDATA'])/'Microsoft Flight Simulator 2024'
FIELDS=[('PLANE LATITUDE','degrees'),('PLANE LONGITUDE','degrees'),
        ('CAMERA STATE','enum'),('SIM ON GROUND','bool'),('ABSOLUTE TIME','seconds')]
VIEW={2:'cockpit',3:'chase',4:'fixed',5:'environment',6:'gameplay',8:'drone',9:'waiting',
      10:'world map',13:'menu',14:'in-game transition',16:'developer drone',17:'top down',
      22:'ground',24:'first view',26:'third view',27:'transition',30:'world map idle',33:'world map transition'}
def info():
    cfg=(BASE/'UserCfg.opt').read_text('utf-8-sig')
    path=Path(re.search(r'^InstalledPackagesPath "(.+)"',cfg,re.M)[1])
    pkg=path/'Community2024'/SLUG
    manifest=pkg/'manifest.json'
    installed=json.loads(manifest.read_bytes())['package_version'] if manifest.exists() else None
    status={'installed':installed,'loaded':None,'module':None}
    report=BASE/'AsoboReport-RunningSession.txt'
    if not report.exists():return status
    data=report.read_text('utf8',errors='replace')
    v=re.search('^'+re.escape(SLUG)+r'=\["manifest=([\d.]+)',data,re.M)
    if v:status['loaded']='.'.join(str(int(i))for i in v[1].split('.')[:3])
    line=next((s for s in data.splitlines() if '"TianfuDock.wasm","'+SLUG+'"' in s),'')
    status['module']=next((key for key in ('Failed','Ready','Dirty','Error','Compiling') if '"'+key+'"' in line),None)
    status['reportTimestamp']=datetime.datetime.fromtimestamp(report.stat().st_mtime,datetime.timezone.utc).isoformat(timespec='seconds')
    status['teleportAtReport']='SubSubState:GAME_TELEPORT_PROCESS' in data
    return status

def observe(h,seconds):
    for var,unit in FIELDS: require(add(h,930,var.encode(),unit.encode(),4,0.,0xffffffff))
    start=time.monotonic()
    sim=False
    first=None
    last=None
    result={'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
            'session':info(),'events':[],'inFlightAtZUTF':False,'exceptions':[]}
    while time.monotonic()-start<seconds:
        require(state(h,931,b'Sim'))
        require(get(h,932,930,0,1,0,0,0,0))
        for ty,b in messages(h,.85):
            if ty==1:
                err=struct.unpack_from('<I',b,12)[0]
                if err not in result['exceptions']:result['exceptions'].append(err)
            if ty==15 and struct.unpack_from('<I',b,12)[0]==931:
                sim=bool(struct.unpack_from('<I',b,16)[0])
            if ty!=8 or struct.unpack_from('<I',b,12)[0]!=932:continue
            lat,lon,cam,ground,now=struct.unpack_from('<5d',b,40)
            if not all(map(math.isfinite,(lat,lon,cam,ground,now))): continue
            near=math.hypot((lat-30.313)*110858,(lon-104.444)*96181)<6000
            current=(sim,near,int(cam),bool(ground))
            elapsed=round(time.monotonic()-start,1)
            if last!=current:
                event=dict(afterSeconds=elapsed,sim=sim,atZUTF=near,camera=VIEW.get(int(cam),int(cam)),onGround=bool(ground))
                result['events'].append(event)
                print(event,flush=True)
                first=None
                last=current
            if near and sim and int(cam) in (2,3,4,5,6,8,16,17,22,24,26):
                if first is None:first=(elapsed,now)
                if elapsed-first[0]>=3 and now-first[1]>1:
                    result['inFlightAtZUTF']=True
        if result['inFlightAtZUTF']:break
    result['session']=info()
    result['durationSeconds']=round(time.monotonic()-start,2)
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--seconds',default=12,type=int)
    parser.add_argument('--report-only',action='store_true')
    opt=parser.parse_args()
    if opt.report_only:
        print(json.dumps(info(),ensure_ascii=False))
    else:
        h=connect(7)
        try:result=observe(h,opt.seconds)
        finally:close(h)
        out=ROOT/'work'/('load_zutf_'+time.strftime('%Y%m%d_%H%M%S')+'.json')
        out.write_text(json.dumps(result,indent=2),'utf8')
        print('Observed running flight at ZUTF:',result['inFlightAtZUTF'],result['session'],out)
