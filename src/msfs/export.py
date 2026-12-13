"""Build a consistent set of airport, scenery and articulated boarding bridge sources.
Use after src/build.py. Only project-owned generated directories are replaced.
"""
import os,sys,tempfile
from pathlib import Path
import sdk,facility,scenery,articulation,projection,docking
from sdk import PROJECT,WORK
def publish(staging:Path,output:Path):
    root=PROJECT.resolve()
    backup=staging.parent/'previous'
    assert staging.resolve().is_relative_to(WORK.resolve()) and not backup.exists()
    relpaths=['ZUTF_ModelLib',articulation.SUBDIR,docking.SUBDIR,'Scene/Wasm','Scene/navigation_graph',
              'Scene/zutf-airport.xml','Scene/tfu-placement.xml']
    for rel in relpaths:
        dest=output/rel
        assert dest.resolve().is_relative_to(root) and dest.resolve()==root/'PackageSources'/rel
        assert (staging/rel).exists()
    existing=[];installed=[]
    try:
        for rel in relpaths:
            dest=output/rel
            dest.parent.mkdir(exist_ok=True,parents=True)
            if dest.exists():
                saved=backup/rel
                saved.parent.mkdir(exist_ok=True,parents=True)
                dest.rename(saved)
                existing.append((saved,dest))
            (staging/rel).rename(dest)
            installed.append((dest,staging/rel))
    except BaseException:
        for a,b in reversed(installed):a.rename(b)
        for a,b in reversed(existing):a.rename(b)
        raise
    print('Prior sources at',backup,flush=True)
def run():
    tmp=Path(tempfile.mkdtemp(dir=WORK,prefix='zutf-export-'))
    extras=[articulation.GROUP,docking.GROUP]
    stage=sdk.project(tmp,extra=extras)
    graph,S=facility.generate(stage,articulation.ID)
    import clearance
    if clearance.evaluate(graph,S):raise ValueError('Check equipment footprints')
    assert not articulation.test_poses()
    scenery.export(stage)
    projection.export(stage)
    articulation.export_bridge(stage)
    docking.export(stage,S)
    target=sdk.project(extra=extras)
    publish(stage,target)
    facility.export_report(S,articulation.ID)
if __name__=='__main__':run()
