"""Expand a small set of hand-checked terminal trunks into individual journeys.
The path solver stays in the specified pier and on the specified level.
The only level changes are the escalators, lifts and APM in paths.py.
"""
from paths import *
from shapely.ops import substring
CACHE=ASSETS/'gate_walks.json'
def segment(main,route,k,localpoint,before):
    p=A(main[route-1]['points'])-Z*.41
    q=globalize(k,[localpoint])[0]
    j=np.argmin(np.linalg.norm(p-q,axis=1))
    assert np.linalg.norm(p[j]-q)<.002,(route,localpoint,p[j])
    return (p[:j+1]if before else p[j:]).round(4).tolist()
def spine(n):
    if n==211:return np.vstack([NORTH[:10],[[302.,485.],[327.,493.],[337.,519.]]])
    if n==229:return MIDDLE*[1,-1]
    if n==247:return np.vstack([SOUTH[:11],[[264.,-523.],[272.,-566.],[285.,-592.]]])
    if n<=117 or 201<=n<=216:return np.vstack([NORTH,[340.,604.],[369.,598.]])
    if n==118 or 119<=n<=127 or 217<=n<=229:return MIDDLE
    return np.vstack([SOUTH,[346.,-603.]])
def branches(main):
    # Control points along the domestic face at the central lightwell.
    domestic=A([(300,-128),(315,-95),(330,-73),(353,-39),(366,-37.9),(377,-37.86),
        (385,-39.28),(405,-48),(436,-49),(452,-43),(500,-29),(558,-19),(624,-24),(661,0)])
    jp=lambda r,k,a,b,f,before:segment(main,r,k,(a,b,f),before)
    west=jp(8,-1,300,-128,L3,True)
    rail=jp(13,-1,278,-105,L3,False)
    south=jp(5,-1,246,-316,L3,True)
    north_arrival=jp(11,-1,352,0,L2,False)
    east_arrival=jp(12,1,374,0,L2,False)
    gallery=jp(6,-1,266,-263,L4,True)
    for k in (-1,1):
        for num,(p,v,a,l)in anchors(k).items():
            code=int(num[:3])
            root=tn(k)
            def branch(mode,route,f,axis,trunk,detail,colour,arriving=False):
                gate=at_gate(k,num,f) if f!=L4 else flat([p-12*v,p-3.76*v],L4)
                target=A(gate[0])[:2]
                hub=local(k,A(trunk[-1 if not arriving else 0])[:2])
                line=LineString(axis)
                u=line.project(Point(hub));v0=line.project(Point(target))
                sub=substring(line,u,v0)
                coords=np.asarray(sub.coords)
                outline=[hub]
                for q in [*coords,target]:
                    if np.linalg.norm(q-outline[-1])>.151:outline.append(q)
                outline[-1]=target
                if len(outline)==1:outline=[hub,target]
                name=route+' · '+num+'   '+mode
                return dict(key=route+'_'+num,group=route+'  '+root+' · '+mode,mat=colour,title=name,leg=detail,gate=num,
                    axis=globalize(k,flat(outline,f)),trunk=trunk,bridge=globalize(k,gate),arrival=arriving)
            s=spine(code)
            if k>0:
                yield branch('国内出发','07',L3,s,globalize(1,start(1)),'T2 办票厅与安检 → L3 国内候机','routeN')
                yield branch('国内到达','08',L2,s,east_arrival,'到达廊 → T2 L2 行李提取 → B 区出口 → GTC','routeD',True)
            if k<0 and (code<=118 or code>=129):
                flag='，按国际模式开放时'if code>=129 else ''
                # The present operating mode reserves the south departure
                # gallery for domestic transfers. Do not cross the partition.
                if code<=118:yield branch('国际出发','09',L3,s,globalize(-1,start(-1)),'T1 国际办票及出境 → L3 候机','routeI')
                yield branch('国际到达','10',L2,s,north_arrival,'到达廊 → 入境 → 提取行李 → A1 → GTC'+flag,'routeA',True)
            if 119<=code<=145:
                corridor=domestic if code<=127 else [(300,-128),(316,-122),(339,-106)] if code==128 else SOUTH
                if code==129:corridor=[(246.,-316.),(245.,-271.),(266.,-246.),(286.,-226.),(300.,-216.)]
                prefix=west if code<=128 else south
                d='T2 国内办票及安检 → '+('地下捷运'if code<=128 else '空侧连廊')+' → T1 L3'
                yield branch('跨楼出发','11',L3,corridor,prefix,d,'routeC')
                rtrack=domestic if code<=127 else corridor if code==128 else np.vstack([[[278,-105],[300,-128]],SOUTH[4:]])
                yield branch('国内到达','12',L3,rtrack,rail,'T1 L3 国内侧 → 地下捷运 → T2 行李提取 → GTC','routeD',True)
            if 129<=code<=145:
                label='/'.join(str(int(v)-100)for v in num.split('/'))
                item=branch('转换层出发','13',L4,SOUTH,gallery,'T2 → 空侧连廊 → T1 L4 转换层，至候机区入口','routeC')
                item['gate']=label;item['title']='13 · '+label+'   转换层出发'
                yield item
                back=globalize(-1,flat([(266,-263),(260,-263)],L4)+flat([(260,-263),(266,-263),(266,-278)],L3))
                back+=jp(13,-1,246,-276,L3,False)
                up=branch('转换层到达','14',L4,SOUTH,back,'T1 L4 转换层 → 下至 L3 → 地下捷运 → T2 提取行李','routeD',True)
                up['gate']=label;up['title']='14 · '+label+'   转换层到达'
                yield up
    from levels import bus_data
    for k in (-1,1):
        for n,door,axis in bus_data(k):
            if n<27:
                trunk=jp(19,-1,328,85,L1,True)
                via=[[344.,92.],[354.,100.]]
            elif n<29:
                trunk=jp(7,-1,265,-263,L1,True)
                via=[[239.,-263.]]
            else:
                trunk=jp(4,1,329,84,L1,True)
                via=[[344.,91.],[354.,98.]] if n<=52 else [[337.,45.],[339.,12.],[339.,-63.],[347.,-98.]]
            landing=door+axis*6.98
            points=[trunk[-1]]+globalize(k,flat([*via,landing],L1))
            yield dict(key='15_'+str(n),group='15  '+tn(k)+' · 远机位',mat='routeI'if n<27 else 'routeN',title='15 · '+str(n)+'   候车登机',
                       leg='出发厅 → L1 远机位候车区，门位和室内线路按功能估计',gate=str(n),axis=points,trunk=trunk,
                       bridge=globalize(k,flat([landing,door+axis*2.27],L1)),arrival=False)
def planned(rows,cache):
    for data in rows:
        key=data['key']
        if key not in cache:raise KeyError(key)
        walk=cache[key]
        assert np.linalg.norm(A(walk[0])-data['axis'][0])<.003 and np.linalg.norm(A(walk[-1])-data['axis'][-1])<.003,key
        if data['arrival']:p=data['bridge'][::-1]+walk[::-1]+data['trunk']
        else:p=data['trunk']+walk+data['bridge']
        steps=data['leg'].split(' → ')
        if data['arrival']:steps.insert(0,data['gate'])
        else:steps.append(data['gate'])
        define(data['title'],data['group'],data['mat'],p,data['leg']+'。按照片及现场平面约束的模型步行示例，使用分区会调整。',steps)
        D.paths[-1]['gate']=data['gate']
        D.paths[-1]['branch']=key
def extend():
    if not CACHE.is_file():
        raise FileNotFoundError(f'Missing pedestrian network {CACHE}. Run src/access_routes.py, solve_walks.py in Blender and the route check before updating this asset.')
    planned(list(branches(D.paths[:21])),json.loads(CACHE.read_text('utf8')))
    # Keep the three frequently used single examples in sync with the full
    # network. Their prefix is unchanged so that re-solving is reproducible.
    for row,gate in [(4,'46'),(7,'27'),(19,'20')]:
        p=D.paths[row-1]
        branch=next(q for q in D.paths[21:]if q['branch']=='15_'+gate)
        p['points']=branch['points']
        p['steps'][-1]=gate+' 号候车口'
        p['description']=branch['description']
if __name__=='__main__':
    data=json.loads((ROOT/'docs/public_routes.json').read_text('utf8'))['routes'][:21]
    rows=list(branches(data))
    if '--join' in __import__('sys').argv:
        planned(rows,json.loads((WORK/'solved.json').read_text('utf8')))
        (WORK/'access_probe.json').write_text(json.dumps(dict(routes=D.paths),ensure_ascii=False),'utf8')
    else:
        (WORK/'requests.json').write_text(json.dumps({r['key']:r['axis']for r in rows},ensure_ascii=False),'utf8')
        print(len(rows),'gate journeys')
