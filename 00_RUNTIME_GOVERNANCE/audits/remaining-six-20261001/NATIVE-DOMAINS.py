import runpy,json,os
n=runpy.run_path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/remaining-six-20261001/NATIVE-DRIVER.py');e=n['engine'];b=n['REPORT']
rows=[
('G01','SUCCEEDED','Actual new Canonicalea1a6 and Live code config/resource parity pass; nativeSource full953 suite/35routing/8master all pass their scopes, existing3skips retained.',['STATUS-AGENT-INTEGRITY.json']),
('G02','SUCCEEDED','Actual runtime7.0/version contract passes.',['STATUS-RUNTIME-VERSION.json']),
('G03','SUCCEEDED','Actual Project-rule collector passes; no state/authority expansion inferred.',['AUDIT-PROJECT-RULES.json']),
('G04','SUCCEEDED','Registered role/source activation contracts pass; native client UI is separate actual evidence.',['STATUS-ROLE-ROUTING.json']),
('G05','SUCCEEDED','Registered338 lifecycle/frontmatter/tier/source-review scopes pass; redistribution213 remains internal-only/manual.',['AUDIT-SKILL-FRONTMATTER.json','AUDIT-SKILL-TIERS.json','AUDIT-SKILL-SOURCE-REVIEW.json']),
('G06','SUCCEEDED','Current Source catalog2d and progressive registry contract accepted by nativeSource953/35/8; no generic engine compatibility added.',['STATUS-AGENT-INTEGRITY.json','AUDIT-SKILL-ROUTES.json']),
('G07','SUCCEEDED','Root exact Source-Live snapshot4f repair accepted. Canonical native lifecycle338/changed0/suspicious0/snapshotWrittenfalse. Raw Live global collector includes protected private runtime observations, not evidence that repaired Canonical snapshot remains stale.',['root-observations/ROOT-G07-EXACT2-INDEPENDENT-NATIVE-ACCEPTANCE.json','AUDIT-GLOBAL-MEMORY.json']),
('G08','MANUAL_CHECK','SourceLive code parity passes, rawHostMemory226 parityfalse/observe-only retained; no Host writes or actor attribution extrapolation.',['STATUS-RUNTIME-PARITY.json']),
('G09','SUCCEEDED','CurrentProject1893 evidence/1606 invalidations clean with full oldprefix retained. NoSource or ledgerchanges in this caller-only recovery; graph unchanged and currentNode audit clean.',['STATUS-MEMORY-EVIDENCE.json','AUDIT-PROJECT-MEMORY.json']),
('G10','SUCCEEDED','Actual native localKnowledge read-only collector succeeds; no provider authentication/vector mutation or private transcript copies.',['AUDIT-KNOWLEDGE.json']),
('G11','MANUAL_CHECK','Two actual fresh named CTO/Eyes read-only fixture invocations independently accepted. Does not prove all21 models/backend or all18 semantic routing; external tools auth remains manual.',['G11-FRESH-EYES-ACTUAL-RECEIPT.json','G11-FRESH-PROBE-ACTUAL-RECEIPT.json','AUDIT-TOOLS-APPS.json']),
('G12','MANUAL_CHECK','Canonical104 and foreground scriptscope inspected; unknown external automations remain excluded/manual. No background/dedup/parallelQueue created.',['AUDIT-AUTOMATION-SCRIPTS.json','AUDIT-PREFLIGHT.json']),
('G13','MANUAL_CHECK','Root actually repaired exact sessions/archive directory modes0755 to0700 via approved platform action.2474 file bodies/modes unchanged. Only local nonprivileged POSIX traversal scoped protection; global privacy unknown, Source collector scope retained.',['AUDIT-PRIVACY.json']),
('G14','SUCCEEDED','Actual readonly workspace restore guards pass against raw Source50939. Metadata current observed; fresh stock fixed14 preparation transaction separately required before final Source freeze, not prior incident backfill. Host Memory never restored.',['AUDIT-RESTORE-DRY-RUN.json','STATUS-AGENT-INTEGRITY.json']),
('G15','MANUAL_CHECK','Physical Currented prior CRC/source338 accepted historically; now approved Source snapshot4f differs from ZIPold1add so currentPackage Source-stale. New fresh14/profile/exact6 replacement and all Current-dependent native validation needed; no oldpolicy authority inherited.',['AUDIT-PACKAGE-FRESHNESS.json','G07-SNAPSHOT-PROVENANCE-AND-CURRENT-IMPACT.json']),
]
q=n['queue']()
for d,out,summary,refs in rows:
 task='AUDIT-'+d
 if q['tasks'][task]['status']!='READY':raise ValueError(task+' notREADY')
 q=e.claim_task(n['QUEUE'],task,'sol-primary',180,q['revision']);result={'schema_version':e.RESULT_SCHEMA,'task_id':task,'outcome':out,'redacted_summary':summary,'evidence_refs':[str((b/ref).relative_to(n['PROJECT'])) for ref in refs],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 p=b/(task+'.json');p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');os.chmod(p,0o600);q=e.complete_task(n['QUEUE'],task,p,q['revision']);print(q['revision'],task,out,flush=True)
