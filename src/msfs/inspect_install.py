"""Run together for one read-only inspection of a running simulator.
Uses the local SDK and a finite timeout. Never starts a flight or changes camera state.
"""
import time,sys,argparse
from live_check import connect,close,inspect,ROOT
from live_reference import main as reference
from ground_readback import query_network,analyse
import stand_readback
def run(seconds):
    deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        h=connect(max(2,deadline-time.monotonic()))
        try:
            v=inspect(h,seconds=min(60,max(15,deadline-time.monotonic())))
        finally:close(h)
        if v and v.get('counts',{}).get('N_TAXI_PARKINGS',0)>0 and v.get('readback',{}).get('parking',0)>0:break
        if time.monotonic()+9>deadline:raise TimeoutError('Waiting for the facilities service')
        time.sleep(9)
    else:raise TimeoutError('Simulator not ready')
    reference()
    h=connect(9)
    try:
        network=query_network(h)
        if not network:raise RuntimeError('No ZUTF ground records')
        screens=stand_readback.query_displays(h)
    finally:close(h)
    analyse(network)
    if screens:stand_readback.analyse(screens)
    if any(v['differences'].values()) or v['exceptions'] or not screens:raise SystemExit(2)
    print('Read-only inspection complete',v.get('installedVersion'),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--wait',type=int,default=40)
    run(ap.parse_args().wait)
