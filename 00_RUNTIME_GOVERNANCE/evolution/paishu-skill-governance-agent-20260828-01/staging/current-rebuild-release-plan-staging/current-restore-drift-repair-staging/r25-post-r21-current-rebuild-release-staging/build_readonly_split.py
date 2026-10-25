#!/usr/bin/env python3
import hashlib,os,pathlib
root=pathlib.Path(__file__).resolve()
root=next(p for p in root.parents if (p/'scripts/final_release_check.sh').is_file())
src=root/'scripts/final_release_check.sh';data=src.read_bytes()
assert hashlib.sha256(data).hexdigest()=='0c5b7823cc44f4cef11cbd7b68f99023d05fcb99b47a8ae74cac5a5d49da50aa'
lines=data.decode().splitlines(True)
assert 'PAISHU_CLEANER_REPORT_PATH' in lines[548] and 'if [[ -n "$PACKAGE_NAME" ]]' in lines[593]
out=lines[:548]+['echo "cleanup_stage_excluded_by_readonly_split=1"\n']+lines[593:]
target=pathlib.Path(__file__).resolve().parent/'final_release_readonly_split.sh'
fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o755)
with os.fdopen(fd,'w') as f:f.writelines(out);f.flush();os.fsync(f.fileno())
