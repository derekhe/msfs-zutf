"""Shared, non-destructive Cycles setup for animated studies, on an in-memory copy."""
import bpy, os
from mathutils import Vector
from render import gpu
def freeze(s,frame):
    # Capture ALL animated channels at the lighting study, not only sun and sky.
    # Otherwise the camera marker timeline changes time of day mid-shot.
    s.frame_set(frame)
    all_ids=[s,s.world,s.world.node_tree,*bpy.data.lights,*bpy.data.objects,
             *bpy.data.materials,*bpy.data.node_groups,
             *(m.node_tree for m in bpy.data.materials if m.node_tree)]
    for owner in all_ids:
        if owner.animation_data:owner.animation_data_clear()
    for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
    s.render.use_persistent_data=True
    s.render.fps=24
    s.render.fps_base=1.
    gpu()
    bpy.context.view_layer.update()
def camera(s,name,p,q,focal=32.):
    cam=bpy.data.cameras.new(name);cam.lens=focal;cam.sensor_width=36
    cam.clip_end=30000.;cam.clip_start=.1
    ob=bpy.data.objects.new(name,cam)
    s.collection.objects.link(ob)
    ob.location=p
    ob.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    s.camera=ob
    return ob
