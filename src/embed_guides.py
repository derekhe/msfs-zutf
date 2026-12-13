"""Refresh embedded UTF-8 guides in independent staged Blender copies without touching originals."""
from pathlib import Path
import bpy,sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'work/with_guides'
DEST.mkdir(parents=True,exist_ok=True)
docs=ROOT/'docs'
def stamp():
    images=sorted((i.name,*i.size,i.packed_file.size) for i in bpy.data.images if i.source=='FILE')
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
    sets={
      'scenes':sorted((s.name,s.frame_current,s.frame_start,s.frame_end,s.camera.name,len(s.objects),len(s.timeline_markers)) for s in bpy.data.scenes),
      'meshes':sorted((m.name,len(m.vertices),len(m.polygons)) for m in bpy.data.meshes if m.users),
      'materials':sorted(m.name for m in bpy.data.materials if m.users),
      'tracks':sorted((a.name,len(a.slots))for a in bpy.data.actions if a.users),
      'images':images,
      'active':bpy.context.scene.name
    }
    return dict(nativeStructure=hashlib.sha256(json.dumps(sets).encode()).hexdigest(),packedImages=len(images),
        materials=len(sets['materials']),scenes=len(sets['scenes']),active=sets['active'],meshes=len(sets['meshes']),actions=len(sets['tracks']))
def write(name,value):
    t=bpy.data.texts.get(name)or bpy.data.texts.new(name)
    t.clear();t.write(value);t.cursor_set(0)
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
def one(name):
    filename=name+'.blend'
    print('OPEN',name,flush=True)
    read(ROOT/filename)
    if name!='ZUTF_Apron':
        sys.path.insert(0,str(ROOT/'src'))
        import arrival_soffit
        arrival_soffit.finish()
    before=stamp()
    names=['使用说明.md']+[f for f in ['资料与精度.md','现场对照记录.md'] if f in bpy.data.texts]
    if name=='ZUTF_Tianfu':names+=['镜头索引.md']
    if name=='ZUTF_Apron':
        names+=['MSFS机位和通信.md']
        write('机坪观察 · 阅读我',"""机坪观察  /  ZUTF 0.10.3

01 白天、02 夜景
两个场景各有 457 个机位视角。输入同一个帧号，按 F12 渲染对照。默认 233。
108L、137L 用 108、137。108R、137R 用 1108、1137。
近机位帧号加 2000、4000、6000 可查看修正、停止、越位。
例 233、2233、4233、6233。两个静态场景的相邻帧不代表连续运动。

03 233 进位
按空格播放或拖动时间轴。飞行模拟器使用的机场 WASM 模块接收假设的飞机位置。
屏幕灯段由 SDK 工程 XML 和 glTF 组件复现。每秒采样 12 次，按 24 帧回放。
第 94 帧显示 STOP，104 帧后保持静止。

这里使用 Blender 的天空、机坪地面及光照，没有风挡和实时车辆调度，仅供模拟观察。
换乘、机位和游戏操作见同一文本编辑器内的《使用说明.md》和《MSFS机位和通信.md》。
""")
    for p in names:write(p,(docs/p).read_text('utf8'))
    dest=DEST/filename
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False,copy=True)
    read(dest)
    after=stamp()
    if before!=after:raise ValueError((name,before,after))
    for p in names:assert bpy.data.texts[p].as_string().strip()==(docs/p).read_text('utf8').strip(),p
    result=dict(**after,bytes=dest.stat().st_size,documents=sorted(x.name for x in bpy.data.texts))
    print('READY',filename,result['bytes'],after['active'],flush=True)
    return result
if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:]
    allowed=('ZUTF_Tianfu','ZUTF_Apron','ZUTF_233_Demo','ZUTF_Walkthrough')
    assert all(n in allowed for n in names)
    for name in names or allowed:
        result=one(name)
        (DEST/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
