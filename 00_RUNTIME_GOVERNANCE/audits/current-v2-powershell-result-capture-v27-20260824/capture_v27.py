#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,subprocess,zipfile
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-powershell-result-capture-v27-20260824';V26=AUD/'current-v2-powershell-utf16-rebind-v26-20260824/POWERSHELL-UTF16-NODE-LOOKUP-COMBINED-BLOCKER.json';V25=AUD/'current-v2-source10-rhs-shape-v25-20260824/POWERSHELL-RHS-SHAPE-PARSER-COMBINED-BLOCKER.json';SETS=AUD/'current-v2-credential-field-rebase-v23-20260824/EXACT31-SECURE-RESOLUTION-SETS.json';INDEX=AUD/'current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip';PWSH=Path('/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh');RECEIPT=ROOT/'POWERSHELL-PARSER-RESULT-RECEIPT.json'
EXPECTED={'v26':'4a90f3a4182516d0d75b6882c8889300e1852707b091d7bd1bd6d13263a2657b','v25':'ad9f3b9b5bcb823bf8eda2c75859c12c11dcbc965fcc6e45e1e0c1a68bd2fb67','sets':'0e904e97265c0e0a813a7ec5c09a0304226c0f12c70474518809ce4e24e2f358','idx':'7ea35277814bb228bc7831968a394dad69552d6fda6887d156af35124060f6b7','zip':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55','pw':'d65c4f44f380fd64dc98d41f45eb6d83e79c00ba63706abfe6cedfca9ee385f2'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def main():
 for p,k in ((V26,'v26'),(V25,'v25'),(SETS,'sets'),(INDEX,'idx'),(ZIP,'zip'),(PWSH,'pw')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 sets=json.loads(SETS.read_text());target=next(t for t in sets['source_targets'] if t['language']=='ps1');rid=target['record_ids'][0];loc=next(r for r in json.loads(INDEX.read_text())['locators'] if r['record_id_sha256']==rid)
 with zipfile.ZipFile(ZIP) as z:names={shab(n.encode()):n for n in z.namelist()}
 source=PROJECT/names[loc['member_path_sha256']].split('/',1)[1];text=source.read_text();hits=[m for m in ASSIGN.finditer(text) if shab(m.group(2).encode())==loc['value_sha256']]
 if len(hits)!=1:raise RuntimeError('ps record drift')
 start_char=hits[0].start(2);end_char=hits[0].end(2);start_u16=len(text[:start_char].encode('utf-16-le'))//2;end_u16=len(text[:end_char].encode('utf-16-le'))//2;extent_hash=shab(canon([start_u16,end_u16]));script='param($p,$o)$t=$null;$e=$null;$a=[System.Management.Automation.Language.Parser]::ParseFile($p,[ref]$t,[ref]$e);if($e.Count){exit 2};$n=$a.FindAll({param($x)$x.Extent.StartOffset -le [int]$o -and $x.Extent.EndOffset -gt [int]$o},$true)|Sort-Object { $_.Extent.EndOffset-$_.Extent.StartOffset }|Select-Object -First 1;if($null -eq $n){exit 3};[pscustomobject]@{node=$n.GetType().Name;parent=if($null -eq $n.Parent){"None"}else{$n.Parent.GetType().Name}}|ConvertTo-Json -Compress';argv=[str(PWSH),'-NoLogo','-NoProfile','-NonInteractive','-Command',script,str(source),str(start_u16)];tokenized=['<PWSH>','-NoLogo','-NoProfile','-NonInteractive','-Command','<V26_COMMAND>','<SOURCE>',str(start_u16)];env=os.environ.copy();base='/private/tmp/paishu-powershell-parser-v7.6.5/xdg-v26';env.update({'XDG_CONFIG_HOME':base+'/config','XDG_DATA_HOME':base+'/data','XDG_CACHE_HOME':base+'/cache'});r=subprocess.run(argv,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 parsed=None
 try:parsed=json.loads(r.stdout)
 except Exception:pass
 receipt={'schema_version':'paishu-rule-governor/powershell-parser-result-receipt-v1','parser_sha256':EXPECTED['pw'],'parser_version':'7.6.5','architecture':'Arm64','argv_sha256':shab(canon(tokenized)),'source_path_sha256':shab(str(source).encode()),'source_sha256':sha(source),'extent_sha256':extent_hash,'return_code':r.returncode,'stdout_sha256':shab(r.stdout),'stdout_bytes':len(r.stdout),'stderr_sha256':shab(r.stderr),'stderr_bytes':len(r.stderr),'parse_error_count':0 if r.returncode in {0,3} else ('at_least_one_not_emitted' if r.returncode==2 else None),'parse_error_id_hashes':[],'token_count':None,'ast_root_type':None,'containing_count':1 if r.returncode==0 and parsed else (0 if r.returncode==3 else None),'unique_node':bool(r.returncode==0 and parsed),'node_type':parsed.get('node') if parsed else None,'parent_type':parsed.get('parent') if parsed else None,'raw_output_emitted':False,'run_count':1,'retry_count':0};fd=os.open(RECEIPT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(receipt));os.fsync(fd)
 finally:os.close(fd)
 if r.returncode==0 and parsed:status='PS_NODE_UNIQUE_PASS';name='POWERSHELL-PARSER-UNIQUE-NODE-RECEIPT.json'
 elif r.returncode==2:status='SOURCE_PARSE_BLOCKED';name='POWERSHELL-SOURCE-PARSE-COMBINED-BLOCKER.json'
 elif r.returncode==3:status='EXTENT_BLOCKED';name='POWERSHELL-EXTENT-COMBINED-BLOCKER.json'
 elif r.returncode!=0 and (b'param' in r.stderr.lower() or b'argument' in r.stderr.lower()):status='INVOCATION_CORRECTION_ONLY';name='POWERSHELL-INVOCATION-CORRECTION-PROPOSAL.json'
 else:status='MANUAL_CHECK';name='POWERSHELL-PARSER-MANUAL-BLOCKER.json'
 out={'schema_version':'paishu-rule-governor/powershell-parser-result-decision-v1','status':status,'result_receipt_sha256':sha(RECEIPT),'mutation_authority':False,'raw_output_emitted':False};op=ROOT/name;op.write_bytes(canon(out));os.chmod(op,0o600);print(json.dumps({'ok':status=='PS_NODE_UNIQUE_PASS','result_receipt_sha256':sha(RECEIPT),'decision_sha256':sha(op),'status':status,'return_code':r.returncode,'parse_error_count':receipt['parse_error_count'],'containing_count':receipt['containing_count'],'unique_node':receipt['unique_node'],'node_type':receipt['node_type'],'parent_type':receipt['parent_type'],'raw_output_emitted':False},sort_keys=True));return 0 if status=='PS_NODE_UNIQUE_PASS' else 2
if __name__=='__main__':raise SystemExit(main())
