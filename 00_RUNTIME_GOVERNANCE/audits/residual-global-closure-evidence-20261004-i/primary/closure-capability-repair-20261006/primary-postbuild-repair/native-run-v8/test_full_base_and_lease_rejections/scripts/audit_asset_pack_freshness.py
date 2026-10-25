import sys,json
from pathlib import Path
if Path('fail.flag').exists():
 print('synthetic failure',file=sys.stderr);sys.exit(1)
print(json.dumps({'synthetic':True,'argv':sys.argv[1:]}))
