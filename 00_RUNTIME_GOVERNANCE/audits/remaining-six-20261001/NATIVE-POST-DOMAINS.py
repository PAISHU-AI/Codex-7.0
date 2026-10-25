"""Fresh typed post assessments: current bounded facts, explicit historical scope limits."""
import runpy,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;n=runpy.run_path(str(HERE/'NATIVE-DRIVER.py'));e=n['engine'];q=n['queue']();P=n['PROJECT']
common=['root-observations/ROOT-FINAL-SOURCE-PROFILE-INDEPENDENT-APPROVAL.json','root-observations/ROOT-EXACT14-INDEPENDENT-POST-ACCEPTANCE.json']
rows=[
('G01','SUCCEEDED','Sourcecode unchanged after953 suite950pass3skip/35/8; fresh Root338 SourceParity and4impl exactSHA accepted. Derived14 actual2changes verified; no fullsemantic/globalgreen.',common+['STATUS-AGENT-INTEGRITY.json']),
('G02','SUCCEEDED','Actual7.0 versioncontract evidence unaffected code; currentRootSource recheck binds unchanged implementation and Source authority.',common+['STATUS-RUNTIME-VERSION.json']),
('G03','SUCCEEDED','Projectrules code bytes unchanged; Source14 onlyderiveddata. CurrentSource recheck passed; no rules/prompt updates.',common+['AUDIT-PROJECT-RULES.json']),
('G04','MANUAL_CHECK','Registered role/source contracts remain unchanged and validated; nativeUI visible styling remains unknown. Actual currentHost roster pendingEyes/absentCTO not universaldiscoveryPASS.',common+['G11-HISTORICAL-PROBE-CURRENT-ROSTER-CLARIFICATION.json']),
('G05','MANUAL_CHECK','Fresh SourceReview338/47/errors0; localuseall338,213/78/47 rights metadata unchanged. WholeSkill publicrights213 remain unsupported, not self-approved.',common+['POST-SOURCE-REVIEW.json','g05-rights/G05-UPSTREAM-VERIFICATION-SUMMARY.json']),
('G06','SUCCEEDED','Catalog2d/engineea unchanged; fresh Source4impl Root recheck and native953 routing35/master8 evidence unaffected byderived14.',common+['STATUS-AGENT-INTEGRITY.json']),
('G07','SUCCEEDED','Fresh post NodeMemory actualCanonical root/exit0, snapshot4f Source-Live Rootaccepted. Initial twoLive-root nativecollectors mayreadprivate runtime and remain historicalincident; newSource-only observation does not prove fullLive/private parity.',common+['POST-CANONICAL-MEMORY.json','INCIDENT-NATIVE-MEMORY-CALLER-LIVE-ROOT.json']),
('G08','MANUAL_CHECK','Host226 pathhash differences retained observe-only; noHost writes. Root338 selectedcodeparity true/Quark536 metadataonly/rawdiskfalse/mode4 are separate quantities.',common+['G08-MEMORY-DIFF-SUMMARY.json']),
('G09','SUCCEEDED','Fresh readonly project evidence1893/1606 0errors0warnings. Ledger/graph bytes unchanged; no retrospective hash rewrites.',common+['POST-PROJECT-EVIDENCE.json']),
('G11','MANUAL_CHECK','Historical actual two boundedCTO/Eyes fixtures Rootaccepted; currentlist pendingEyes/absentCTO uncertain, backendunknown and all18 semantic routing not proved.',common+['G11-HISTORICAL-PROBE-CURRENT-ROSTER-CLARIFICATION.json']),
('G12','MANUAL_CHECK','Root accepted local scheduler40defs/noCron/header+585 services; noexternal/account completeness inference or newautomation.',common+['root-observations/ROOT-G12-SCHEDULER-PLATFORM-OBSERVATION.json']),
('G13','MANUAL_CHECK','Rootexact2 directory0700 localnonprivileged traversal protection accepted; noBody/modechanges for2474files. Globalprivacy unknown and initialLiveNode collector scopeincident retained.',common+['root-observations/ROOT-G13-EXACT2-INDEPENDENT-ACCEPTANCE.json','INCIDENT-NATIVE-MEMORY-CALLER-LIVE-ROOT.json']),
('G14','SUCCEEDED','Actualfixed14 approvedRoot receipt125: twoactualderivedchanges, all14post/modes verified. Source7/projectionRootrecheck valid; earlierworkspace readonlyrestore Source509 guard evidence unaffected code. Native newCurrentRestore stillpending.',common+['AUDIT-RESTORE-DRY-RUN.json']),
('G15','MANUAL_CHECK','Currented stilloldSnapshot1add and oldRuntime; actualfreshpackagechecker exit1 Source-stale. SourceRoot187/f7bf finalprofile accepted, exactCurrent6 A2/platform and nativecurrentdependent checks pending; no earlyclosure.',common+['POST-PACKAGE-FRESHNESS-CORRECT-ARGV.json','CURRENT6-DELEGATE-RESULT-117.json'])]
for domain,out,summary,refs in rows:
 t='VERIFY-POST-AUDIT-'+domain;assert q['tasks'][t]['status']=='READY';q=e.claim_task(n['QUEUE'],t,'sol-primary',180,q['revision']);paths=[str((HERE/x).relative_to(P)) for x in refs]
 for x in paths:assert (P/x).is_file(),x
 result={'schema_version':e.RESULT_SCHEMA,'task_id':t,'outcome':out,'redacted_summary':summary,'evidence_refs':paths,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False};p=HERE/(t+'.json');p.write_text(json.dumps(result,indent=2)+'\n');q=e.complete_task(n['QUEUE'],t,p,q['revision']);print(q['revision'],t,out,flush=True)
