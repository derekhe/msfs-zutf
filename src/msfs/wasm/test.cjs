// Run the compiled airport module in WebAssembly with simulated read-only aircraft inputs.
const fs=require('node:fs'),path=require('node:path'),base=path.resolve(__dirname,'../../../');
const input=(file)=>fs.readFileSync(path.join(base,'work/wasm',file));
const stations=JSON.parse(input('gates.json'));
const assert=require('node:assert/strict'),crypto=require('node:crypto');
const binary=input('TianfuDock.wasm');
const api=new WebAssembly.Module(binary);
// A permissive host stub used to hide a loader failure on entering ZUTF.
// Check the actual import surface *before* providing any synthetic inputs.
const imports=WebAssembly.Module.imports(api).map(x=>x.module+'.'+x.name+':'+x.kind).sort();
const expected=['env.fsVarsGetUnitId','env.fsVarsGetAVarId','env.fsVarsRegisterLVar',
  'env.fsVarsLVarSet','env.fsVarsAVarGet','wasi_snapshot_preview1.commit_pages'];
assert.deepEqual(imports,expected.map(x=>x+':function').sort(),'Unexpected MSFS airport WASM imports');
const digest=crypto.createHash('sha256').update(binary).digest('hex');
let inst,vars=[],ids=[],out={},flight={},checks=0,errors=[];
function text(p){let bytes=Buffer.from(inst.exports.memory.buffer); return bytes.toString('utf8',p,bytes.indexOf(0,p));}
const env={
  fsVarsGetUnitId(p){return 1;},
  fsVarsGetAVarId(p){return vars.push(text(p))-1;},
  fsVarsRegisterLVar(p){return ids.push(text(p))-1;},
  fsVarsLVarSet(id,u,v){out[ids[id]]=v;return 0;},
  fsVarsAVarGet(id,unit,args,p,who){
    if(who!==0||!(vars[id] in flight)) throw Error('Input '+id);
    new DataView(inst.exports.memory.buffer).setFloat64(p,flight[vars[id]],true);
    return 0;
  },
};
inst=new WebAssembly.Instance(api,{env,wasi_snapshot_preview1:{commit_pages(){return 0}}});
const mod=inst.exports;
for(const key of ['AirportInit','AirportUpdate','AirportKill','__wasm_call_ctors','GetSimConnectVersion','GetExtensionVersion','GetExtensionVersionBuffer'])
  assert.equal(typeof mod[key],'function',key);
mod.__wasm_call_ctors();
assert.equal(mod.AirportInit(0),1);
function trial(g,dist,s,hdg,ground,dt=.11){
  flight={'PLANE LATITUDE':g.lat+(dist*g.n+s*g.e)/110858,'PLANE LONGITUDE':g.lon+(dist*g.e-s*g.n)/96181,
    'PLANE HEADING DEGREES TRUE':(g.heading+hdg+360)%360,'SIM ON GROUND':ground};
  mod.AirportUpdate(0,dt);
}
for(const [k,g] of Object.entries(stations)){
  for(let [d,s,hdg,ground,state,steer] of [[40,0,0,0,0,0],[43,0,0,1,1,0],[17.7,-2,0,1,2,1],[9.4,1,0,1,2,-1],[1.35,0,0,1,2,0],[.23,.057,0,1,3,0],[-2,0,0,1,4,0],[5,0,180,1,0,0]]){
    trial(g,d,s,hdg,ground);checks++;
    if(out.TFU_DGS_ID!==(state?g.id:0)||out.TFU_DGS_STATE!==state||out.TFU_DGS_STEER!==steer) errors.push([k,d,out.TFU_DGS_ID,out.TFU_DGS_STATE,steer]);
  }
}
if(process.argv.includes('--views')){
  const views={};
  for(const [k,g] of Object.entries(stations)){
    views[k]=[];
    for(const [d,s] of [[17.7,0],[9.4,1],[.23,.057],[-2,0]]){
      trial(g,d,s,0,1);
      if(out.TFU_DGS_ID!==g.id) throw Error('Gate not selected '+k);
      views[k].push({distance:d,offset:s,values:{...out}});
    }
  }
  fs.writeFileSync(path.join(base,'work/dgs_samples.json'),JSON.stringify(views));
}
if(process.argv.includes('--replay')||process.argv.includes('--views')){
  // One frame per simulated 1/12 s. The offline exhibit plays at 24 fps.
  const g=stations['233'],samples=[];
  trial(g,50,0,0,0);
  for(let i=0;i<120;i++){
    const t=Math.min(1,i/103),x=(1-t)**1.55,d=17.7*x,s=.89*x*x;
    const h=Math.atan(-2*.89*x/17.7)*180/Math.PI;
    trial(g,d,s,h,1,1/12);
    if(out.TFU_DGS_ID!==g.id||out.TFU_DGS_STATE!==(d<.52?3:2))throw Error('Replay state '+i);
    if(out.TFU_DGS_STEER!==(s>.43?-1:0))throw Error('Replay side '+i);
    samples.push({distance:d,offset:s,heading:h,values:{...out}});
  }
  fs.writeFileSync(path.join(base,'work/dgs_run.json'),JSON.stringify(samples));
}
assert.equal(mod.AirportKill(0),1);
if(Object.values(out).some(Boolean))throw Error('Shutdown');
const report={test:'MSFS airport WASM in a local host with synthetic aircraft positions',moduleSHA256:digest,imports,gates:Object.keys(stations).length,checks,errors};
console.log(checks,errors.length,errors.slice(0,4));
fs.writeFileSync(path.join(base,'docs/dock_test.json'),JSON.stringify(report,null,2));
if(errors.length)process.exitCode=1;
