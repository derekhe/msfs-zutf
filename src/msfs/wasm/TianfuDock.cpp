// Tianfu stand guidance. Runs in the airport's lifetime, never outside the simulator.
// Reads the user aircraft only. Outputs are package-specific display variables.
// Reference position = MSFS parking centre, not a real nose-wheel stop computation.
#include <MSFS/MSFS.h>
#include <MSFS/MSFS_AirportContext.h>
#include <MSFS/MSFS_Vars.h>
struct Gate { int id; double lat,lon,e,n,heading; };
#include "Stands.h"

struct Indication { int id, state, metres, tenths, steer, bars, lamp; };
static int current=0;
static double elapsed=0.,clockSec=0.;
static FsAVarId inputs[4];
static FsUnitId degrees,boolean,number;
static FsLVarId outputs[7];
static const char* labels[]={"TFU_DGS_ID","TFU_DGS_STATE","TFU_DGS_M","TFU_DGS_T","TFU_DGS_STEER","TFU_DGS_BARS","TFU_DGS_LAMP"};
static const char* params[]={"PLANE LATITUDE","PLANE LONGITUDE","PLANE HEADING DEGREES TRUE","SIM ON GROUND"};
static double magnitude(double v){return v<0.?-v:v;}

static Indication evaluate(double lat,double lon,double hdg,bool ground) {
    Indication v={};
    if(!ground||lat<30.295||lat>30.335||lon<104.42||lon>104.465)return v;
    double best=1e8,dist=0,side=0;
    for(const Gate& p:stands) {
        double heading=magnitude(p.heading-hdg);
        if(heading>180.)heading=360.-heading;
        const bool lock=current==p.id;
        if(heading>(lock?43.:32.))continue;
        double x=(lon-p.lon)*96181.,y=(lat-p.lat)*110858.;
        double forward=x*p.e+y*p.n;
        // +cross points to the right of a taxiing aircraft looking toward the building.
        double cross=y*p.e-x*p.n;
        if(forward<(lock?-9.:-4.8)||forward>93.||magnitude(cross)>8.+(forward>0.?forward*.09:0.))continue;
        double score=magnitude(cross)*3.+magnitude(forward)*.4+heading*.272-(lock?4.5:0.);
        if(score>=best)continue;
        v.id=p.id;best=score;dist=forward;side=cross;
    }
    if(!v.id)return v;
    if(dist<-.76){v.state=4;return v;} // Beyond target.
    if(dist<.52){v.state=magnitude(side)<1.37?3:4;return v;}
    v.state=dist>18.?1:2;
    int dm=int(dist*10.+.5);
    v.metres=dm/10;v.tenths=dm%10;
    v.steer=(side>.43?-1:(side<-.43?1:0));
    v.bars=dist>12.?0:12-int(dist);
    v.lamp=(int(clockSec*2.)&1);
    return v;
}
static void publish(Indication v) {
    int values[]={v.id,v.state,v.metres,v.tenths,v.steer,v.bars,v.lamp};
    for(int j=0;j<7;++j)if(outputs[j]>=0)fsVarsLVarSet(outputs[j],number,values[j]);
    current=v.id;
}
extern "C" {
MSFS_CALLBACK bool AirportInit(FsWasmAirportContext*) {
    current=0;elapsed=.11;clockSec=0.;
    degrees=fsVarsGetUnitId("degrees");boolean=fsVarsGetUnitId("bool");number=fsVarsGetUnitId("number");
    for(int j=0;j<4;++j)inputs[j]=fsVarsGetAVarId(params[j]);
    for(int j=0;j<7;++j)outputs[j]=fsVarsRegisterLVar(labels[j]);
    publish({});
    return true;
}
MSFS_CALLBACK bool AirportUpdate(FsWasmAirportContext*,float dt) {
    if(!(dt>0.))return true;
    elapsed+=dt;clockSec+=dt;
    if(elapsed<.078)return true;
    elapsed=0.;
    double q[4]={};
    for(int j=0;j<4;++j) {
        if(inputs[j]<0)inputs[j]=fsVarsGetAVarId(params[j]);
        if(inputs[j]<0||fsVarsAVarGet(inputs[j],j==3?boolean:degrees,{},&q[j],FS_OBJECT_ID_USER_AIRCRAFT)!=FS_VAR_ERROR_NONE
           ||!__builtin_isfinite(q[j])){if(current)publish({});return true;}
    }
    auto output=evaluate(q[0],q[1],q[2],q[3]>.5);
    if(output.id||current)publish(output);
    return true;
}
MSFS_CALLBACK bool AirportKill(FsWasmAirportContext*) {
    publish({});return true;
}
}
