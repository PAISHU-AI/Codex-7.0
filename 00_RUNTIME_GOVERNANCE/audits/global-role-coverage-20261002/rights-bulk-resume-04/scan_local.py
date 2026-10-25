from pathlib import Path
import os,stat,re,json,hashlib,datetime,collections
R=Path(__file__).resolve().parent
T=R.parents[1]/'global-closure-next-pass-20261001/G05-RIGHTS213-REQUIRED-EVIDENCE.jsonl'
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(T.read_bytes())=='a48789ab2a997f829cc62ec8ba38ff03360aa23d0cd19216bc55b9be8db6ecab'
rows=[json.loads(x) for x in T.read_text().splitlines()];assert len(rows)==213
count=0;output=[]
for row in rows:
 root=Path(row['canonical_root']);assert not root.is_symlink()
 inventory=[];proof=[];sk=root/'SKILL.md';assert not sk.is_symlink();sb=sk.read_bytes();assert H(sb)==row['current_SKILL_SHA256']
 for parent,ds,fs in os.walk(root,followlinks=False):
  for name in ds+fs:
   f=Path(parent)/name;count+=1
   if count>20000:raise RuntimeError('entry limit reached')
   s=f.lstat();rel=str(f.relative_to(root));typ='symlink' if stat.S_ISLNK(s.st_mode) else 'dir' if stat.S_ISDIR(s.st_mode) else 'file' if stat.S_ISREG(s.st_mode) else 'special'
   rec={'path':rel,'type':typ,'size':s.st_size,'mode':oct(stat.S_IMODE(s.st_mode))};inventory.append(rec)
   if typ!='file':continue
   n=name.lower()
   if any(t in n for t in ['.env','secret','credential','token','connection','auth.json']):rec['excluded_sensitive_name']=True;continue
   eligible=n=='skill.md' or any(n.startswith(t) for t in ['license','licence','notice','readme','source-attribution','source_attribution','sources','provenance','attribution','copyright'])
   if not eligible:continue
   if s.st_size>2000000:rec['proof_read']='skipped_size_bound';continue
   b=f.read_bytes();rec['sha256']=H(b)
   try:text=b.decode('utf8')
   except UnicodeDecodeError:rec['proof_read']='non_utf8';continue
   evidence=[]
   for i,line in enumerate(text.splitlines(),1):
    if re.search(r'https?://|author|license|licence|copyright|来源|原创|改编|adapt|inspir|SPDX|source',line,re.I):evidence.append({'line':i,'text':line})
   proof.append({'path':rel,'sha256':H(b),'size':len(b),'complete_read':True,'evidence_lines':evidence})
  ds[:]=[d for d in ds if not (Path(parent)/d).is_symlink()]
 full='\n'.join(l['text'] for p in proof for l in p['evidence_lines'])
 urls=sorted(set(re.findall(r'https?://[^\s<>\]\)\"\x60]+',full)))
 author=[l for p in proof for l in p['evidence_lines'] if re.search(r'^\s*(author:|作者[:：])',l['text'],re.I)]
 original=[l for p in proof for l in p['evidence_lines'] if re.search(r'原创|originally (created|written)|local original',l['text'],re.I)]
 declared=[l for p in proof for l in p['evidence_lines'] if re.search(r'license:|SPDX|copyright|MIT License|Apache License',l['text'],re.I)]
 classes=[]
 if urls:classes.append('upstream_or_other_URL_reference_requires_role_mapping')
 if author:classes.append('author_field_only_not_rights')
 if original:classes.append('local_original_claim_not_owner_proof')
 if not classes:classes.append('unknown_no_explicit_locator_or_author_or_original_claim')
 output.append({'skill_name':row['skill_name'],'root':str(root),'SKILL_sha256':H(sb),'prior_group':row['group'],'prior_exact_URL_lead_count':len(row['existing_exact_URL_leads']),'inventory':inventory,'complete_local_proof_reads':proof,'new_local_URL_strings':urls,'author_fields':author,'original_claims':original,'license_declarations':declared,'classification':classes,'whole_skill_rights_proven':False,'public_grant':False,'Source_fix_candidate':False,'required_evidence':['immutable exact source/intake or original owner proof','complete local component-to-source and modification mapping','effective copyright/license/NOTICE conditions per component','intended distribution scope; no author/URL-to-grant inference']})
 print('SCANNED',len(output),row['skill_name'],flush=True)
with (R/'ITEMS213.jsonl').open('x') as f:
 for row in output:f.write(json.dumps(row,ensure_ascii=False)+'\n')
(R/'ITEMS213.jsonl').chmod(0o600)
summary={'schema':'paishu/local-rights213-metadata-v1','observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_table_sha256':H(T.read_bytes()),'item_count':len(output),'entries_observed':count,'entry_limit':20000,'symlinks_followed':0,'scripts_executed':0,'network_requests':0,'Source_writes':0,'public_grants':0,'source_fix_candidates':0,'classification_counts':dict(collections.Counter(c for x in output for c in x['classification'])),'prior_no_URL_subgroup_count':sum(x['prior_exact_URL_lead_count']==0 for x in output),'prior_no_URL_subgroup_classification':dict(collections.Counter(c for x in output if x['prior_exact_URL_lead_count']==0 for c in x['classification'])),'all_proofs_are_evidence_not_authority':True,'whole_skill_rights_status':'not inferred; exact candidates require subsequent component review'}
(R/'SCAN-SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');(R/'SCAN-SUMMARY.json').chmod(0o600)
print(json.dumps(summary,ensure_ascii=False))
