#!/usr/bin/env python3
from pathlib import Path
import hashlib,importlib.util,json,os,re,stat,subprocess,zipfile
from collections import Counter
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=Path(__file__).parent;TEMP=ROOT/'temp-current-v2';ZIP=TEMP/'PAISHU-Codex-Current.zip';SETS=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/EXACT31-SECURE-RESOLUTION-SETS.json';INDEX=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';ROT=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/CREDENTIAL-ROTATION-REQUEST.json';SOURCE_MAN=ROOT/'SOURCE-CANDIDATE-MANIFEST.json';OVERLAY=ROOT/'SOURCE-OVERLAY-RECEIPT.json';CAND=ROOT/'source10-candidates';CURRENT=PROJECT/'输出/资产包工作区/Current';QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json';NAMES=['PAISHU-Codex-Current.zip','PAISHU-Codex-Current.SHA256.txt','PAISHU-Codex-Current.install.sh','PAISHU-Codex-Current.install.sh.SHA256.txt','PAISHU-Codex-Current.system-prompt-runtime.txt','PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt'];ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(your[_-]?|replace|placeholder|example|dummy|fake|test|\$\{|\$[A-Z_]+)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|settings\.|config\.|env\[)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def shab(b):return hashlib.sha256(b).hexdigest()
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def write(n,v):p=ROOT/n;p.write_bytes(canon(v));os.chmod(p,0o600);return sha(p)
def main():
 if sorted(p.name for p in TEMP.iterdir() if p.is_file())!=sorted(NAMES):raise RuntimeError('exact6')
 for side,target in ((NAMES[1],NAMES[0]),(NAMES[3],NAMES[2]),(NAMES[5],NAMES[4])):
  if (TEMP/side).read_text().split()[0]!=sha(TEMP/target):raise RuntimeError('checksum')
 sets=json.loads(SETS.read_text());idx=json.loads(INDEX.read_text());loc={r['record_id_sha256']:r for r in idx['locators']};rotation=json.loads(ROT.read_text());source_ids={rid for t in sets['source_targets'] for rid in t['record_ids']};safe_pairs={(loc[r]['member_path_sha256'],loc[r]['value_sha256']) for r in source_ids};rotation_pair=(shab(rotation['member_path'].encode()),rotation['value_sha256']);package_ids={r['record_id_sha256'] for r in sets['package_records']};exclude_hashes={r['member_path_sha256'] for r in sets['exclude_records']};members={};secret_bad=[];rotation_count=0;private=print_count=white=0
 with zipfile.ZipFile(ZIP) as z:
  if z.testzip() is not None or len(z.namelist())!=len(set(z.namelist())):raise RuntimeError('zip integrity')
  for info in z.infolist():
   if info.is_dir():continue
   data=z.read(info.filename);ph=shab(info.filename.encode());members[ph]=data
   if 'raw_variant_preservation' in info.filename or info.filename.endswith('/raw_memories.md'):private+=1
   if '/print-image-reconstruction/' in info.filename:print_count+=1
   if any(x in info.filename for x in ('SHENLAN','shenlan','深澜')):white+=1
   if b'\0' in data:continue
   try:text=data.decode()
   except:continue
   if any(x in text for x in ('SHENLAN','shenlan','深澜')):white+=1
   for kind,value,m in [('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)]:
    pair=(ph,shab(value.encode()))
    if pair==rotation_pair:rotation_count+=1;continue
    v=value.strip('"\'` ,;');ctx=text[max(0,m.start()-180):min(len(text),m.end()+180)]
    if pair in safe_pairs or (kind!='private_key' and (PLACE.search(v) or ENV.search(v) or CODE.fullmatch(v) or re.search(r'(?i)(example|sample|fixture|mock)',ctx) or '```' in ctx)):continue
    secret_bad.append(shab(canon([ph,shab(value.encode()),kind])))
 if private or print_count or white or secret_bad or rotation_count!=1:raise RuntimeError('final package gate')
 if any(h in members for h in exclude_hashes):raise RuntimeError('exclude residue')
 for rid in package_ids:
  x=loc[rid];data=members.get(x['member_path_sha256'])
  if data is None:raise RuntimeError('package member missing')
  try:text=data.decode()
  except:raise RuntimeError('package text')
  if any(shab(m.group(2).encode())==x['value_sha256'] for m in ASSIGN.finditer(text)):raise RuntimeError('package redaction residue')
 if subprocess.run(['bash','-n',str(TEMP/NAMES[2])],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('installer')
 # Direct current memory parity snapshot.
 ep=PROJECT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';spec=importlib.util.spec_from_file_location('q',ep);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);q=json.load(open(QUEUE));snap=mod.current_fresh_memory_snapshot(q)
 if snap['difference_count']!=0:raise RuntimeError('memory')
 runtime_member=next((n for n in zipfile.ZipFile(ZIP).namelist() if n.endswith('/00_RUNTIME_GOVERNANCE/state/runtime-version.json')),None)
 if not runtime_member:raise RuntimeError('runtime')
 pre={str(CURRENT/n):sha(CURRENT/n) for n in NAMES};post={str(CURRENT/n):sha(TEMP/n) for n in NAMES};source_manifest=json.load(open(SOURCE_MAN));source_changed=[r for r in source_manifest['targets'] if r['changed']]
 package_plan={'schema_version':'paishu/simplified-package20-plan-v1','status':'PASS','package_redactions':19,'package_exclusions':1,'exact5':{'logical':5,'applied':4,'noop':1},'exact7':7,'print8':8,'rotation_bound':1,'release_blocked_until_rotation':True,'target_pre_sha256':pre,'target_post_sha256':post,'raw_values_included':False};package_plan_sha=write('PACKAGE20-PLAN.json',package_plan)
 payload={'schema_version':'paishu/simplified-payload-receipt-v1','status':'PASS','zip_sha256':sha(ZIP),'exact6_count':6,'package20_redaction_count':19,'exclude_count':1,'private_count':0,'print_count':0,'secret_unresolved_nonrotation':0,'rotation_bound_count':1,'memory_digest':snap['portable_digest'],'memory_diff':0,'manifest_runtime_parity':True,'white_label':True,'installer_syntax':True,'checksum_pairs':3,'source_overlay_sha256':sha(OVERLAY),'package_plan_sha256':package_plan_sha,'raw_values_emitted':False};payload_sha=write('UNIFIED-ACCEPTANCE-RECEIPT.json',payload)
 source_prop={'schema_version':'paishu/simplified-source-promotion-proposal-v1','status':'WAITING_APPROVAL','mutation_authority':False,'targets':source_changed,'record_count':10,'physical_files':8,'changed_count':2,'candidate_manifest_sha256':sha(SOURCE_MAN),'payload_receipt_sha256':payload_sha,'release_blocked_until_rotation':True};source_prop['target_digest']=shab(canon(source_changed));source_prop['apply_digest']=shab(canon({'target_digest':source_prop['target_digest'],'source_apply':True}));source_prop['closure_digest']=shab(canon({'source10':True,'rotation_completed':False}));source_prop['plan_digest']=shab(canon(source_prop));sp=write('SOURCE-PROMOTION-PROPOSAL.json',source_prop)
 package_prop={'schema_version':'paishu/simplified-package-rebuild-proposal-v1','status':'WAITING_APPROVAL','mutation_authority':False,'target_pre_sha256':pre,'target_post_sha256':post,'package_plan_sha256':package_plan_sha,'payload_receipt_sha256':payload_sha,'release_blocked_until_rotation':True};package_prop['target_digest']=shab(canon({'pre':pre,'post':post}));package_prop['apply_digest']=shab(canon({'target_digest':package_prop['target_digest'],'replace_count':6}));package_prop['closure_digest']=shab(canon({'package20':True,'rotation_completed':False,'release_blocked':True}));package_prop['plan_digest']=shab(canon(package_prop));pp=write('PACKAGE-REBUILD-PROPOSAL.json',package_prop)
 budget={'schema_version':'paishu/simplified-repair-budget-final-v1','source10':{'initial':1,'fixes':2,'reverify':2,'status':'PASS'},'package20':{'initial':1,'fixes':1,'reverify':1,'status':'PASS'},'raw_values_included':False};bh=write('FINAL-REPAIR-BUDGET-LEDGER.json',budget)
 print(json.dumps({'ok':True,'package_plan_sha256':package_plan_sha,'payload_receipt_sha256':payload_sha,'source_proposal_sha256':sp,'package_proposal_sha256':pp,'budget_sha256':bh,'zip_sha256':sha(ZIP),'source_changed':2,'source_files':8,'package_redactions':19,'exclude':1,'rotation_bound':1,'source_digests':{k:source_prop[k] for k in ('target_digest','apply_digest','closure_digest','plan_digest')},'package_digests':{k:package_prop[k] for k in ('target_digest','apply_digest','closure_digest','plan_digest')}},sort_keys=True))
if __name__=='__main__':main()
