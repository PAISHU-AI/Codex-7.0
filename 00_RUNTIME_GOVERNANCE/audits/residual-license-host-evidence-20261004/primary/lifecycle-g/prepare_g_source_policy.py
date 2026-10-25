"""Read current Source and write only this transaction's policy/readset candidates."""
import sys,json,hashlib,datetime,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/primary/lifecycle-g'
sys.path.insert(0,str(P/'scripts'))
import rights_source_selection as base
from rights_source_selection_v3 import Selection
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/root-observations/ROOT-F-BOUND-CURRENT-SOURCE-POLICY.json').read_text())
policy=dict(old)
now=datetime.datetime.now(datetime.timezone.utc)
policy.update(selected_source_inventory_sha256=base.sha(base.packed(base.selected_inventory(P))),source_review_manifest_sha256=sha(P/base.REVIEW),issued_at=now.isoformat(),expires_at=(now+datetime.timedelta(days=7)).isoformat())
f=O/'G-FRESH-SOURCE-SELECTION-POLICY-CANDIDATE.json';assert not f.exists();f.write_text(json.dumps(policy,indent=2)+'\n')
s=Selection(P,f,sha(f));parity=s.source_parity()
original=json.loads((P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/lifecycle-f/F-SOURCE14-AND-POLICY-PREPARED-READSET.json').read_text())
rows=[]
for row in original['exact14_current_pre_rows']:
 p=P/row['relative_path'];rows.append({'relative_path':row['relative_path'],'pre_sha256':sha(p),'pre_mode':stat.S_IMODE(p.stat().st_mode)})
value={'policy_candidate_sha256':sha(f),'selected_inventory_digest':policy['selected_source_inventory_sha256'],'SourceReview_sha256':policy['source_review_manifest_sha256'],'selected338':s.selected_skill_count,'current_Source_Live_parity':parity,'rights_counts':[206,73,59],'public_or_whole_grant':False,'physical14_approval_or_ready_queue_binding':False,'Root_profile_envelope_not_yet_published':True,'reuse_after14_only_if_skill_inventory_and_SourceReview_same':True,'exact14_current_pre_rows':rows,'generator_and_existing_transaction_readset':[{'path':r['path'],'sha256':sha(Path(r['path']))} for r in original['generator_and_existing_transaction_readset']]}
f=O/'G-SOURCE14-AND-POLICY-PREPARED-READSET.json';assert not f.exists();f.write_text(json.dumps(value,indent=2)+'\n');print(json.dumps({'readset_sha256':sha(f),'policy_sha256':value['policy_candidate_sha256'],'inventory':policy['selected_source_inventory_sha256'],'parity':parity}))
