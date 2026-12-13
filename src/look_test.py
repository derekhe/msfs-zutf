"""Alternative camera checks without changing the master file."""
import bpy,os,sys,time
from pathlib import Path
from mathutils import Vector
from math import radians
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from render import gpu
gpu()
s=bpy.context.scene
s.render.resolution_x=1050;s.render.resolution_y=700;s.render.resolution_percentage=100
s.cycles.samples=7;s.cycles.adaptive_threshold=.08;s.render.use_persistent_data=True
s.cycles.denoising_input_passes='RGB'
for id in sys.argv[sys.argv.index('--')+1:]:
    s.frame_set(21 if id=='night' else 1)
    cam=s.camera
    cam.location=(-5.278,-1383.693,382.798)
    cam.rotation_euler=(Vector((-7.584,-33.662,12.109))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=31.886;cam.data.shift_y=0.
    s.world.mist_settings.start=842.
    s.world.mist_settings.depth=3180. if id!='night' else 4260.
    sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
    if id=='bright':
        sun.data.energy=8.21;sun.data.color=(1.,.927,.803)
        sun.rotation_euler=Vector((-.954,.127,-.293)).to_track_quat('-Z','Y').to_euler()
        sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
        sky.sun_elevation=radians(21.5);sky.sun_rotation=radians(277.)
        sky.aerosol_density=.971;sky.air_density=1.148
        bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
        bg.inputs[1].default_value=.104
        s.view_settings.exposure=.41
    s.render.filepath=str(root/'work'/('match_'+id+'.png'))
    bpy.ops.render.render(write_still=True)
