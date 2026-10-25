#!/usr/bin/env python3
import hashlib,json,math,os,re,zipfile
from pathlib import Path
ROOT=Path(__file__).parent;ZIP=ROOT/'temp-current-v2/PAISHU-Codex-Current.zip';ROT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/CREDENTIAL-ROTATION-REQUEST.json')
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|<[^>]+>|\$\{|\$[A-Z_]+|not[-_]?a[-_]?real)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv|system\.getenv)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$')
def shab(b):return hashlib.sha256(b).hexdigest()
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def ent(s):
 if not s:return 0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def main():
 rot=json.loads(ROT.read_text());rph=shab(rot['member_path'].encode());rvh=rot['value_sha256'];bad=[];safe=rotation=0
 with zipfile.ZipFile(ZIP) as z:
  for info in z.infolist():
   if info.is_dir():continue
   data=z.read(info.filename)
   if b'\0' in data:continue
   try:text=data.decode()
   except:continue
   for ordinal,(kind,value,m) in enumerate(sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())):
    ph=shab(info.filename.encode());vh=shab(value.encode());ctx=text[max(0,m.start()-180):min(len(text),m.end()+180)];v=value.strip('"\'` ,;');high=len(v)>=20 and ent(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or '') is not None
    if ph==rph and vh==rvh:rotation+=1;continue
    ok=(kind!='private_key' and (PLACE.search(v) or ENV.search(v) or CODE.fullmatch(v) or (not high and (re.search(r'(?i)(example|sample|placeholder|replace|dummy|fake|fixture|mock)',ctx) or '```' in ctx))))
    if ok:safe+=1
    else:bad.append({'record_id_sha256':shab(canon([ph,shab(data),kind,ordinal,shab(ctx.encode()),vh])),'member_path_sha256':ph,'member_sha256':shab(data),'pattern_class':kind,'ordinal':ordinal,'value_sha256':vh,'context_sha256':shab(ctx.encode()),'risk':'private_key' if kind=='private_key' else ('high_entropy' if high else 'insufficient'),'raw_values_included':False})
 out={'schema_version':'paishu/package-final-unresolved-capture-v1','zip_sha256':shab(ZIP.read_bytes()),'safe_count':safe,'rotation_bound_count':rotation,'unresolved_count':len(bad),'unresolved':bad,'record_set_digest':shab(canon(bad)),'raw_values_emitted':False,'scan_count':1};p=ROOT/'PACKAGE-FINAL-UNRESOLVED-RECEIPT.json';p.write_bytes(canon(out));os.chmod(p,0o600);print(json.dumps({'receipt_sha256':shab(p.read_bytes()),'safe_count':safe,'rotation_bound_count':rotation,'unresolved_count':len(bad),'risk_counts':{x:sum(r['risk']==x for r in bad) for x in ('private_key','high_entropy','insufficient')}},sort_keys=True))
if __name__=='__main__':main()
