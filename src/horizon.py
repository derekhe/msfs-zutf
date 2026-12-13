"""Distant clouds on camera rays. Light and reflection still use the physical sky."""
from pathlib import Path
from shaders import newnode
def mount(world):
    path=Path(__file__).resolve().parents[1]/'assets/surfaces/sky.png'
    if not path.exists():return
    import bpy
    nd=world.node_tree.nodes;link=world.node_tree.links.new
    sky=next(n for n in nd if n.type=='TEX_SKY')
    bg=next(n for n in nd if n.type=='BACKGROUND')
    tc=newnode(nd,'TexCoord',-3170,630)
    vec=newnode(nd,'SeparateXYZ',-2980,630)
    link(tc.outputs['Generated'],vec.inputs[0])
    def scaled(sock,gain,bias,y):
        t=newnode(nd,'Math',-2720,y);t.operation='MULTIPLY_ADD'
        link(sock,t.inputs[0]);t.inputs[1].default_value=gain;t.inputs[2].default_value=bias
        return t.outputs[0]
    x=scaled(vec.outputs[0],.625,.495,753)
    z=scaled(vec.outputs[2],9.3,-.097,527)
    q=newnode(nd,'CombineXYZ',-2480,673)
    link(x,q.inputs[0]);link(z,q.inputs[1])
    im=newnode(nd,'TexImage',-2300,703);im.label='盆地云层'
    im.image=bpy.data.images.load(str(path),check_existing=True);im.image.pack()
    im.extension='MIRROR'
    link(q.outputs[0],im.inputs[0])
    gain=newnode(nd,'VectorMath',-1960,690);gain.operation='SCALE'
    gain.inputs['Scale'].default_value=20.85
    link(im.outputs[0],gain.inputs[0])
    weight=newnode(nd,'ValToRGB',-2644,275)
    el=weight.color_ramp.elements
    el[0].color=(1,1,1,1);el[0].position=.086
    el[1].color=(0,0,0,1);el[1].position=.135
    link(vec.outputs[2],weight.inputs[0])
    pathray=newnode(nd,'LightPath',-2471,-100)
    mix=newnode(nd,'MixRGB',-1450,472)
    filt=newnode(nd,'Math',-1847,328);filt.operation='MULTIPLY'
    link(pathray.outputs['Is Camera Ray'],filt.inputs[0]);link(weight.outputs[0],filt.inputs[1])
    link(filt.outputs[0],mix.inputs[0]);link(sky.outputs[0],mix.inputs[1]);link(gain.outputs[0],mix.inputs[2])
    evening=path.with_name('late_sky.png')
    if not evening.exists():
        link(mix.outputs[0],bg.inputs[0])
        return
    from light_keys import EVENING
    sheet=newnode(nd,'TexImage',-2170,-470);sheet.label='暮色云带'
    sheet.image=bpy.data.images.load(str(evening),check_existing=True)
    if not sheet.image.packed_file:sheet.image.pack()
    sheet.extension='EXTEND'
    ax=scaled(vec.outputs['Y'],.856,.472,277)
    rise=newnode(nd,'Math',-2720,-75);rise.operation='ABSOLUTE'
    link(vec.outputs['Z'],rise.inputs[0])
    az=scaled(rise.outputs[0],6.952,.081,-252)
    v=newnode(nd,'CombineXYZ',-2430,-321)
    link(ax,v.inputs['X']);link(az,v.inputs['Y']);link(v.outputs[0],sheet.inputs[0])
    lumen=newnode(nd,'VectorMath',-1987,-403);lumen.operation='SCALE'
    lumen.inputs['Scale'].default_value=37.8
    link(sheet.outputs['Color'],lumen.inputs[0])
    # Only camera rays see the cloud plate. Skylight reflections, shading and
    # sun direction are driven by the environment and the directional lamp.
    camera=newnode(nd,'Math',-1604,-152);camera.operation='MULTIPLY'
    link(pathray.outputs['Is Camera Ray'],camera.inputs[0])
    for f,wgt in [(EVENING-1,0.),(EVENING,1.),(EVENING+1,0.)]:
        camera.inputs[1].default_value=wgt
        camera.inputs[1].keyframe_insert('default_value',frame=f)
    amber=newnode(nd,'MixRGB',-1249,476)
    link(camera.outputs[0],amber.inputs[0]);link(mix.outputs[0],amber.inputs[1])
    link(lumen.outputs[0],amber.inputs[2]);link(amber.outputs[0],bg.inputs[0])
def sky_limit(scene,nodes,plate,amount,link):
    near=newnode(nodes,'Math',-659,-443);near.operation='LESS_THAN';near.inputs[1].default_value=24980.
    link(plate.outputs['Depth'],near.inputs[0])
    terrain=newnode(nodes,'Math',-484,-465);terrain.operation='MULTIPLY'
    link(plate.outputs['Mist'],terrain.inputs[0]);link(near.outputs[0],terrain.inputs[1])
    link(terrain.outputs[0],amount.inputs[0])
