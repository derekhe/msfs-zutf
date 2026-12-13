"""Create an install-ready local backup from the verified project output."""
from pathlib import Path
import json,zipfile,hashlib,os
ROOT=Path(__file__).resolve().parents[2]
def package():
    report=json.loads((ROOT/'docs/msfs_validation.json').read_text('utf8'))
    name=report['build']['package']
    version=report['build']['version']
    home=ROOT/'MSFS2024/Packages'/name
    manifest=json.loads((home/'manifest.json').read_text(encoding='utf-8-sig'))
    assert manifest['package_version']==version and not report['sdkReportedErrors']
    assert not report['resourcePaths']['absoluteOrEscapingPaths']
    files=sorted(f for f in home.rglob('*')if f.is_file())
    receipts={}
    for entry in (ROOT/'work/installed.sha256').read_text('utf-8-sig').splitlines():
        path,digest=entry.rsplit('=',1);receipts[path.lower()]=digest.lower()
    assert len(files)==len(receipts)==report['build']['layoutEntries']+2
    out=ROOT/('ZUTF_MSFS2024_'+version+'.zip')
    tmp=ROOT/'work'/(out.name+'.stage')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as archive:
        for f in files:
            assert not f.is_symlink()
            archive.write(f,f.relative_to(home.parent).as_posix())
    with zipfile.ZipFile(tmp)as archive:
        for f in files:
            key=f.relative_to(home).as_posix().lower()
            data=archive.read(f.relative_to(home.parent).as_posix())
            assert hashlib.sha256(data).hexdigest()==receipts[key],key
    tmp.replace(out)
    digest=hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_suffix('.zip.sha256').write_text(digest+'  '+out.name+'\n','utf8')
    print(out.name,len(files),'items',out.stat().st_size,'bytes, SHA256',digest)
if __name__=='__main__':package()
