"""Separate passenger gates, bridge groups and aircraft stands."""
from pathlib import Path
import json
spec=json.loads((Path(__file__).resolve().parents[1]/'assets/stand_types.json').read_text('utf8'))
CLASS={i:float(size)for size,items in spec['stand_classes'].items()for i in items}
TWIN=set(spec['twin_only'])
PAIRS=set(spec['twin_numbers'])
MARS=set(spec['parent_with_alternates'])
DISPLAY=set(spec['paired_sign'])
USES={i:name for name,items in spec['other_uses'].items()for i in items}
def split(label):
    label=str(label)
    return (int(label[:-1]),'GATE_'+label[-1]) if label.endswith(('L','R')) else (int(label),'NONE')
def identifier(el,number='number'):
    suffix=el.get('suffix','NONE')
    return el.get(number)+('' if suffix=='NONE' else suffix[-1])
def mapping(group):
    root=group[:3];n=int(root)
    if n in TWIN:return [root+'L',root+'R']
    if n in PAIRS:return group.split('/')
    return [root]
def placard(group):
    n=int(group[:3])
    if n in DISPLAY:return [str(n),str(n)+'R']
    return mapping(group)
def span(label):
    n,suf=split(label)
    return CLASS.get(n,36.) if suf=='NONE' else 36.
# At split heads turn the adjacent bridge toward its own aircraft already
# when parked, keeping the other lead-in and stand display unobstructed.
STOW_YAW={(108,'GATE_R'):26.,(121,'NONE'):21.,(140,'NONE'):29.,(203,'NONE'):25.}
def stowed_axis(stand):
    import math,numpy as np
    deg=STOW_YAW.get((stand['number'],stand['suffix']),0.)
    a=math.radians(deg);v=stand['axis']
    return math.cos(a)*v+math.sin(a)*np.array([-v[1],v[0]])
def usage(label):
    n,suf=split(label)
    return USES.get(n,'bridge' if 101<=n<=145 or 201<=n<=252 else 'remote')
