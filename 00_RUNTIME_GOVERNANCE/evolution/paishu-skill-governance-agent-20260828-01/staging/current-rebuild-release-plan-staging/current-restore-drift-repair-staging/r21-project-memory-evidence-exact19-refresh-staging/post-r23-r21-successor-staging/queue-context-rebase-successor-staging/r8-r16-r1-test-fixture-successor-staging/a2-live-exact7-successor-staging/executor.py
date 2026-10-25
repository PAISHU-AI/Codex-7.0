#!/usr/bin/env python3
import argparse,hashlib,json,pathlib,stat,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
def inspect():
    p=subprocess.run([sys.executable,'-B',str(here/'INSPECT.py')],check=True,capture_output=True,text=True)
    return json.loads(p.stdout)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('command',choices=['inspect','apply']); a=ap.parse_args()
    if a.command=='inspect': print(json.dumps(inspect(),sort_keys=True)); return 0
    print(json.dumps({'state':'WAITING_APPROVAL','error_code':'A2_AUTHORITY_AND_PLATFORM_PERMISSION_REQUIRED','mutation_performed':False},sort_keys=True)); return 3
if __name__=='__main__': raise SystemExit(main())
