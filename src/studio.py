"""Make a local, portable copy of the gallery or the editable project.
No reference photography, browser state, tool binaries or live-session caches.
"""
from __future__ import annotations
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import argparse,hashlib,json,os,re
ROOT=Path(__file__).resolve().parents[1]
GUIDE='previews/天府机场.html'
STORE={'.png','.mp4','.npz','.blend','.zip','.jpg','.dds'}
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def collect(studio):
    validation=json.loads((ROOT/'docs/msfs_validation.json').read_text('utf8'))
    version=validation['build']['version']
    page=(ROOT/GUIDE).read_text('utf8')
    gallery=json.JSONDecoder().raw_decode(page.split('const data=',1)[1])[0]
    games=json.JSONDecoder().raw_decode(page.split('const book=',1)[1])[0]
    assert version==games['version'] and len(games['stands'])==208
    assert games.get('radioVersion',version)==json.loads((ROOT/'docs/radio_check.json').read_text('utf8'))['version']
    media={f for _,items in gallery for row in items for f in row[3:]}
    assert None not in media
    assert all(re.fullmatch(r'(views/)?[\w-]+\.(png|mp4)',f) for f in media)
    videos={k for k in media if k.endswith('.mp4')}
    receipt=json.loads((ROOT/'docs/films.json').read_text('utf8'))
    assert len(videos)==5 and videos==set(receipt)
    for name in videos:
        assert receipt[name]['sha256']==digest(ROOT/'previews'/name)
    paths={GUIDE,*('previews/'+f for f in media)}
    def include(folder,suffix=None):
        for f in (ROOT/folder).rglob('*'):
            if f.is_file() and '__pycache__' not in f.parts and (not suffix or f.suffix in suffix):
                paths.add(f.relative_to(ROOT).as_posix())
    for name in ('previews/Overflight_triptych.jpg','previews/ZUTF_Sequence.jpg'):
        if (ROOT/name).exists():paths.add(name)
    include('docs',{'.md','.json','.csv'})
    include('assets',{'.md'})
    if studio:
        paths.update(['README.md','MSFS2024/ZUTF.xml','ZUTF_Tianfu.blend','ZUTF_233_Demo.blend',
                      'ZUTF_Walkthrough.blend','ZUTF_Apron.blend'])
        package=f'ZUTF_MSFS2024_{version}.zip'
        assert digest(ROOT/package)==(ROOT/(package+'.sha256')).read_text('utf8').split()[0]
        paths.update([package,package+'.sha256'])
        include('src',{'.py','.html','.cjs','.cpp','.vcxproj','.ps1','.txt'})
        include('assets',{'.json','.png','.npz'})
        include('MSFS2024/PackageDefinitions')
        include('MSFS2024/PackageSources')
    else:
        paths.discard('docs/复建与移交.md')
    for name in paths:
        f=ROOT/name
        if not f.is_file() or f.resolve()!=f or not f.is_relative_to(ROOT):raise ValueError(name)
    return version,sorted(paths)
def export(studio):
    version,members=collect(studio)
    tag='Studio' if studio else 'Gallery'
    stem=f'ZUTF_{tag}_{version}'
    final=ROOT/(stem+'.zip')
    temp=ROOT/'work'/(stem+'.tmp')
    temp.parent.mkdir(exist_ok=True)
    receipts={}
    def add_data(z,name,content):
        blob=content.encode('utf8')
        z.writestr(stem+'/'+name,blob)
        receipts[name]=hashlib.sha256(blob).hexdigest()
    with ZipFile(temp,'w',compression=ZIP_DEFLATED,compresslevel=3) as z:
        for name in members:
            path=ROOT/name
            if name=='docs/使用说明.md':
                content=path.read_text('utf8')
                package=f'ZUTF_MSFS2024_{version}.zip'
                # The compiled installation archive replaces a second loose copy in Studio.
                section='本归档包含浏览器预览和检查记录。Blender 工程与安装包在完整版工程归档内。'
                if studio:
                    section='游戏用包见根目录的 ['+package+'](../'+package+')。'
                content=content.replace('游戏用包在 [MSFS2024/Packages](../MSFS2024/Packages) 下，目录名为',section+'游戏包目录名为')
                add_data(z,name,content)
                continue
            receipts[name]=digest(path)
            mode=ZIP_STORED if path.suffix.lower() in STORE else ZIP_DEFLATED
            z.write(path,stem+'/'+name,compress_type=mode,compresslevel=3 if mode==ZIP_DEFLATED else None)
        launch='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>天府机场</title><meta http-equiv="refresh" content="0;url=previews/天府机场.html"><a href="previews/天府机场.html">打开机场预览</a></html>'
        add_data(z,'打开预览.html',launch)
        manifest=''.join(h+'  '+name+'\n' for name,h in sorted(receipts.items()))
        z.writestr(stem+'/SHA256SUMS.txt',manifest.encode('utf8'))
    with ZipFile(temp,'r') as z:
        assert len(z.infolist())==len(receipts)+1
        assert z.read(stem+'/SHA256SUMS.txt').decode('utf8')==manifest
        for name,expected in receipts.items():
            with z.open(stem+'/'+name) as f:
                actual=hashlib.file_digest(f,'sha256').hexdigest()
            if actual!=expected:raise ValueError('archive validation: '+name)
    h=digest(temp)
    os.replace(temp,final)
    final.with_suffix('.zip.sha256').write_text(h+'  '+final.name+'\n','utf8')
    print(final.name,len(receipts),'verified members',final.stat().st_size,'bytes',h,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('modes',choices=('studio','gallery'),nargs='+')
    for mode in p.parse_args().modes:export(mode=='studio')
