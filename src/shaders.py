"""Blender material library, authored for Cycles and portable material-colour solid views."""
import bpy, os
from math import radians
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
# sRGB base colour, metallic, roughness, emission at daylight.
palette={
'dgsDark':('111519',.105,.33),'lensOff':('ce7b23',.2,.263),
'dgsAmber':('ffac1e',.09,.31,2.47),'dgsRed':('ff2117',.17,.32,3.12),
'dgsGreen':('3cfb9a',.11,.27,2.61),'dgsDim':('413c32',.17,.374),'beacon':('feab1b',.21,.33,5.78),
'busYellow':('fbbb0f',.26,.22),'steelBlue':('1f5a7b',.31,.32),'serviceRed':('c73232',.21,.245),'bayTar':('464b50',.04,.737),
'airLivery':('155688',.32,.253),'cranberry':('b02b35',.264,.219),'sapphire':('143272',.286,.229),
'lagoon':('107a76',.266,.214),'sunbird':('df7041',.29,.235),'peacock':('529bd3',.31,.196),
'apronLED':('818e96',.34,.155,.062),
'insetGreen':('189264',.15,.325,.41),'edgeBlue':('146dcc',.16,.238,.39),
'insetRed':('ee2416',.05,.312,.518),'runWhite':('fff4d6',.08,.322,.873),'runAmber':('ffad11',.062,.293,.528),
'basin':('606c4b',0,.948),'canopy':('527539',0,.84),
'agategrey':('93a3a6',.31,.127),'cellred':('ff5531',.075,.27,1.24),'lemon':('ffdb23',.103,.293,2.71),'amberglass':('ffc054',.14,.221,1.22),'frost':('f3e0c5',.18,.14,.69),
'storyLight':('faeaca',.13,.37,.55),'leaf':('738a48',0,.896),'terrace':('808856',0,.82),
'tealCar':('21998f',.28,.362),'cabGreen':('4bba54',.343,.252),'cabSilver':('bdc2ca',.534,.236),
'champagne':('aa9882',.529,.205),'carGrey':('6a7580',.441,.238),'taxi_panda':('ecf2ef',.072,.319),
'porcelain':('fbfbf3',.035,.287),'pandaInk':('161923',.12,.27),'rose':('d87890',.074,.364),
'claimLight':('fff8ed',.016,.34,3.475),
'sward':('748254',0,.84),'roomDark':('4d535c',.021,.478),'roomGlow':('e0ac65',.02,.52),'tyres':('373942',.01,.789),'rubberMark':('898884',0,.79),'copper':('bc7549',.67,.242),
'galleryFloor':('c1c3c0',.38,.064,.266),
'slate':('293744',.32,.44),'warmhotel':('cfc2ad',.15,.49),'silk':('f8f7f2',.02,.52,.055),
'roof':('bdc7d1',.751,.281),'roofCool':('a6b2ba',.661,.316),'pearl':('e1e3e0',.48,.315),
'zinc':('a7b3bc',.5,.38),'zincDark':('586673',.6,.36),'rib':('d1d6db',.63,.29),'jointRoof':('818f9b',.58,.44),
'aluminium':('b7bfc5',.69,.31),'silver':('9caab1',.68,.26),'white':('f0eee7',.16,.37),
'soffit':('cbd1d5',.34,.42),'plaster':('ebeae5',0,.62,.06),'joint':('495562',.48,.34),
'base':('959da4',.24,.47),'cement':('b1b0aa',.04,.75),'concrete':('a5a5a1',.02,.71),
'stone':('c0c0b9',.12,.41),'floor':('a6a5a2',.225,.076),'granite':('8c8a87',.12,.245),
'blackstone':('494d4f',.1,.29),'floorWarm':('d9d3c8',.08,.24),'terra':('9b6c58',.14,.34),
'brass':('bd9153',.66,.31),'gold':('ecb349',.44,.39),'marker':('ffba15',.13,.43),
'slot':('121923',.16,.45),'navy':('101922',.13,.38),'metal':('42515d',.65,.35),
'mullion':('556574',.56,.31),'rubber':('232730',.02,.65),'seat':('59453e',.04,.47),
'leather':('3b3a3d',.04,.44),'walnut':('855850',.1,.46),'cedar':('ab715a',.05,.45),
'maple':('bf9272',.12,.43),'bronze':('745846',.48,.35),'oak':('bb8550',.08,.4),'darkwood':('5f3f34',.04,.44),
'green':('43685c',.1,.54),'jade':('12877b',.36,.26),'wall':('dcdad0',0,.69),
'facade':('365769',.38,.16),'courtglass':('58858b',.25,.15),'jetglass':('365e68',.27,.19),
'skylight':('407383',.39,.17),'serviceGlass':('233643',.46,.23),'clear':('89b6bc',.24,.11),
'railglass':('658684',.19,.13),'window':('304655',.39,.216),'mirror':('72818c',.74,.14),
'ice':('4fb0da',.26,.22),'blue':('23609e',.2,.25),'cream':('efe4d3',.15,.4),
'glowIce':('81d6ff',.1,.29,1.4),'linear':('ffeed6',.09,.28,4.5),'amber':('ff9b34',.03,.28,3.5),
'light':('fff6df',.1,.27,8.),'downlight':('fff4dc',.1,.3,12.),'neon':('9cfff3',.12,.2,4.1),
'cover':('898988',.38,.428),'apron':('b4b3ae',0,.83),'asphalt':('565b61',0,.85),'asphalt2':('737981',0,.84),
'slabJoint':('777773',0,.8),'traffic':('f5f3df',0,.56),'runyellow':('e09f35',.0,.57),
'stop':('ba4e36',0,.6),'tile':('959691',.05,.66),'water':('366a6a',.38,.13),
'sedum':('93a83f',0,.855),'chartreuse':('cbcb51',0,.886),
'soil':('574c38',.02,.88),'grass':('607249',0,.89),'lawn':('738b48',0,.86),
'turf':('879957',0,.8),'hedge':('385737',0,.85),'tree1':('3a5437',0,.83),
'tree2':('597943',0,.91),'tree3':('7b914b',0,.82),'tree4':('b6804c',0,.75),
'bark':('594539',0,.85),'flower':('bc7c6f',0,.55),'clay':('824d3d',.2,.51),
'carBlue':('344f71',.29,.28),'carRed':('992523',.32,.25),'carWhite':('ebece9',.28,.24),
'carBlack':('242933',.35,.27),'carTeal':('2d9693',.24,.3),
'autoGlass':('16232e',.515,.149),'tailLamp':('f02c11',.2,.21,.33),
'routeN':('00c7e9',0,.32,2.25),'routeI':('ffa63c',0,.3,1.9),'routeD':('2dc875',0,.31,2.1),
'routeA':('ed567c',0,.28,2.25),'routeL':('8c6aee',0,.3,2.25),'routeC':('28e6bb',0,.3,1.6),
'busFloor':('738396',.033,.643),'busGlass':('354c5e',.58,.173),
'arcRoof':('c6d0d8',.625,.291),'shellBright':('e1e3e1',.573,.31),
}
def rgb(hexstring):
    def lin(v):return (v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)
    return (*[lin(int(hexstring[i:i+2],16)/255) for i in (0,2,4)],1)
def newnode(nodes,t,x=0,y=0):
    n=nodes.new('ShaderNode'+t);n.location=(x,y);return n
@lru_cache(None)
def material(name):
    sign=name.startswith(('signs','display_','ink_'))
    if name not in palette and not sign:raise KeyError(name)
    col,met,rough,*em=palette.get(name,('303946',.04,.36,.96))
    m=bpy.data.materials.new(name)
    m.diffuse_color=rgb(col);m.roughness=rough;m.metallic=met
    m.use_nodes=True
    nd=m.node_tree.nodes;link=m.node_tree.links.new;nd.clear()
    out=newnode(nd,'OutputMaterial',620,50)
    bs=newnode(nd,'BsdfPrincipled',30,10)
    bs.inputs['Base Color'].default_value=rgb(col)
    bs.inputs['Metallic'].default_value=met
    bs.inputs['Roughness'].default_value=rough
    if em:
        bs.inputs['Emission Color'].default_value=rgb(col)
        bs.inputs['Emission Strength'].default_value=em[0]
    if name in ('roomDark','roomGlow'):
        tex=newnode(nd,'TexImage',-690,50)
        tex.image=bpy.data.images.load(str(ROOT/'assets/surfaces/guestroom.png'),check_existing=True)
        if not tex.image.packed_file:tex.image.pack()
        link(tex.outputs['Color'],bs.inputs['Base Color'])
        link(tex.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.132 if name=='roomGlow' else .068
    if name in ('tyres','cover'):
        tex=newnode(nd,'TexImage',-688,50)
        tex.image=bpy.data.images.load(str(ROOT/'assets/surfaces'/(name+'.png')),check_existing=True)
        if not tex.image.packed_file:tex.image.pack()
        link(tex.outputs['Color'],bs.inputs['Base Color'])
        alpha=newnode(nd,'Math',-341,-153)
        alpha.operation='MULTIPLY';alpha.inputs[1].default_value=.413 if name=='tyres' else 1.
        link(tex.outputs['Alpha'],alpha.inputs[0]);link(alpha.outputs[0],bs.inputs['Alpha'])
        bs.inputs['Specular IOR Level'].default_value=.215
    if name in ('canopy','taxi_panda'):
        tex=newnode(nd,'TexImage',-688,50)
        tex.image=bpy.data.images.load(str(ROOT/'assets/surfaces'/(name+'.png')),check_existing=True)
        if not tex.image.packed_file:tex.image.pack()
        link(tex.outputs['Color'],bs.inputs['Base Color'])
        clip=newnode(nd,'Math',-366,-64)
        clip.operation='GREATER_THAN';clip.inputs[1].default_value=.374
        link(tex.outputs['Alpha'],clip.inputs[0]);link(clip.outputs[0],bs.inputs['Alpha'])
        bs.inputs['Specular IOR Level'].default_value=.26
        bs.inputs['Emission Strength'].default_value=.075
        link(tex.outputs['Color'],bs.inputs['Emission Color'])
    if sign:
        tex=newnode(nd,'TexImage',-420,0)
        is_display=name.startswith('display_')
        file=(ROOT/'assets/surfaces'/(name[8:]+'.png') if is_display else ROOT/'work'/(name.removeprefix('ink_')+'.png'))
        tex.image=bpy.data.images.load(str(file),check_existing=True)
        if name.startswith('ink_'):
            bs.inputs['Emission Strength'].default_value=0.
        if is_display:
            bs.inputs['Emission Strength'].default_value={'display_bridgeads':.166,'display_shu':.585,'display_fragrance':.466,'display_silkroad':1.26}.get(name,1.46)
            bs.inputs['Roughness'].default_value=.31
        tex.image.pack()
        link(tex.outputs['Color'],bs.inputs['Base Color'])
        link(tex.outputs['Color'],bs.inputs['Emission Color'])
    if name in ('roof','roofCool','shellBright','arcRoof','pearl','apron','asphalt','asphalt2','floor','floorWarm','sedum','grass','lawn','cement','stone','tile','water','cedar','walnut','oak','darkwood'):
        coord=newnode(nd,'TexCoord',-1190,90)
        vec=coord.outputs['Object']
        noise=newnode(nd,'TexNoise',-780,140)
        noise.inputs['Scale'].default_value={'apron':.042,'asphalt':.45,'floor':1.5,'water':.57,'roof':.064,'roofCool':.064,'pearl':.104,'grass':.024,'lawn':.28}.get(name,.45)
        noise.inputs['Detail'].default_value=4.5
        noise.inputs['Roughness'].default_value=.69
        wood=name in ('cedar','walnut','oak','darkwood')
        if wood:
            mul=newnode(nd,'VectorMath',-970,-140);mul.operation='MULTIPLY';mul.inputs[1].default_value=(1.5,1.5,48.)
            link(vec,mul.inputs[0]);vec=mul.outputs[0]
        link(vec,noise.inputs['Vector'])
        mix=newnode(nd,'MixRGB',-339,144)
        amt=.46 if name in ('grass','lawn','water') else .295 if name in ('apron','asphalt','tile','cement') or wood else .115
        mix.inputs[1].default_value=tuple(x*(1-amt) for x in rgb(col)[:3])+(1,)
        mix.inputs[2].default_value=tuple(x*(1+amt) for x in rgb(col)[:3])+(1,)
        link(noise.outputs[0],mix.inputs[0]);link(mix.outputs[0],bs.inputs['Base Color'])
        if name in ('apron','floor','floorWarm','stone','tile'):
            brick=newnode(nd,'TexBrick',-384,585);brick.offset=0.;brick.offset_frequency=1
            brick.inputs['Scale'].default_value=1.
            pitch={'apron':6.,'floor':1.24,'floorWarm':1.45,'stone':1.6,'tile':2.6}[name]
            brick.inputs['Brick Width'].default_value=pitch
            brick.inputs['Row Height'].default_value=pitch
            brick.inputs['Mortar Size'].default_value=.019 if name=='apron' else .004
            brick.inputs['Mortar Smooth'].default_value=.45
            brick.inputs['Mortar'].default_value=rgb('88847f' if name=='apron' else 'a89d8e')
            link(vec,brick.inputs['Vector'])
            link(mix.outputs[0],brick.inputs['Color1'])
            brick.inputs['Color2'].default_value=tuple(v*(.83 if name=='apron' else .935) for v in rgb(col)[:3])+(1,)
            link(brick.outputs['Color'],bs.inputs['Base Color'])
        if name in ('apron','floor','floorWarm','asphalt','cement','water','grass','tile','lawn','roof','roofCool'):
            bump=newnode(nd,'Bump',-226,-170)
            bump.inputs['Strength'].default_value=.029 if name=='floor' else .18 if name!='water' else .29
            bump.inputs['Distance'].default_value=.012 if name!='water' else .16
            fine=newnode(nd,'TexNoise',-680,-210)
            fine.inputs['Scale'].default_value={'floor':34.,'floorWarm':34.,'water':1.23,'roof':3.3,'roofCool':3.3}.get(name,7.)
            fine.inputs['Detail'].default_value=3
            link(vec,fine.inputs['Vector']);link(fine.outputs['Fac'],bump.inputs['Height'])
            link(bump.outputs['Normal'],bs.inputs['Normal'])
    if name=='basin':
        tex=newnode(nd,'TexImage',-584,-216)
        tex.image=bpy.data.images.load(str(ROOT/'assets/surfaces/basin.png'),check_existing=True)
        if not tex.image.packed_file:tex.image.pack()
        tex.extension='MIRROR'
        tex.interpolation='Linear'
        p=newnode(nd,'TexCoord',-1483,-261)
        sc=newnode(nd,'VectorMath',-1080,-255);sc.operation='SCALE';sc.inputs['Scale'].default_value=1/2387.
        link(p.outputs['Object'],sc.inputs[0])
        warp=newnode(nd,'TexNoise',-1005,131)
        warp.inputs['Scale'].default_value=1.93;warp.inputs['Detail'].default_value=1.75
        link(sc.outputs[0],warp.inputs['Vector'])
        tr=newnode(nd,'VectorMath',-839,50);tr.operation='SCALE';tr.inputs['Scale'].default_value=.114
        link(warp.outputs['Color'],tr.inputs[0])
        add=newnode(nd,'VectorMath',-680,116);add.operation='ADD'
        link(tr.outputs[0],add.inputs[0]);link(sc.outputs[0],add.inputs[1])
        link(add.outputs[0],tex.inputs[0])
        hue=newnode(nd,'HueSaturation',-337,-120)
        hue.inputs['Saturation'].default_value=.775;hue.inputs['Value'].default_value=.821
        link(tex.outputs['Color'],hue.inputs['Color']);link(hue.outputs[0],bs.inputs['Base Color'])
    if name=='galleryFloor':
        uv=newnode(nd,'TexCoord',-985,-380)
        n=newnode(nd,'TexNoise',-782,-70)
        n.inputs['Scale'].default_value=172.;n.inputs['Detail'].default_value=2.8
        link(uv.outputs['Object'],n.inputs['Vector'])
        r=newnode(nd,'ValToRGB',-471,-70)
        r.color_ramp.elements[0].color=rgb('494141')
        r.color_ramp.elements[0].position=.304
        r.color_ramp.elements[1].color=rgb('d7d1c5')
        r.color_ramp.elements[1].position=.629
        link(n.outputs['Fac'],r.inputs[0]);link(r.outputs['Color'],bs.inputs['Base Color'])
    if name in ('roof','shellBright','arcRoof','roofCool','apron','cement','grass','lawn','sedum','asphalt','floor'):
        src='granite' if name=='floor' else name if name in ('sedum','asphalt') else 'roof' if name in ('roof','shellBright','arcRoof','roofCool') else 'turf' if name in ('grass','lawn') else 'pavement'
        file=ROOT/'assets/surfaces'/(src+'.png')
        if file.exists():
            tex=newnode(nd,'TexImage',-805,-740)
            tex.image=bpy.data.images.load(str(file),check_existing=True)
            if not tex.image.packed_file:tex.image.pack()
            tex.projection='BOX' if src=='pavement' else 'FLAT'
            if src=='asphalt':tex.extension='MIRROR'
            tex.projection_blend=.21
            mapping=newnode(nd,'VectorMath',-1010,-729)
            mapping.operation='SCALE'
            mapping.inputs['Scale'].default_value=1./{'sedum':4.28,'roof':4.2,'turf':248.,'pavement':6.,'asphalt':2.8,'granite':3.74}[src]
            link(coord.outputs['Object'],mapping.inputs[0]);link(coord.outputs['UV'] if name=='arcRoof' else mapping.outputs['Vector'],tex.inputs[0])
            existing=bs.inputs['Base Color'].links[0].from_socket
            add=newnode(nd,'MixRGB',-119,-462)
            add.inputs[0].default_value=.542 if name=='floor' else .446 if name in ('arcRoof','shellBright') else .342 if src in ('roof','pavement') else .59 if src=='turf' else .655
            link(existing,add.inputs[1]);link(tex.outputs[0],add.inputs[2]);link(add.outputs[0],bs.inputs['Base Color'])
            b=newnode(nd,'Bump',-116,-756)
            b.inputs['Strength'].default_value=.012 if src=='granite' else .31 if src=='roof' else .14
            b.inputs['Distance'].default_value=.022 if src!='roof' else .047
            if bs.inputs['Normal'].is_linked:link(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
            link(tex.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
    if name in ('facade','courtglass','jetglass','skylight','clear','railglass','busGlass'):
        tr=newnode(nd,'BsdfTransparent',41,258)
        tr.inputs[0].default_value=(.881,.96,.99,1)
        blend=newnode(nd,'MixShader',379,70)
        # At glancing angles reflections dominate, daylight still enters on shadow rays.
        fres=newnode(nd,'LayerWeight',-610,420)
        ramp=newnode(nd,'ValToRGB',-365,395)
        f={'facade':.47,'courtglass':.58,'jetglass':.482,'skylight':.53,'clear':.84,'railglass':.88,'busGlass':.925}[name]
        ramp.color_ramp.elements[0].color=(f,f,f,1)
        ramp.color_ramp.elements[1].color=(.065,.065,.065,1)
        link(fres.outputs['Facing'],ramp.inputs['Fac'])
        lp=newnode(nd,'LightPath',-670,810)
        mx=newnode(nd,'Math',-75,575);mx.operation='MAXIMUM'
        link(lp.outputs['Is Shadow Ray'],mx.inputs[1]);link(ramp.outputs[0],mx.inputs[0])
        if name in ('facade','jetglass','courtglass'):
            geo=newnode(nd,'NewGeometry',-608,1155)
            mul=newnode(nd,'Math',-405,1155);mul.operation='MULTIPLY';mul.inputs[1].default_value=.83 if name=='jetglass' else .74
            link(geo.outputs['Backfacing'],mul.inputs[0])
            mx2=newnode(nd,'Math',-60,877);mx2.operation='MAXIMUM'
            link(mul.outputs[0],mx2.inputs[1]);link(mx.outputs[0],mx2.inputs[0]);mx=mx2
        link(mx.outputs[0],blend.inputs[0]);link(bs.outputs[0],blend.inputs[1]);link(tr.outputs[0],blend.inputs[2]);link(blend.outputs[0],out.inputs[0])
        if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
        m.diffuse_color=(*rgb(col)[:3],.59)
    else:link(bs.outputs[0],out.inputs[0])
    return m
def daylight(scene):
    w=bpy.data.worlds.new('TFU   |   春日薄云');scene.world=w;w.use_nodes=True
    n=w.node_tree.nodes;n.clear()
    bg=newnode(n,'Background',-70,0);out=newnode(n,'OutputWorld',190,0)
    sky=newnode(n,'TexSky',-401,0)
    sky.sun_disc=False;sky.sun_elevation=radians(31.);sky.sun_rotation=radians(130)
    sky.aerosol_density=1.4;sky.air_density=1.25
    bg.inputs['Strength'].default_value=.064
    w.node_tree.links.new(sky.outputs[0],bg.inputs[0]);w.node_tree.links.new(bg.outputs[0],out.inputs[0])
    s=bpy.data.lights.new('日照   |   SW','SUN');s.energy=6.2;s.angle=radians(1.4);s.color=(1,.856,.706)
    return s
