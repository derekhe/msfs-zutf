"""Keep both blue-hour and day studies in one native Blender scene."""
import bpy
from math import radians
from shaders import newnode
from mathutils import Vector

from light_keys import EVENING,NIGHT,transitions

def moment(o,attr,before,sunset,after):
    for f,value in [(EVENING-1,before),(EVENING,sunset),(EVENING+1,after)]:
        setattr(o,attr,value)
        o.keyframe_insert(attr,frame=f)

def setup(scene,sun,nightlights,first,last):
    def change(o,attr,a,b):
        for f in transitions(first,last):
            setattr(o,attr,b if f in NIGHT else a)
            o.keyframe_insert(attr,frame=f)
    def param(sock,val):
        old=sock.default_value
        if hasattr(old,'__iter__') or not isinstance(old,(int,float)):old=tuple(old)
        change(sock,'default_value',old,val)
    w=scene.world
    from horizon import mount
    mount(w)
    nd=w.node_tree.nodes
    link=w.node_tree.links.new
    bg=next(n for n in nd if n.type=='BACKGROUND')
    old=bg.inputs[0].links[0].from_node
    old.location=(-875,80)
    mix=newnode(nd,'MixRGB',-333,40)
    mix.label='Day  /  Blue hour'
    coord=newnode(nd,'TexCoord',-1470,-395)
    sep=newnode(nd,'SeparateXYZ',-1240,-395)
    absz=newnode(nd,'Math',-1010,-395);absz.operation='ABSOLUTE'
    ramp=newnode(nd,'ValToRGB',-762,-395)
    ramp.color_ramp.interpolation='EASE'
    rc=ramp.color_ramp.elements
    rc[0].color=(.035,.098,.267,1.)
    rc[1].color=(.023,.084,.19,1.)
    rc.new(.24).color=(.028,.071,.191,1.)
    rc.new(.63).color=(.033,.123,.346,1.)
    link(coord.outputs['Generated'],sep.inputs[0])
    link(sep.outputs['Z'],absz.inputs[0])
    link(absz.outputs[0],ramp.inputs['Fac'])
    link(ramp.outputs[0],mix.inputs[2]);link(old.outputs[0],mix.inputs[1]);link(mix.outputs[0],bg.inputs[0])
    mix.inputs[0].default_value=0.
    param(mix.inputs[0],1.)
    param(bg.inputs['Strength'],.49)
    change(sun.data,'energy',sun.data.energy,.24)
    change(sun.data,'color',tuple(sun.data.color),(.535,.715,1.))
    change(sun,'rotation_euler',tuple(sun.rotation_euler),tuple(Vector((-.52,-1,-.36)).to_track_quat('-Z','Y').to_euler()))
    for fr,ray in [(106,(-.96,-.11,-.393)),(108,(.645,-.74,-.41)),(109,(-.311,.91,-.303))]:
        sun.rotation_euler=Vector(ray).to_track_quat('-Z','Y').to_euler()
        sun.keyframe_insert('rotation_euler',frame=fr)
        sun.data.energy=9.07;sun.data.keyframe_insert('energy',frame=fr)
        sun.data.color=(1.,.956,.913);sun.data.keyframe_insert('color',frame=fr)
    # Raking evening light and a golden reflection on the main arch. Keep
    # neighbouring studies isolated when the timeline is scrubbed.
    if last>=EVENING:
        rot=lambda direction:tuple(Vector(direction).to_track_quat('-Z','Y').to_euler())
        moment(sun,'rotation_euler',rot((.759,.332,-.556)),rot((.965,-.071,-.276)),rot((-.52,-1,-.36)))
        moment(sun.data,'energy',6.2,5.302,.24)
        moment(sun.data,'color',(1.,.856,.706),(1.,.553,.251),(.535,.715,1.))
        moment(sun.data,'angle',radians(1.4),radians(1.96),radians(1.4))
        sky=next(n for n in nd if n.type=='TEX_SKY')
        moment(sky,'sun_elevation',radians(31.),radians(12.),radians(31.))
        moment(sky,'sun_rotation',radians(130.),radians(87.),radians(130.))
        moment(sky,'aerosol_density',1.4,2.34,1.4)
        moment(bg.inputs['Strength'],'default_value',.064,.037,.49)
    for lamp in nightlights.objects:
        change(lamp.data,'energy',0.,lamp.data.energy)
    lights={
      'roomGlow':(None,2.321),'roomDark':(None,.005),
      'insetGreen':((.013,1.,.372,1),14.27),'edgeBlue':((.015,.216,1.,1),17.251),
      'insetRed':((1.,.022,.011,1.),21.07),'runWhite':((1.,.911,.776,1.),34.55),'runAmber':(None,20.),
      # Broad blue bounce from the terminal lighting and surrounding aprons.
      'roofCool':((.055,.487,1.,1.),.116),'shellBright':((.053,.325,.776,1.),.102),
      'roof':((.051,.437,1.,1.),.113),'arcRoof':((.046,.457,1.,1.),.144),
      'apronLED':((1,.862,.557,1.),28.),
      'storyLight':((1.,.71,.417,1.),4.56),'amber':(None,12.),'glowIce':((.10,.51,1.,1.),19.),
      'linear':((1,.715,.382,1),7.),'light':((1,.741,.51,1),10.),
      'facade':((1,.647,.314,1),.064),'skylight':((.21,.673,1,1),.33),
      'window':((1,.691,.405,1),.21),'jetglass':((1,.644,.316,1),.223),
      'courtglass':((1,.87,.636,1),.29),'tailLamp':((1,.056,.015,1),4.6)
    }
    for name,(col,power) in lights.items():
        m=bpy.data.materials.get(name)
        if m:
            bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            if col:param(bs.inputs['Emission Color'],col)
            param(bs.inputs['Emission Strength'],power)
    scene.frame_set(1)

    atmosphere(scene,first,change)

def atmosphere(s,first,change):
    """Recess distant context, keeping nearby glazing legible in both setups."""
    from mathutils import Vector
    mist=s.world.mist_settings
    mist.falloff='QUADRATIC'
    mist.use_mist=True
    bpy.context.view_layer.use_pass_mist=True
    bpy.context.view_layer.use_pass_z=True
    for marker in s.timeline_markers:
        k=marker.frame
        loc=marker.camera.location
        if k in (144,145,146):
            mist.start={144:715.,145:116.,146:754.}[k]
            mist.depth={144:3769.,145:2366.,146:3974.}[k]
        elif k in (131,132,133):
            mist.start={131:855.,132:735.,133:674.}[k]
            mist.depth={131:4580.,132:4798.,133:4170.}[k]
        elif k<=4 or k in (106,107,108,109,110,111,17,18,19,20,21,22,23,32,33,34,91,92,93,94,95,96):
            mist.start=815. if k in (91,92,93,94,95,96) else max(180.,loc.length-430.)
            mist.depth={106:5940.,107:5710.,108:3960.,109:6454.,110:6328.,111:5730.,3:6550.,32:7300.,33:5490.,34:4050.,91:5760.,92:6330.,93:8510.,94:4660.,95:4110.,96:6023.}.get(k,2390.)
        elif k in (39,40,41):
            mist.start=634. if k==39 else 174.
            mist.depth=2823. if k==39 else 2460.
        else:
            mist.start=80.
            mist.depth=1770.
        mist.keyframe_insert('start',frame=k)
        mist.keyframe_insert('depth',frame=k)
    nt=bpy.data.node_groups.new('天府  ·  空气透视与光晕','CompositorNodeTree')
    s.compositing_node_group=nt
    nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    nodes=nt.nodes
    link=nt.links.new
    plate=nodes.new('CompositorNodeRLayers');plate.location=(-710,100)
    amount=nodes.new('ShaderNodeMath');amount.operation='MULTIPLY';amount.location=(-415,-220)
    amount.inputs[1].default_value=.84
    from horizon import sky_limit
    sky_limit(s,nodes,plate,amount,link)
    mix=nodes.new('ShaderNodeMix');mix.data_type='RGBA';mix.location=(-175,115)
    link(amount.outputs[0],mix.inputs[0])
    link(plate.outputs['Image'],mix.inputs[6])
    change(mix.inputs[7],'default_value',(.42,.712,1.041,1.),(.017,.048,.132,1.))
    if s.frame_end>=EVENING:
        moment(mix.inputs[7],'default_value',(.42,.712,1.041,1.),(.586,.291,.159,1.),(.017,.048,.132,1.))
    glow=nodes.new('CompositorNodeGlare');glow.location=(73,115)
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Threshold'].default_value=1.24
    glow.inputs['Size'].default_value=.345
    change(glow.inputs['Strength'],'default_value',.088,.337)
    change(glow.inputs['Threshold'],'default_value',1.8,.853)
    result=nodes.new('NodeGroupOutput');result.location=(375,115)
    link(mix.outputs[2],glow.inputs['Image']);link(glow.outputs['Image'],result.inputs[0])
    s.frame_set(1)
