from pathlib import Path
import json
import policy_audit_runner as a
def correct(post=False):
 q=a.q();p=Path(q['post_audit_directory' if post else 'audit_directory']);prefix='VERIFY-POST-AUDIT-' if post else 'AUDIT-';defs=[('G12-DELEGATED-EXACT14-FINALIZATION','G12','high'),('G15-CURRENT-SOURCE-FRESHNESS','G15','high'),('G08-HOST-MEMORY-AUTHORITY-BOUNDARY','G08','medium'),('G11-PROVIDER-EXECUTION-DISCOVERY','G11','medium'),('G13-PRIVATE-MEMORY-RELEASE-BOUNDARY','G13','medium'),('G06-SEMANTIC-QUALITY-UNMEASURED','G06','low')];fixes={'G12':'Keep the separate generic delegated14 prestate-finalization limitation explicit for independent evolution; never reuse a one-time recovery authority.','G15':'Complete the existing fixed manifest/post-audit/fresh/v3/exact-six Current build and release gates. Report-only Finding grants no source or publication authority.','G08':'Preserve all raw differences, prohibit Host-memory writes, and validate the explicit managed-note/Current profile without propagating protected history.','G11':'Keep provider authentication/execution unclaimed; perform required fresh Host registry discovery separately.','G13':'Keep private source history retained but excluded from the exact Current payload; verify all members and actual restored runtime.','G06':'Retain strict conservative routing; measure actual implicit selection quality in a separate bounded evaluation, not from static tests.'};rows=[]
 for fid,d,severity in defs:
  summary=q['tasks'][prefix+d]['result']['redacted_summary'];rows.append({'id':fid,'domain':d,'severity':severity,'status':'manual_check','scope':'package' if d in ['G13','G15'] else 'global-runtime','evidence':[f'EV-{d}-{int(d[1:]):02}'],'risk':summary,'root_cause':summary,'recommended_fix':fixes[d],'action_class':'manual_only','owner':'ceo-runtime-asset-governance','verification':'Current independent evidence and fixed release gates; no false raw parity or unperformed provider/developer test claims.'})
 (p/'FINDINGS.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows));sf=p/'G01-G15-STATUS.json';s=json.loads(sf.read_text());s['overall_verdict']='risky'
 for r in s['domains']:
  if r['status']=='manual_check':r['reason']=r['summary']
 sf.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
 for filename in ['GLOBAL-AUDIT-REPORT.md','VALIDATION-SUMMARY.md']:
  f=p/filename;f.write_text(f.read_text().replace('launchable','risky'))
 plan=p/'REMEDIATION-PLAN.md';plan.write_text('# Residual Plan\nphase: EVIDENCE_ONLY\nexecution_status: not_executed_read_only_audit\naudited_assets_modified: false\nNo source mutation by this audit. Independent source repairs, actual producer and preview restore have separate receipts; formal Current publication remains a fixed approval-bound task.\n\n'+'\n'.join('- '+r['id']+': '+r['recommended_fix'] for r in rows)+'\n');iv=p/'INVENTORY-PARITY.json';v=json.loads(iv.read_text())
 for r in v['layers']:
  if r['layer']=='live_runtime':r['evidence_ids']=['EV-G08-08']
 iv.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');return p
if __name__=='__main__':print(correct())
