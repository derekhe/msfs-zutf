"""Read-only ZUTF installation test through the official MSFS 2024 SimConnect API.
Run after the simulator has completed its loading screen. This never loads a flight.
"""
import ctypes as C,time,struct,json,sys,datetime,os,argparse,math
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[2]
SDK=Path(os.environ.get('MSFS_SDK','C:/MSFS 2024 SDK'))
library=SDK/'SimConnect SDK/lib/SimConnect.dll'
dll=C.WinDLL(str(library))
u=C.c_uint32;p=C.c_void_p
def api(name,types):
    fn=getattr(dll,'SimConnect_'+name)
    fn.argtypes=types;fn.restype=C.c_int32
    return fn
open_sim=api('Open',[C.POINTER(p),C.c_char_p,p,u,p,u]);close=api('Close',[p])
define=api('AddToFacilityDefinition',[p,u,C.c_char_p])
query=api('RequestFacilityData',[p,u,u,C.c_char_p,C.c_char_p])
read=api('GetNextDispatch',[p,C.POINTER(p),C.POINTER(u)])
state=api('RequestSystemState',[p,u,C.c_char_p])
COUNTS='N_RUNWAYS N_STARTS N_FREQUENCIES N_JETWAYS N_TAXI_POINTS N_TAXI_PARKINGS N_TAXI_PATHS N_TAXI_NAMES N_APPROACHES N_DEPARTURES N_ARRIVALS N_VDGS'.split()
def connect(wait=20):
    t=time.monotonic()+wait
    while True:
        h=p()
        rv=open_sim(C.byref(h),b'ZUTF local scenery check',None,0,None,0)
        if rv>=0:return h
        if time.monotonic()>t:raise TimeoutError('SimConnect not ready '+hex(rv&0xffffffff))
        time.sleep(3)
def messages(h,seconds):
    ptr=p();size=u()
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if read(h,C.byref(ptr),C.byref(size))<0 or not ptr.value or size.value<12:
            time.sleep(.03);continue
        b=C.string_at(ptr,size.value)
        ty=struct.unpack_from('<I',b,8)[0]
        if ty==0:time.sleep(.02);continue
        if ty==3:raise ConnectionError('Simulator closed')
        yield ty,b
def request(h,fields,request):
    for k in fields:
        rv=define(h,request,k.encode())
        if rv<0:raise RuntimeError((k,hex(rv&0xffffffff)))
    rv=query(h,request,request,b'ZUTF',b'')
    if rv<0:raise RuntimeError(('request',hex(rv&0xffffffff)))
def inspect(h,seconds=18):
    output={'checkedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
    cfg=Path(os.environ['APPDATA'])/'Microsoft Flight Simulator 2024/UserCfg.opt'
    for line in cfg.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('InstalledPackagesPath "'):
            path=Path(line.split('"')[1])/'Community2024/tianfu-airport-zutf-chengdu/manifest.json'
            if path.is_file():
                output['installedVersion']=json.loads(path.read_text('utf-8-sig'))['package_version']
    state(h,1,b'Sim')
    request(h,['OPEN AIRPORT','NAME64',*COUNTS,'CLOSE AIRPORT'],11)
    request(h,['OPEN AIRPORT','N_FREQUENCIES','OPEN FREQUENCY','TYPE','FREQUENCY','CLOSE FREQUENCY','CLOSE AIRPORT'],12)
    def label_id(num,suffix):return str(num)+(chr(suffix-12+65) if 12<=suffix<=37 else '')
    request(h,['OPEN AIRPORT','N_JETWAYS','OPEN JETWAY','PARKING_GATE','PARKING_SPOT','PARKING_SUFFIX','CLOSE JETWAY','CLOSE AIRPORT'],13)
    request(h,['OPEN AIRPORT','N_TAXI_PARKINGS','OPEN TAXI_PARKING','NAME','NUMBER','SUFFIX','HEADING','RADIUS','CLOSE TAXI_PARKING','CLOSE AIRPORT'],14)
    complete=set();freq=[];gates=[];stands=[];errors=[]
    for ty,b in messages(h,seconds):
        if ty==1:
            exc=struct.unpack_from('<III',b,12)
            if exc not in errors:errors.append(exc)
        if ty==2:
            output['simulator']=b[12:268].split(b'\0')[0].decode('latin1')
            output['version']='.'.join(map(str,struct.unpack_from('<4I',b,268)))
            print('Connected',output['simulator'],output['version'],flush=True)
        if ty==15:output['simRunning']=bool(struct.unpack_from('<I',b,16)[0])
        if ty==28:
            req,id,parent,kind,islist,number,n=struct.unpack_from('<7I',b,12)
            if req==11 and len(b)>=104+4*len(COUNTS):
                output['airport']=b[40:104].split(b'\0')[0].decode('utf8','replace')
                output['counts']=dict(zip(COUNTS,struct.unpack_from('<'+str(len(COUNTS))+'i',b,104)))
            if not islist:continue
            if req==12:freq.append(struct.unpack_from('<ii',b,40))
            if req==13:
                label,no,suffix=struct.unpack_from('<III',b,40)
                gates.append((label,label_id(no,suffix)))
            if req==14:
                label,no,suffix,hdg,r=struct.unpack_from('<IIIff',b,40)
                stands.append((label,label_id(no,suffix),round(hdg,3),round(r,3)))
        if ty==29:
            complete.add(struct.unpack_from('<I',b,12)[0])
            if len(complete)>=4:break
    print('Airport',output.get('airport'),output.get('counts'),'requests',sorted(complete),'exceptions',errors[:6],flush=True)
    if 'counts' not in output:return
    ap=ET.parse(ROOT/'MSFS2024/PackageSources/Scene/zutf-airport.xml').find('Airport')
    sys.path.insert(0,str(ROOT/'src'))
    from stand_ids import identifier
    expected={identifier(i):i for i in ap.findall('TaxiwayParking')}
    expected_radio={int(round(float(i.get('frequency'))*1000000))for i in ap.findall('Com')}
    expected_gate={identifier(i,'parkingNumber')for i in ap.findall('Jetway')}
    readback={n for _,n,_,_ in stands}
    checks={'parkingMissing':sorted(expected.keys()-readback),'parkingExtra':sorted(readback-expected.keys()),
            'parkingMismatch':sorted(n for _,n,hdg,r in stands if n in expected and
             (abs((hdg-float(expected[n].get('heading'))+180)%360-180)>.11 or abs(r-float(expected[n].get('radius')))>.11)),
            'frequenciesMissingHz':sorted(expected_radio-{hz for _,hz in freq}),
            'jetwaysMissing':sorted(expected_gate-{n for _,n in gates}),
            'jetwaysExtra':sorted({n for _,n in gates}-expected_gate)}
    output.update(readback=dict(parking=len(stands),frequencies=len(freq),jetways=len(gates)),differences=checks,exceptions=errors)
    print('Readback',output['readback'],'differences',{k:len(v)for k,v in checks.items()},flush=True)
    (ROOT/'work/live_samples.json').write_text(json.dumps(dict(frequencies=freq,jetways=gates,parking=stands)),'utf8')
    (ROOT/'docs/msfs_live_check.json').write_text(json.dumps(output,indent=2,ensure_ascii=False),'utf8')
    return output
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--wait',type=int,default=35)
    args=ap.parse_args()
    h=connect(args.wait)
    try:
        result=inspect(h)
        if not result:sys.exit(2)
    finally:close(h)
