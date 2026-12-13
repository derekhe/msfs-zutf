"""Airport-local WASM build. Stands.h is generated from the actual parking XML."""
from sdk import *
import subprocess
from pathlib import Path
import sys
sys.path.insert(0,str(ROOT/'src'))
from stand_ids import identifier
MSBUILD=Path(os.getenv('ProgramFiles','C:/Program Files'))/'Microsoft Visual Studio/2022'
VCX=Path(__file__).resolve().parent/'wasm/TianfuDock.vcxproj'
OUT=WORK/'wasm'
def read_stands(src):
    ap=ET.parse(src/'Scene/zutf-airport.xml').find('Airport')
    names={identifier(e,'parkingNumber') for e in ap.findall('Jetway')}
    records={}
    for el in ap.findall('TaxiwayParking'):
        key=identifier(el)
        if key not in names:continue
        num=int(el.get('number'))
        token=10*num+{'NONE':0,'GATE_L':1,'GATE_R':2}[el.get('suffix')]
        hdg=float(el.get('heading'))
        a=math.radians(hdg+180)
        lat,lon=map(float,(el.get('lat'),el.get('lon')))
        records[key]=dict(id=token,lat=lat,lon=lon,e=math.sin(a),n=math.cos(a),heading=hdg)
    assert len({p['id']for p in records.values()})==len(names)>0
    return records
def compile_wasm(src):
    OUT.mkdir(parents=True,exist_ok=True)
    stations=read_stands(src)
    (OUT/'gates.json').write_text(json.dumps(stations,indent=2),'utf8')
    lines=['static constexpr Gate stands[] = {']
    for k,data in stations.items():lines.append('  {'+','.join(map(str,data.values()))+'}, // '+k)
    (OUT/'Stands.h').write_text('\n'.join(lines+['};','']),'ascii')
    build=os.environ.get('MSBUILD_EXE') or next(MSBUILD.glob('*/MSBuild/Current/Bin/MSBuild.exe'))
    cmd=[str(build),str(VCX),'/p:Configuration=Release','/p:Platform=MSFS','/target:Build','/nologo','/v:minimal']
    res=subprocess.run(cmd,capture_output=True)
    log=res.stdout+res.stderr
    (WORK/'wasm.log').write_bytes(log)
    if res.returncode:
        print(log.decode('utf-8','replace')[-2300:])
        raise RuntimeError('Airport WASM compilation failed')
    file=OUT/'TianfuDock.wasm'
    if file.read_bytes()[:4]!=b'\x00asm':raise ValueError('WASM format')
    print('Airport WASM',file.stat().st_size,'bytes',len(stations),'gates')
    return file
if __name__=='__main__':compile_wasm(PROJECT/'PackageSources')
