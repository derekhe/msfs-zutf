"""Blender ceiling finish limited to the underside of the two departure slabs.
The finish is an architectural approximation. No mesh or passenger path is displaced.
"""
from pathlib import Path
import math,sys,bpy
ROOT=Path(__file__).resolve().parents[1]
TITLE='L2 · 抵达通道 · 嵌灯与条形风口'
def panel():
    from math import cos,sin,radians
    mat=bpy.data.materials.new(TITLE)
    mat.use_nodes=True
    mat.diffuse_color=(.84,.826,.79,1.)
    nt=mat.node_tree
    nodes=nt.nodes;link=nt.links.new
    nodes.clear()
    def node(name,x,y):
        n=nodes.new('ShaderNode'+name);n.location=x,y;return n
    def put(n,i,v):
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        else:link(v,n.inputs[i])
    cols={}
    def f(op,a,b=None):
        x=round(max(x.node.location.x for x in (a,b) if not isinstance(x,(type(None),int,float)))+218)
        y=cols.get(x,610);cols[x]=y-187
        n=node('Math',x,y);n.operation=op;n.hide=True
        put(n,0,a)
        if b is not None:put(n,1,b)
        return n.outputs[0]
    mul=lambda a,b:f('MULTIPLY',a,b)
    add=lambda a,b:f('ADD',a,b)
    short=lambda a,b:f('LESS_THAN',a,b)
    ab=lambda a:f('ABSOLUTE',a)
    near=lambda x,p:ab(add(f('FLOORED_MODULO',add(x,.5*p),p),-.5*p))
    pos=node('NewGeometry',-3800,610)
    axes=node('SeparateXYZ',-3600,610)
    link(pos.outputs['Position'],axes.inputs[0])
    x=ab(axes.outputs[0]);y=add(axes.outputs[1],-46.)
    a=radians(9.75)
    u=add(mul(x,cos(a)),mul(y,-sin(a)))
    v=add(mul(x,sin(a)),mul(y,cos(a)))
    # Six-metre services, 1.2 m ceiling grid, 4.50 m lenses.
    cross=near(u,6.);length=near(v,4.8)
    joint=f('MAXIMUM',short(near(u,1.2),.009),short(near(v,2.4),.01))
    stripe=mul(short(cross,.109),short(length,2.25))
    lip=mul(short(cross,.163),short(length,2.298))
    vent=mul(short(ab(add(cross,-.441)),.044),short(length,1.85))
    dx=add(cross,-3.)
    sq=add(mul(dx,dx),mul(length,length))
    spot=short(sq,.0207);rim=short(sq,.037)
    border=f('MAXIMUM',f('MAXIMUM',lip,rim),vent)
    ink=f('MAXIMUM',border,mul(joint,.4))
    color=node('MixRGB',360,640)
    color.inputs[1].default_value=(.789,.786,.752,1.)
    color.inputs[2].default_value=(.087,.098,.102,1.)
    link(ink,color.inputs[0])
    bs=node('BsdfPrincipled',740,635)
    link(color.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.61
    bs.inputs['Emission Color'].default_value=(1.,.932,.819,1.)
    strength=add(add(mul(stripe,10.2),mul(spot,11.5)),.099)
    link(strength,bs.inputs['Emission Strength'])
    out=node('OutputMaterial',1120,600)
    link(bs.outputs[0],out.inputs[0])
    return mat
def finish():
    objects=[o for o in bpy.data.objects if o.type=='MESH' and 'L3 · 候机与抵达通道' in o.name]
    assert len(objects)==2,[o.name for o in objects]
    mat=bpy.data.materials.get(TITLE) or panel()
    for ob in objects:
        slots=[slot for slot in ob.material_slots if slot.material.name in ('plaster',TITLE)]
        assert len(slots)==1,(ob.name,[s.material.name for s in ob.material_slots])
        slots[0].material=mat
    print('L2 LIGHT',len(objects),len(mat.node_tree.nodes),flush=True)
if __name__=='__main__':
    finish()
    sys.path.insert(0,str(ROOT/'src'))
    from render import gpu
    scene=next(s for s in bpy.data.scenes if s.name.startswith('11 '))
    bpy.context.window.scene=scene
    gpu(scene)
    scene.frame_set(1850)
    scene.render.resolution_x=1440;scene.render.resolution_y=810;scene.render.resolution_percentage=100
    scene.cycles.samples=16;scene.cycles.adaptive_threshold=.055
    scene.render.filepath=str(ROOT/'work/arrival_trial.png')
    bpy.ops.render.render(write_still=True,scene=scene.name)

