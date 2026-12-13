"""Review public paths and game service paths in a single Blender load."""
from pathlib import Path
import runpy,sys,json
root=Path(__file__).resolve().parents[1]
for arg,report in [('', 'route_check.json'),('--boarding','passenger_check.json')]:
    sys.argv=[__file__,'--',arg]
    runpy.run_path(str(root/'src/check_routes.py'),run_name='__main__')
    rows=json.loads((root/'docs'/report).read_text('utf8'))['routes']
    errors=[(t['route'],t['obstructionZones'],t['unsupportedZones'])for t in rows if t['obstructionZones'] or t['unsupportedZones']]
    print(report,len(rows),'errors',len(errors),errors[:6],flush=True)
    if errors:raise ValueError('Inspect the obstructed section before publication.')
