"""在 Blender 文本编辑器中改下面的编号，按 Alt+P。脚本随模型提供，不会自动运行。
使用三位登机口号，如 233。两位数可以选 48 这样的远机位，或 29–45 转换层。
同一组口可用任一编号检索。留空 MODE 可同时比较该组不同客流。
查看全部主线可用 GATE="主线"，主线编号填入 MODE。GATE="" 隐藏整个展示层。
"""
GATE = '233'
MODE = '国内出发'  # 可填 国内到达、国际出发、国际到达、转换层出发、转换层到达、候车登机 等

import bpy
def display_route(gate,mode=''):
    gate,mode=str(gate).strip(),str(mode).strip()
    layer=bpy.context.view_layer
    parent=next(c for c in layer.layer_collection.children if c.name.startswith('08  公共旅客动线'))
    curves=list(parent.collection.all_objects)
    selected=[]
    if gate:
        for ob in curves:
            group=ob.get('登机口组','').split('/')
            if gate=='主线':
                if '分支编号' not in ob and (not mode or ob.name.split()[0]==mode.zfill(2)):selected.append(ob)
            elif gate in group and mode in ob.name:selected.append(ob)
        if not selected:
            options=[o.name for o in curves if gate in o.get('登机口组','').split('/')]
            raise ValueError('请核对编号和方向。该组可选路线 '+('、'.join(options) or '无'))
    parent.hide_viewport=False
    for child in parent.children:child.hide_viewport=False
    layer.update()
    for ob in curves:ob.hide_set(ob not in selected)
    parent.hide_viewport=not bool(gate)
    if selected:layer.objects.active=selected[0]
    for ob in selected:print(ob.name,ob['说明'])
    return selected
if __name__=='__main__':display_route(GATE,MODE)
