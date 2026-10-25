#!/usr/bin/env python3
"""Freeze the Current exact-six A2 proposal and unconsumed authorization template."""

from __future__ import annotations

import hashlib, json, os, stat
from pathlib import Path


PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");ROOT=Path(__file__).resolve().parent;STAGE=ROOT/"exact6-candidates";CURRENT=PROJECT/"输出/资产包工作区/Current";ENTRY=ROOT/"apply_current_exact6.py"
NAMES=("PAISHU-Codex-Current.zip","PAISHU-Codex-Current.SHA256.txt","PAISHU-Codex-Current.install.sh","PAISHU-Codex-Current.install.sh.SHA256.txt","PAISHU-Codex-Current.system-prompt-runtime.txt","PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt")
MEMORY={"proposal":"a7a04c06cc07495356d48810bc5498fca62ba5e04cbc0720a86824ca3466ba3b","authorization":"9c8da575422469639c4233794c284ea03a9de63b44b1852033c8ef5530d180ad","receipt":"ddd2e94a60d27c10905e2fe2733b9758a7b2827e61ff9a13d346a2dc2d1c0e28","digest":"98b527339b94c2038d582fef3dcdb316d84218e82920afced1fdf37e4310e681"}
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();canon=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
def write(path,value):
 payload=json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True).encode()+b"\n";fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,"wb") as h:h.write(payload);h.flush();os.fsync(h.fileno())
 return hashlib.sha256(payload).hexdigest()
rows=[]
for name in NAMES:
 s,t=STAGE/name,CURRENT/name;si,ti=s.lstat(),t.lstat()
 if s.is_symlink() or t.is_symlink() or not s.is_file() or not t.is_file():raise RuntimeError("exact6 path drift")
 rows.append({"name":name,"candidate_path":str(s),"candidate_sha256":sha(s),"candidate_mode":format(stat.S_IMODE(si.st_mode),"04o"),"candidate_size":si.st_size,"target_path":str(t),"target_pre_sha256":sha(t),"target_pre_mode":format(stat.S_IMODE(ti.st_mode),"04o"),"target_pre_size":ti.st_size,"operation":"preimage_bound_atomic_replace"})
target=hashlib.sha256(canon([r["target_path"] for r in rows])).hexdigest();apply=hashlib.sha256(canon(rows)).hexdigest();closure_contract={"target_count":6,"rollback":"restore all six Current preimages and original modes","seventh_file_write":False,"delete_other_current":False,"expected_zip_sha256":rows[0]["candidate_sha256"],"memory_diff":0,"secret_unresolved":0};closure=hashlib.sha256(canon(closure_contract)).hexdigest()
lineage={"memory_closure":MEMORY,"package_plan_sha256":sha(ROOT/"PACKAGE20-PLAN.json"),"payload_profile_sha256":sha(ROOT/"PAYLOAD-PROFILE-RECEIPT.json"),"secret_scope_sha256":sha(ROOT/"FINAL-SECRET-SCOPE-RECEIPT.json"),"secret_review_sha256":sha(ROOT/"FINAL-SECRET-SOURCE-REVIEW.json"),"secret_receipt_sha256":sha(ROOT/"FINAL-SECRET-REVIEW-RECEIPT.json"),"canonical_builder_sha256":sha(PROJECT/"scripts/build_current_package.py"),"canonical_contract_sha256":sha(PROJECT/"scripts/current_package_contract.py"),"freshness_gate":"PASS"}
plan=hashlib.sha256(canon({"target_digest":target,"apply_digest":apply,"closure_digest":closure,"lineage":lineage})).hexdigest();proposal={"schema_version":"paishu-current/exact6-a2-proposal-v1","status":"waiting_independent_A2_consumption","mutation_authority":False,"action_class":"A2","target_count":6,"target_digest":target,"apply_digest":apply,"closure_digest":closure,"plan_digest":plan,"lineage":lineage,"closure_contract":closure_contract,"targets":rows,"forbidden":["seventh Current file","delete other Current","Portable","Live","Memory","Queue","provider","install","publish","permission change","restore apply"]};proposal_sha=write(ROOT/"CURRENT-EXACT6-A2-PROPOSAL.json",proposal)
entry_sha=sha(ENTRY);auth={"schema_version":"paishu-current/exact6-authorization-v1","approved":False,"mutation_authority":False,"action_class":"A2","operation":"current_exact6_atomic_replace","proposal_path":str(ROOT/"CURRENT-EXACT6-A2-PROPOSAL.json"),"proposal_sha256":proposal_sha,"entry_path":str(ENTRY),"entry_sha256":entry_sha,"target_count":6,"target_digest":target,"apply_digest":apply,"closure_digest":closure,"plan_digest":plan,"current_write":True,"seventh_file_write":False,"delete_other_current":False,"portable_write":False,"live_write":False,"memory_write":False,"queue_write":False,"provider_action":False,"permission_change":False,"restore_apply":False};auth_sha=write(ROOT/"CURRENT-EXACT6-A2-AUTHORIZATION-TEMPLATE.json",auth)
print(json.dumps({"ok":True,"proposal_sha256":proposal_sha,"authorization_template_sha256":auth_sha,"entry_sha256":entry_sha,"target_digest":target,"apply_digest":apply,"closure_digest":closure,"plan_digest":plan},sort_keys=True))
