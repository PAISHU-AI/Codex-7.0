#!/usr/bin/env python3
import json
from pathlib import Path

D=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260822-160500')
status=json.loads((D/'G01-G15-STATUS.json').read_text())
summaries={
 'G05':'Live-only print-image-reconstruction requires reviewed Portable-first promotion before lifecycle parity.',
 'G06':'Six progressive-routing Agent resources and four scanner fixes require exact Portable-to-Live mirror.',
 'G08':'Fifty-five durable Memory differences require the reviewed union-first 6-target Portable phase and 55-target Live mirror.',
 'G12':'Four Live audit_next_read scanners remain at the old hash.',
 'G14':'Restore readiness is blocked until Runtime and Memory parity and Current rebuild complete.',
 'G15':'Current is stale until approved Live parity, fresh-session settlement and six-target rebuild complete.'}
for row in status['domains']:
 if row['id'] in summaries: row['status']='manual_check'; row['summary']=summaries[row['id']]; row['reason']=summaries[row['id']]
status['overall_verdict']='blocked'
(D/'G01-G15-STATUS.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
findings=[
 {'id':'G08-DURABLE-MEMORY-UNION-55','domain':'G08','severity':'blocker','status':'open','scope':'global-runtime','evidence':['EV-G08-08'],'risk':'Portable and Live durable Memory differ on 55 reviewed paths, blocking fresh-session settlement and Current release.','root_cause':'Forty-nine Portable-only files, three Live-only reviewed candidates and three aggregate conflicts accumulated after the prior release.','recommended_fix':'Apply six reviewed candidates Portable-first, then mirror the complete 55-target Portable-owned allowlist to Live with zero deletion.','action_class':'approval_required','owner':'ceo-runtime-asset-governance','verification':'Complete inventories and modes match; privacy scan remains clean; fresh-session settlement passes.'},
 {'id':'G05-LIVE-ONLY-PRINT-IMAGE-RECONSTRUCTION','domain':'G05','severity':'high','status':'open','scope':'global-runtime','evidence':['EV-G05-05'],'risk':'Live has one reviewed Skill absent from Canonical Portable, blocking source-authority parity.','root_cause':'The Skill was installed into Live from a reviewed external project before Portable promotion.','recommended_fix':'Promote exactly the eight reviewed candidate files Portable-first under A1; keep existing identical Live bytes unchanged and block public/colleague redistribution.','action_class':'approval_required','owner':'rule-governor','verification':'Eight Portable posthashes equal the reviewed candidate and current Live tree; route/lifecycle/source/security validators pass.'},
 {'id':'G06-G12-LIVE-PROGRESSIVE-ROUTING-PARITY','domain':'G06','severity':'high','status':'open','scope':'global-runtime','evidence':['EV-G06-06'],'risk':'Live lacks six Shadow Registry resources and retains four old scanner hashes.','root_cause':'Phase 1 intentionally stopped before Live synchronization.','recommended_fix':'Mirror the exact ten approved Portable targets to Live under A2 and HOME platform permission without activating production routing.','action_class':'approval_required','owner':'runtime-owner','verification':'Ten Live posthashes equal Portable; scanner positive/negative tests and Shadow validator pass; runtime-version remains unchanged.'}
]
(D/'FINDINGS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in findings))
report=(D/'GLOBAL-AUDIT-REPORT.md').read_text().replace('Overall verdict: `strong`','Overall verdict: `blocked`').replace('Overall verdict: `risky`','Overall verdict: `blocked`')
(D/'GLOBAL-AUDIT-REPORT.md').write_text(report+'\noverall_verdict: blocked\n\n## Bound findings\n\n- G08-DURABLE-MEMORY-UNION-55\n- G05-LIVE-ONLY-PRINT-IMAGE-RECONSTRUCTION\n- G06-G12-LIVE-PROGRESSIVE-ROUTING-PARITY\n')
(D/'REMEDIATION-PLAN.md').write_text('# Remediation Plan\n\nphase: EVIDENCE_ONLY\nexecution_status: not_executed_read_only_audit\naudited_assets_modified: false\n\nUse the approved FULL-CLOSURE-FINAL-A2-PROPOSAL target-set and plan digests. Apply 14 Portable A1 targets, refresh 14 manifests, mirror 65 Live A2 targets, then post-audit, fresh-session settlement, six-target Current rebuild and release gates.\n\n- G08-DURABLE-MEMORY-UNION-55\n- G05-LIVE-ONLY-PRINT-IMAGE-RECONSTRUCTION\n- G06-G12-LIVE-PROGRESSIVE-ROUTING-PARITY\n')
(D/'VALIDATION-SUMMARY.md').write_text((D/'VALIDATION-SUMMARY.md').read_text().replace('finding_count: 0','finding_count: 3').replace('overall_verdict: strong','overall_verdict: blocked').replace('overall_verdict: risky','overall_verdict: blocked'))
