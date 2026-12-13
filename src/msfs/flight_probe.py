"""MSFS 2024 in-flight diagnostic for the local TFU scenery and an optional test at one gate.
Observation is read-only. An explicit --action sends at most one native service request,
only if the stationary user aircraft and a spawned bridge both agree with --stand.
Uses the MSFS 2024 SDK in its default installation folder, or MSFS_SDK.
"""
import ctypes as C
import argparse,struct,time,sys,math,datetime,json,os
from xml.etree import ElementTree as ET
from live_check import ROOT,u,p,api,connect,close,messages
sys.path.insert(0,str(ROOT/'src'))
from stand_ids import identifier
from georef import xy
from pathlib import Path

add=api('AddToDataDefinition',[p,u,C.c_char_p,C.c_char_p,u,C.c_float,u])
get=api('RequestDataOnSimObject',[p,u,u,u,u,u,u,u,u])
jets=api('RequestJetwayData',[p,C.c_char_p,u,p])
event=api('MapClientEventToSimEvent',[p,u,C.c_char_p])
send=api('TransmitClientEvent',[p,u,u,u,u,u])
# Packed SDK header: 8B ICAO, index, LLA, PBH, status, door, 4 XYZs, 2 ids.
jet=struct.Struct('<8si6dii12dII')
assert jet.size==172
codes=['rest','outside','to-door','hood-on','hood-off','retract-outside','return','attached']
fields=[('lat','PLANE LATITUDE','degrees'),('lon','PLANE LONGITUDE','degrees'),('hdg','PLANE HEADING DEGREES TRUE','degrees'),
        ('ground','SIM ON GROUND','bool'),('speed','GROUND VELOCITY','knots'),('park','BRAKE PARKING POSITION','bool'),
        ('alt','PLANE ALTITUDE','meters'),('terrain','GROUND ALTITUDE','meters')]
fields+=[(k,'L:TFU_DGS_'+k,'number')for k in ('ID','STATE','M','T','STEER','BARS','LAMP')]
def require(r):
    if r<0:raise OSError(hex(r&0xffffffff))
def dist(a,b):return math.dist(a,b)
def point(obj):return xy(float(obj.get('lat')),float(obj.get('lon')))
def expected():
    root=ET.parse(ROOT/'MSFS2024/PackageSources/Scene/zutf-airport.xml').find('Airport')
    gates={identifier(obj,'parkingNumber'):point(obj.find('SceneryObject')) for obj in root.findall('Jetway')}
    parks={identifier(e):(point(e),float(e.get('heading')))for e in root.findall('TaxiwayParking') if e.get('type')!='VEHICLE'}
    return gates,parks
def parse_rows(b):
    request,n,index,parts=struct.unpack_from('<4I',b,12)
    assert len(b)>=28+n*jet.size,(len(b),n,jet.size)
    rows={}
    for i in range(n):
        icao,idx,lat,lon,alt,pitch,bank,yaw,status,door,*xyz,simid,aircraft=jet.unpack_from(b,28+jet.size*i)
        if icao.rstrip(b'\x00 ')!=b'ZUTF':continue
        pos=xy(lat,lon)
        rows[idx]={'xy':[round(t,4)for t in pos],'yaw':round(yaw,5),'alt':round(alt,4),
                   'id':simid,'state':codes[status]if 0<=status<len(codes)else 'unknown'+str(status),
                   'door':door,'link':aircraft,'vectors':[round(v,5)for v in xyz]}
    return rows,index+1==parts
def aircraft(data,parks):
    v=dict(zip([f[0]for f in fields],struct.unpack_from('<'+str(len(fields))+'d',data,40)))
    pt=xy(v.pop('lat'),v.pop('lon'))
    key=min(parks,key=lambda x:dist(pt,parks[x][0]));pos,hdg=parks[key]
    v.update(stand=key,offset=dist(pt,pos),yawError=(v['hdg']-hdg+180)%360-180)
    return {k:round(val,4) if isinstance(val,float)else val for k,val in v.items()}
def permitted(a,b,key,action):
    return (a['stand']==key and a['offset']<10. and a['ground']>.5 and a['park']>.5 and abs(a['speed'])<.25
             and abs(a['yawError'])<12 and b.get('locationError',1e6)<2.
             and b.get('state')==('rest' if action=='connect' else 'attached'))
def sample(h,stand,seconds,action):
    gates,parks=expected()
    assert stand in gates,'Choose a jetway stand (e.g. 233)'
    for name,var,unit in fields:require(add(h,901,var.encode(),unit.encode(),4,0.,0xffffffff))
    if action:require(event(h,911,b'TOGGLE_JETWAY'))
    start=time.monotonic();req=0;sent=False;last=None;old=None;a=None;bridges={};up=0
    result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'stand':stand,
            'action':action,'sent':False,'exceptions':[],'samples':[]}
    out=ROOT/'work'/('runtime_'+stand+'_'+(action or 'observe')+'.json')
    while time.monotonic()<start+seconds:
        req+=1
        require(get(h,920,901,0,1,0,0,0,0))
        # Query every jetway, not the parking ordinal: SDK airport ordinals can be
        # different from construction indices. Associate by physical pivot.
        if a and a['offset']<500:require(jets(h,b'ZUTF',0,None))
        for ty,b in messages(h,.63):
            if ty==1:
                err=struct.unpack_from('<III',b,12)
                if not any(e[0]==err[0] and e[2]==err[2]for e in result['exceptions']):
                    result['exceptions'].append(err);print('SDK exception',err,flush=True)
            if ty==8 and struct.unpack_from('<I',b,12)[0]==920:
                a=aircraft(b,parks)
                up=req
            if ty==31:
                batch,done=parse_rows(b)
                bridges.update(batch)
                if done and bridges:
                    target=min(bridges,key=lambda j:dist(bridges[j]['xy'],gates[stand]))
                    last=dict(index=target,locationError=round(dist(bridges[target]['xy'],gates[stand]),3),**bridges[target])
                    radii={k:min(dist(ob['xy'],pt)for ob in bridges.values())for k,pt in gates.items()}
                    result['nearby']={'count':len(bridges),'matchedWithin2m':sum(x<2. for x in radii.values()),
                                      'unmatched':[n for n,d in radii.items() if d>=2.]}
                    bridges.clear()
        if a is None or up!=req:continue
        elapsed=round(time.monotonic()-start,2)
        s={'sec':elapsed,'aircraft':a,'bridge':last};result['samples'].append(s)
        stamp=(a['stand'],round(a['offset'],1),a['ID'],a['STATE'],(last or {}).get('state'))
        if stamp!=old:
            print('ground',int(a['ground']),'brake',int(a['park']),'stand/metres/DGS/state/IK',stamp,'s',elapsed,flush=True)
            old=stamp
        if action and not sent and last and len(result['samples'])>=3 and permitted(a,last,stand,action):
            require(send(h,0,911,0,1,0x10))
            result.update(sent=True,eventTime=elapsed)
            sent=True;print('Sent one jetway request',action,flush=True)
        out.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
        if sent and last and elapsed-result['eventTime']>2. and last['state']==('attached' if action=='connect' else 'rest'):break
        if action and not sent and elapsed>12.:break
    if not result['samples']:raise RuntimeError('No aircraft samples returned')
    print(result.get('nearby',{}),len(result['samples']),'recorded',out,flush=True)
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stand',default='233')
    parser.add_argument('--seconds',type=float,default=15.)
    parser.add_argument('--action',choices=['connect','retract'])
    args=parser.parse_args()
    h=connect(10)
    try:sample(h,args.stand,args.seconds,args.action)
    finally:close(h)
