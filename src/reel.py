"""Encode original Cycles images and decode every frame to check the output.
No source photography or existing video clips are used in the films.
"""
from pathlib import Path
from subprocess import run
import json,sys,os,hashlib
import struct
ROOT=Path(__file__).resolve().parents[1]
PRE=ROOT/'previews';W=ROOT/'work/film'
vendor=ROOT/'work/vendor/imageio_ffmpeg/binaries'
FFMPEG=next(iter(vendor.glob('ffmpeg-win*.exe')),None)
if not FFMPEG:
    try:
        import imageio_ffmpeg
        FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:FFMPEG='ffmpeg'
base=[str(FFMPEG),'-hide_banner','-nostdin','-v','error','-filter_complex_threads','3','-filter_threads','3']
def series(name):
    folder=W/name
    meta=json.loads((folder/'shot.json').read_text('utf8'))
    w=meta['width'];h=w*9//16
    for n in range(meta['frames']):
        f=folder/f'{n:04d}.png'
        with f.open('rb') as fp:
            sig=fp.read(24);fp.seek(-12,2);tail=fp.read()
            assert sig[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',sig[16:24])==(w,h) and tail[4:8]==b'IEND',str(f)
    return ['-threads','3','-framerate','24','-start_number','0','-i',str(folder/'%04d.png')],meta
def encode(name,args,frames,title,crf='15'):
    destination=PRE/name
    temporary=W/('edit_'+name)
    options=['-an','-c:v','libx264','-preset','slow','-crf',str(crf),'-tune','film','-pix_fmt','yuv420p',
             '-threads','4','-movflags','+faststart','-metadata','title='+title,'-metadata','comment=Original 3D study. Blender Cycles. Simulation only.','-y',str(temporary)]
    run(base+args+options,check=True)
    report=run(base+['-xerror','-threads','3','-i',str(temporary),'-progress','pipe:1','-nostats','-map','0:v:0','-f','null','-'],check=True,capture_output=True,text=True)
    count=int([x.split('=')[1] for x in report.stdout.splitlines() if x.startswith('frame=')][-1])
    if count!=frames:raise ValueError((name,'Unexpected frame count',count,frames))
    temporary.replace(destination)
    entry=dict(frames=count,frameRate=24,duration=round(count/24,3),bytes=destination.stat().st_size,sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
    print(name,entry,flush=True)
    receipt=ROOT/'docs/films.json'
    data=json.loads(receipt.read_text('utf8')) if receipt.exists() else {}
    data[name]=entry
    receipt.write_text(json.dumps(data,indent=2),'utf8')
def bridge():
    inputs,meta=series('board233')
    encode('233_Jetway.mp4',inputs,meta['frames'],'ZUTF | Stand 233 · Jetway')
def wings():
    a,left=series('flyday');b,right=series('flydark')
    assert left['frames']==right['frames']==96
    transition='[0:v]format=yuv444p,settb=1/24,setpts=PTS-STARTPTS[d];[1:v]format=yuv444p,settb=1/24,setpts=PTS-STARTPTS[n];[d][n]xfade=transition=fade:duration=0.75:offset=3.25,format=yuv420p[v]'
    encode('ZUTF_Overflight.mp4',a+b+['-filter_complex',transition,'-map','[v]'],174,'ZUTF | Day into blue hour')
def walk():
    inputs,meta=series('walk233')
    encode('233_Boarding.mp4',inputs,meta['frames'],'ZUTF | Stand 233 · Boarding')
def dock():
    inputs,meta=series('dock233')
    encode('233_Docking.mp4',inputs,meta['frames'],'ZUTF | Stand 233 · Arrival at stand')
def joined():
    receipt=json.loads((ROOT/'docs/films.json').read_text('utf8'))
    names=['ZUTF_Overflight.mp4','233_Docking.mp4','233_Jetway.mp4','233_Boarding.mp4']
    ins=[];filters=[];count=0
    for i,name in enumerate(names):
        ins+=['-threads','2','-i',str(PRE/name)]
        count+=receipt[name]['frames']
        filters.append(f'[{i}:v]scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,fps=24,settb=1/24,setpts=PTS-STARTPTS[p{i}]')
    filters.append(''.join(f'[p{i}]' for i in range(len(names)))+f'concat=n={len(names)}:v=1:a=0,fade=t=in:s=0:n=9,fade=t=out:s={count-15}:n=14[v]')
    encode('ZUTF_Tianfu.mp4',ins+['-filter_complex',';'.join(filters),'-map','[v]'],count,'ZUTF | Chengdu Tianfu · Stand 233',14)
if __name__=='__main__':
    for k in sys.argv[1:]:{'bridge':bridge,'wings':wings,'walk':walk,'dock':dock,'joined':joined}[k]()
