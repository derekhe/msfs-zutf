"""Batch still rendering using Cycles. Select cameras by their numeric prefixes."""
import bpy,sys,time,os
from pathlib import Path
from mathutils import Vector
from math import radians
R=Path(__file__).resolve().parents[1]
s=bpy.context.scene
def gpu(s=s):
    if os.getenv('TFU_CPU'):
        s.cycles.device='CPU'
        s.render.threads_mode='FIXED'
        s.render.threads=max(1,min(32,int(os.environ['TFU_CPU'])))
        if hasattr(s.render,'compositor_device'):s.render.compositor_device='CPU'
        if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
        return
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='OPTIX';p.refresh_devices()
        if not any(d.type=='OPTIX' for d in p.devices):return
        for d in p.devices:d.use=d.type=='OPTIX'
        s.cycles.device='GPU'
    except Exception as ex:print('Using CPU',str(ex))
def stills(keys,width=1280,samples=10):
    gpu()
    s.render.resolution_x=width;s.render.resolution_y=round(width*.625);s.render.resolution_percentage=100
    s.cycles.samples=samples;s.cycles.adaptive_threshold=.03 if samples>20 else .1
    s.render.use_persistent_data=True
    for key in keys:
        nam,mode=(key.split('-')+['day'])[:2]
        f=next(m.frame for m in s.timeline_markers if m.name.split(' ')[0]==nam)
        s.frame_set(f)
        cam=s.camera
        s.view_settings.exposure=cam['EV']
        if mode=='dusk':
            sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
            sun.data.energy=.34;sun.data.color=(1,.46,.18)
            sun.rotation_euler=(Vector((-.52,-1,-.11))).to_track_quat('-Z','Y').to_euler()
            sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
            sky.sun_elevation=radians(4.5);sky.aerosol_density=1.95
            bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
            bg.inputs[1].default_value=.31
            s.view_settings.exposure=.87
        dest=R/('previews' if width>=1720 else 'work')
        dest.mkdir(exist_ok=True)
        destfile=dest/(key+'.png')
        temp=dest/('.rendering_'+key+'.png')
        s.render.filepath=str(temp)
        print('Rendering',key,cam.name,flush=True)
        t=time.time()
        bpy.ops.render.render(write_still=True)
        temp.replace(destfile)
        print('Finished',key,round(time.time()-t,2),flush=True)
if __name__=='__main__':
    z=sys.argv[sys.argv.index('--')+1:]
    stills(z[2:],int(z[0]),int(z[1]))
