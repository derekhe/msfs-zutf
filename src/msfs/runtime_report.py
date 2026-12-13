"""Summarise actual observations for the current build, never a substitute for a flight."""
from pathlib import Path
from datetime import datetime
import json,sys
ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/'docs'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stamps(stand):
    package=read(DOC/'msfs_validation.json')['build']
    version=package['version']
    live=read(DOC/'msfs_live_check.json')
    assert live.get('installedVersion')==version,'Waiting for matching facility read-back.'
    start=(ROOT/'MSFS2024/Packages'/package['package']/'manifest.json').stat().st_mtime
    runs=[]
    for action in ('observe','connect','retract'):
        src=ROOT/'work'/('runtime_'+stand+'_'+action+'.json')
        if not src.exists():continue
        r=read(src)
        if datetime.fromisoformat(r['utc']).timestamp()<start:continue
        if not r['samples']:continue
        frames=r['samples']
        selected=[q for q in frames if q['aircraft']['stand']==stand and q['aircraft']['offset']<12 and q['aircraft']['ground']>.5]
        if not selected:continue
        pose=selected[0]['aircraft']
        states=[]
        for q in selected:
            ob=q.get('bridge')
            if not ob or ob['locationError']>2:continue
            if not states or states[-1][1]!=ob['state']:states.append([q['sec'],ob['state'],ob['door']])
        panel=[(q['aircraft']['ID'],q['aircraft']['STATE']) for q in selected]
        runs.append(dict(utc=r['utc'],mode=action,frames=len(selected),sent=r['sent'],eventTime=r.get('eventTime'),
            timeEnd=selected[-1]['sec'],exceptions=r['exceptions'],
            modelGroundM=pose['terrain'],offsetM=pose['offset'],headingErrorDeg=pose['yawError'],jetways=r.get('nearby',{}),
            bridgeStates=states,dgs=sorted(set(panel))))
    reached=lambda action,state:any(r['mode']==action and r['sent'] and any(x[1]==state and x[0]>r['eventTime'] for x in r['bridgeStates'])for r in runs)
    output=dict(version=version,airport='ZUTF',stand=stand,
        note='Readback is facility data. Runtime observations are for the sampled stand only. The custom DGS uses local variables, independent from the native VDGS count.',
        readback=live.get('readback'),differences=live.get('differences'),observations=runs,
        sawStand=bool(runs),sawAttached=any(x[1]=='attached'for r in runs for x in r['bridgeStates']),
        connectedOnRequest=reached('connect','attached'),retractedOnRequest=reached('retract','rest'))
    print({k:v for k,v in output.items()if k not in ('observations','note','differences')})
    (DOC/('msfs_runtime_'+stand+'.json')).write_text(json.dumps(output,indent=2,ensure_ascii=False),'utf8')
if __name__=='__main__':stamps(sys.argv[1]if len(sys.argv)>1 else '233')
