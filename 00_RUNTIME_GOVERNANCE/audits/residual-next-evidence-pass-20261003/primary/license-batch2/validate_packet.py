import pathlib,json,hashlib,datetime,collections
O=pathlib.Path(__file__).resolve().parent;W=pathlib.Path.cwd();H=lambda b:hashlib.sha256(b).hexdigest();P=json.loads((O/'PLAN-AND-READSET.json').read_text());D=json.loads((O/'CCO-LICENSE-BATCH2-DELIVERY.json').read_text());assert len(P['selected'])==10 and len({r['name']for r in P['selected']})==10
for f in P['readset']:assert H((W/f['path']).read_bytes())==f['sha256'],f['path']
m=W/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';source=json.loads(m.read_text());manifest_preserved=H(m.read_bytes())==P['source_manifest_pre_hash'];checks=[]
for selected in P['selected']:assert next(r for r in source['records']if r['name']==selected['name'])==selected
assert D['source_manifest_preserved']==manifest_preserved
for c in D['candidate_source_changes']:
 t=W/c['target'];
 if c['target'].endswith('skill-source-review.json'):assert c['apply_state']=='stale-prehash-do-not-apply' if not manifest_preserved else True
 else:assert not t.exists()if c['expected_absent']else H(t.read_bytes())==c['expected_pre_hash'];assert H((W/c['candidate_path']).read_bytes())==c['candidate_sha256'];assert H((W/c['full_content_diff_path']).read_bytes())==c['full_content_diff_sha256'];checks.append(c['target'])
mc=next(c for c in D['candidate_source_changes']if c['target']==str(m.relative_to(W)));proposed=json.loads((W/mc['candidate_path']).read_text());assert len(proposed['records'])==len(source['records'])==338;changed=[]
frozen=json.loads(json.dumps(proposed))
for row in frozen['records']:
 if row['name']in {r['name']for r in P['selected']if r['name'].startswith('superpowers-')}:row.update(next(r for r in P['selected']if r['name']==row['name']))
assert H((json.dumps(frozen,ensure_ascii=False,indent=2)+'\n').encode())==P['source_manifest_pre_hash']
for before,after in zip(frozen['records'],proposed['records']):
 assert before['name']==after['name'];assert before['redistribution_status']==after['redistribution_status']
 if before!=after:
  assert before['name']in {r['name']for r in P['selected']if r['name'].startswith('superpowers-')};assert {k for k in before if before[k]!=after[k]}=={'source_review','attribution_evidence'};assert (W/after['attribution_evidence']).is_file();changed.append(before['name'])
assert len(changed)==5
assets=[]
for e in D['per_asset_evidence']:
 p=W/e['path'];a=json.loads(p.read_text());assert a['name']==e['name'];assets.append({'name':e['name'],'path':e['path'],'sha256':H(p.read_bytes()),'file_scope_count':len(a['file_scope'])})
assert sum(a['file_scope_count']for a in assets)==151
A=json.loads((O/'OFFICIAL-BYTE-OBSERVATIONS.json').read_text())['observations'];B=json.loads((O/'SUBCOMPONENT-OBSERVATIONS.json').read_text())['observations'];fetched=0
for e in A+B:
 for field in ['retained_evidence_path','evidence_path']:
  if field in e and e.get('sha256'):assert H((W/e[field]).read_bytes())==e['sha256'];fetched+=1
Q=json.loads((O/'QUARK-ARCHIVE-OBSERVATION.json').read_text());assert Q['matches_recorded_archive_hash']and Q['zip_crc_pass']and not Q['unsafe_paths'];assert H((O/'quark-vendor-retry.zip').read_bytes())==Q['archive_sha256'];assert sum(x.get('exact_equal',False)for x in Q['members'])==14;assert not Q['license_named_members']
for e in Q['members']:assert H((W/e['evidence_path']).read_bytes())==e['sha256']
for name in [r['name']for r in P['selected']if r['name'].startswith('superpowers-')]:
 e=next(e for e in A if e['asset']==name and e['upstream_path']=='LICENSE');assert e['exact_equal']and e['http_status']==200
for name in ['html2canvas','jspdf','jszip','pptxgenjs']:
 es=[e for e in B if e.get('component')==name];assert any(e.get('matches_local_js')for e in es)and any(e.get('matches_local_license')for e in es);assert any(e.get('shasum_matches')for e in es)
report={'schema':'cco/license-batch2-self-validation-v1','validated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'partial-manifest-prehash-drift' if not manifest_preserved else 'pass-scoped','independent_acceptance':'pending-primary/root','agent_identity':'paishu-cco-agent','source_readset_preserved':151,'source_manifest_preserved':manifest_preserved,'selected_manifest_rows_preserved':True,'actual_current_manifest_hash':H(m.read_bytes()),'current_classification_counts':dict(collections.Counter(r['redistribution_status']for r in source['records'])),'classification_counts_frozen_for_candidate':P['source_counts'],'candidate_manifest_apply_allowed':manifest_preserved,'first_validation_failure_retained':D['first_self_validation'],'source_candidate_count':len(checks),'candidate_manifest_evidence_only_rows':changed,'classifications_unchanged':True,'classified_new_upgrades':0,'asset_evidence':assets,'retained_official_bytes_rehashed':fetched,'quark_matched_archive_and_crc':True,'html_four_primary_library_JS_and_license_pairs_exact':True,'delivery_sha256':H((O/'CCO-LICENSE-BATCH2-DELIVERY.json').read_bytes()),'summary_sha256':H((O/'SUMMARY.md').read_bytes()),'mutation_authority':False};(O/'VALIDATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='asset_evidence'},ensure_ascii=False,indent=2))
