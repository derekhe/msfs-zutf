"""Verify saved camera actions and render first-person samples after reopening."""
import json,bpy,sys,os
import numpy as np
from pathlib import Path
from mathutils import Euler
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'src'))
from render import gpu
tracks=json.loads((BASE/'work/walk_keys.json').read_text('utf8'))
items=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def validate():
    report={}
    assert len(bpy.data.scenes)==len(tracks)==21,[s.name for s in bpy.data.scenes]
    start=bpy.context.scene
    assert start.name.startswith('03 ')
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
    seen=0
    for r in tracks:
        n=r['name']
        s=bpy.data.scenes[n];ob=s.camera
        targets=[node.scene for node in s.compositing_node_group.nodes if node.type=='R_LAYERS']
        assert targets==[s],(n,'compositor uses',targets)
        assert s.frame_end==r['end'] and s.render.fps==24 and ob and len(s.objects)>850
        assert [(m.frame,m.name)for m in sorted(s.timeline_markers,key=lambda x:x.frame)]==[tuple(x)for x in r['markers']]
        f=np.asarray(r['keys'])
        curves=ob.animation_data.action.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves
        for fc in curves:
            i=fc.array_index
            if fc.data_path=='rotation_euler' and i==1:continue
            j=i+1 if fc.data_path=='location' else 4 if i==0 else 5
            a=np.empty(2*len(fc.keyframe_points),np.float32)
            fc.keyframe_points.foreach_get('co',a)
            error=np.abs(a.reshape(-1,2)-f[:,[0,j]])
            assert error.max()<.0003,(n,j,error.max())
        seen+=len(f)
        # Test the loaded action, including each vertical transition.
        samples=sorted(set([0,len(f)-1,len(f)//2]+[int(np.argmin(abs(f[:,0]-i)))for i,label in r['markers']]))
        for ix in samples:
            row=f[ix]
            for c in curves:
                j=c.array_index
                val=row[j+1] if c.data_path=='location' else row[4] if j==0 else 0. if j==1 else row[5]
                assert abs(c.evaluate(row[0])-val)<.0003,(n,c.data_path,row[0],val)
        report[n]={'frames':s.frame_end,'samples':len(f),'cuts':sum(1 for _,m in r['markers']if m.startswith(('电梯','捷运')))}
    print(len(report),'walks',seen,'keyed positions verified',flush=True)
    (BASE/'docs/walk_validation.json').write_text(json.dumps(dict(active=start.name,positions=seen,routes=report),indent=2,ensure_ascii=False),'utf8')
def render(items):
    out=BASE/'work'
    width=int(os.environ.get('TFU_WALK_W','832'))
    for item in items:
        route,num=item.split('_')
        s=bpy.data.scenes[tracks[int(route)-1]['name']]
        bpy.context.window.scene=s
        gpu(s)
        s.frame_set(int(num))
        s.render.resolution_x=width;s.render.resolution_y=round(width*9/16)
        s.cycles.samples=int(os.environ.get('TFU_WALK_SPP','7'))
        s.cycles.adaptive_threshold=.094
        s.render.use_persistent_data=True
        s.render.filepath=str(out/('walk_'+item+'.png'))
        print('Viewing',item,s.camera.name,s.camera.location[:],flush=True)
        bpy.ops.render.render(scene=s.name,write_still=True)
if '--skip' not in items:validate()
if items:render([i for i in items if not i.startswith('--')])
