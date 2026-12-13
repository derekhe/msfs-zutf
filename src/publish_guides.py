"""Promote the reopened Blender copies, keeping previous files separately under work."""
from pathlib import Path
import os,shutil,json,tempfile
ROOT=Path(__file__).resolve().parents[1]
work=ROOT/'work'
source=work/'with_guides'
docs=ROOT/'docs'
expected={'ZUTF_Tianfu':1,'ZUTF_Apron':3,'ZUTF_Walkthrough':21,'ZUTF_233_Demo':1}
def publish():
    entries={}
    for label,scenes in expected.items():
        f=source/(label+'.blend');dst=ROOT/f.name
        if not (dst.is_file() and f.is_file() and dst.resolve()==dst and f.resolve()==f):
            raise FileNotFoundError(label)
        proof=json.loads(f.with_suffix('.json').read_text('utf8'))
        assert proof['scenes']==scenes and proof['bytes']==f.stat().st_size
        assert '使用说明.md' in proof['documents'] and proof['packedImages']>0
        assert abs(proof['bytes']-dst.stat().st_size)<8_000_000
        assert f.stat().st_mtime>dst.stat().st_mtime
        entries[f.name]=proof
    report=json.loads((docs/'blender_validation.json').read_text('utf8'))
    specs=entries['ZUTF_Tianfu.blend']
    assert specs['meshes']==report['meshes'] and specs['packedImages']==len(report['packedImages'])
    assert '镜头索引.md' in specs['documents']
    report['bytes']=specs['bytes'];report['embeddedNotes']=specs['documents'];report['materials']=specs['materials']
    backup=Path(tempfile.mkdtemp(dir=work,prefix='prior_guides_'))
    for name in entries:
        shutil.copy2(ROOT/name,backup/name)
    changed=[]
    try:
        for name in entries:
            os.replace(source/name,ROOT/name)
            changed.append(name)
        (docs/'native_handoff.json').write_text(json.dumps(entries,indent=2,ensure_ascii=False),'utf8')
        (docs/'blender_validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    except BaseException:
        for name in reversed(changed):
            os.replace(ROOT/name,source/name)
            shutil.copy2(backup/name,ROOT/name)
        raise
    print('Updated',len(changed),'Blender projects. Previous files retained in',backup)
if __name__=='__main__':publish()

