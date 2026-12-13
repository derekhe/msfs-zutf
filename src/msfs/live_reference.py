"""Read the reference point actually resolved by the installed facility DB."""
from live_check import *
def main():
    h=connect(9)
    try:
        request(h,['OPEN AIRPORT','LATITUDE','LONGITUDE','ALTITUDE','MAGVAR','CLOSE AIRPORT'],82)
        for ty,b in messages(h,18):
            if ty==1:print('SDK',struct.unpack_from('<III',b,12))
            if ty==28 and struct.unpack_from('<I',b,12)[0]==82:
                data=dict(zip(['lat','lon','alt','magvar'],struct.unpack_from('<dddf',b,40)))
                print(data)
                (ROOT/'work/live_ref.json').write_text(json.dumps(data),'utf8')
                return
        sys.exit(2)
    finally:close(h)
if __name__=='__main__':main()
