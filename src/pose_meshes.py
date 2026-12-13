"""Shared 233 exhibit. Either key all transforms or display the docked pose."""
import bpy,json
import numpy as np
from mathutils import Matrix
from shaders import material
from pathlib import Path
root=Path(__file__).resolve().parents[1]

def assemble(s,boarding=False):
    data=json.loads((root/'work/arm_pose.json').read_text('utf8'))
    arr=np.load(root/'work/arm_pose.npz')
    if boarding:
        data['meshes'].extend(json.loads((root/'work/open_door.json').read_text('utf8')))
        arr={**dict(arr),**dict(np.load(root/'work/open_door.npz'))}
    coll=bpy.data.collections.new('11   天府玻璃登机桥 · 233')
    s.collection.children.link(coll)
    for ob in list(s.objects):
        if '原生廊桥轮位 233' in ob.name:
            ob.hide_render=False;ob.hide_set(False)
        if '固定展示轮位 233' in ob.name or ('233·234' in ob.name and '活动段'in ob.name) or '显示示例 233' in ob.name:
            ob.hide_render=True;ob.hide_set(True)
    for i,(name,slots,sm)in enumerate(data['meshes']):
        me=bpy.data.meshes.new(name)
        v=arr['v'+str(i)];f=arr['f'+str(i)];mid=arr['m'+str(i)]
        me.vertices.add(len(v));me.vertices.foreach_set("co",v.ravel())
        me.loops.add(f.size);me.loops.foreach_set("vertex_index",f.ravel())
        me.polygons.add(len(f));me.polygons.foreach_set("loop_start",np.arange(len(f),dtype=np.int32)*3)
        for key in slots:me.materials.append(material(key))
        me.polygons.foreach_set("material_index",mid.astype(np.int32))
        if sm:me.polygons.foreach_set('use_smooth',np.ones(len(f),np.bool_))
        if 'u'+str(i) in arr:
            me.uv_layers.new(name='TFU media').uv.foreach_set('vector',arr['u'+str(i)][f.ravel()].ravel())
        me.update()
        o=bpy.data.objects.new(name,me);coll.objects.link(o);o.rotation_mode='QUATERNION'
        if name.startswith('样机'):
            o.matrix_world=Matrix(data['car'])
        else:
            if boarding:
                o.matrix_world=Matrix(data['transforms']['361'][name.split(' · ')[0]])
                continue
            prev=None
            for fr,poses in data['transforms'].items():
                o.matrix_world=Matrix(poses[name.split(' · ')[0]])
                if prev is not None:o.rotation_quaternion.make_compatible(prev)
                prev=o.rotation_quaternion.copy()
                o.keyframe_insert('location',frame=int(fr)+49)
                o.keyframe_insert('rotation_quaternion',frame=int(fr)+49)
    if boarding:
        cabin=Matrix(data['transforms']['361']['Cabin'])
        for i,(x,y,power) in enumerate([(-1.884,.646,21.1),(.328,-.164,52.),(1.878,.0,31.)]):
            d=bpy.data.lights.new('233 · 桥头照明 '+str(i+1),'AREA')
            d.energy=power;d.color=(1.,.902,.783)
            d.shape='RECTANGLE';d.size=.526;d.size_y=1.674
            lamp=bpy.data.objects.new(d.name,d);coll.objects.link(lamp)
            lamp.matrix_world=cabin@Matrix.Translation((x,y,2.501 if i<2 else 2.202))
    return data,coll
