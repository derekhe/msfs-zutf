"""Render short passes from native Blender geometry with checkpointed output.
All moves are parameterised in 3D. Renders use Blender's CPU with a bounded thread count.
"""
from pathlib import Path
import sys,os,bpy,math,time,json
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from cinematic import freeze,camera
from render import gpu
def lerp(a,b,f):return Vector(a).lerp(Vector(b),f)
def blend(t):return t*t*(3.-2.*t)
def angle(s,c,p,q,lens):
    c.location=p
    c.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    c.data.lens=lens;s.camera=c
def ramp(t,a,b):
    return blend(max(0,min(1.,(t-a)/(b-a))))
def arm(s,key):
    import rig_view as rig
    frame=rig.fr
    def shot(t,cam):
        # A continuous bridge move across three lenses. The change of angle
        # does not reset the joint clocks. Hold the completed seal briefly.
        tick=50.+360.*max(.0,min(1.,(t-.042)/.896))
        s.frame_set(math.floor(tick),subframe=tick%1.)
        if t<.277:
            w=t/.277
            p=lerp((76.7,-37.54,26.428),(68.427,-36.724,22.82),w)
            q=lerp((26.936,17.97,5.12),(26.44,17.516,4.985),w)
            l=34.71
        elif t<.747:
            w=(t-.277)/.47
            p=lerp((37.5,-30.112,12.64),(45.57,-23.87,9.533),w)
            q=lerp((10.738,9.721,6.414),(11.781,10.951,5.617),w)
            l=39.356
        else:
            w=(t-.747)/.253
            p=lerp((39.3,5.724,10.048),(38.16,7.416,9.562),w)
            q=lerp((21.648,14.549,4.995),(21.855,16.78,5.322),ramp(w,0.,.84))
            l=44.79
        angle(s,cam,frame@p,frame@q,l)
    return shot
def study(s,key):
    if key in ('wingday','wingdark'):
        # Two continuous portions of the same camera move. 18 identical
        # intermediate poses permit a short, aligned change of sky and lighting.
        freeze(s,106 if key=='wingday' else 107)
        def pass_south(t,cam):
            u=(t*95.+(78. if key=='wingdark' else 0.))/173.
            u=.55*u+.45*blend(u)
            p=(-186.+314.*u,-1584.+262.*u,594.-155.*u+18.*math.sin(math.pi*u))
            target=(-14.+24.*u,-77.-19.*u,12.+4.*u)
            angle(s,cam,p,target,30.3-1.74*u)
        return pass_south
    views={
      'south':(106,(.20,-1550,412),(.09,-1263,336),(0.,-25.,8.),(0.,-30.,17.),31.2),
      'dusk':(107,(-85.,-1465.,414.),(20.,-1376.,385.),(0.,-27.,11.),(0.,-12.,19.),32.),
      'east':(109,(1507.,-716.,590.),(1474.,-365.,550.),(37.,-27.,17.),(44.,-4.,17.),33.),
      'canopy':(108,(-702.,-744.,238.),(-662.,-486.,191.),(-245.,-73.,32.),(-237.,-13.,31.),34.),
      'approach':(111,(101.,1269.,262.),(35.,1048.,205.),(10.,158.,22.),(0.,124.,16.),29.),
      'road':(104,(182.,-151.,17.17),(185.,-129.,17.236),(213.,-112.,23.819),(214.,-100.,23.233),20.8)
    }
    frame,a,b,c,d,f=views[key]
    freeze(s,frame)
    def shot(t,cam):
        p,q=lerp(a,b,t),lerp(c,d,t)
        if key=='road':
            def rotate(x):
                r=math.radians(9.75)
                return Vector((math.cos(r)*x.x+math.sin(r)*x.y,46+math.cos(r)*x.y-math.sin(r)*x.x,x.z))
            p,q=rotate(p),rotate(q)
        angle(s,cam,p,q,f)
    return shot
def render(args):
    s=bpy.context.scene
    key,folder=args[:2]
    w,samples,frames=map(int,args[2:5])
    assert 2<=frames<5000 and w%16==0
    output=ROOT/'work/film'/folder
    output.mkdir(exist_ok=True,parents=True)
    if key=='dock':
        s=next(s for s in bpy.data.scenes if s.name.startswith('03  233'))
        bpy.context.window.scene=s
        cam=s.camera
        def shot(t,cam):
            s.frame_set(1+round((s.frame_end-1)*t))
    elif key=='walk':
        if not s.name.startswith('03') or s.frame_end!=11410:
            raise ValueError('Use the published 03 walkthrough scene, ending on frame 11410.')
        cam=s.camera
        def shot(t,cam):
            # Use the actual baked traveller camera without 2D transforms.
            f=11261.+149.*t
            s.frame_set(int(f),subframe=f-int(f))
    else:
        shot=(arm if key=='bridge' else study)(s,key)
        cam=camera(s,'影片 · '+key,(1,0,0),(0,0,0))
    gpu(s)
    r=s.render
    r.resolution_x=w;r.resolution_y=int(w*9/16);r.resolution_percentage=100
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8';r.image_settings.compression=16
    r.use_persistent_data=True
    s.cycles.samples=samples;s.cycles.adaptive_threshold=.059
    s.cycles.denoising_input_passes='RGB'
    s.cycles.seed=365;s.cycles.use_animated_seed=False
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    r.fps=24
    cfg=dict(key=key,width=w,frames=frames,samples=samples)
    info=output/'shot.json'
    if info.exists():assert json.loads(info.read_text('utf8'))==cfg
    info.write_text(json.dumps(cfg,indent=2),'utf8')
    for i in (list(map(int,args[5:])) if args[5:] else range(frames)):
        dest=output/f'{i:04d}.png'
        if dest.exists() and dest.stat().st_size>5000:continue
        shot(i/(frames-1.),cam)
        part=output/'rendering.png'
        r.filepath=str(part);t=time.monotonic()
        bpy.ops.render.render(scene=s.name,write_still=True)
        part.replace(dest)
        print(key,i,round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':render(sys.argv[sys.argv.index('--')+1:])
