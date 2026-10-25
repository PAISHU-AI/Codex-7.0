#!/usr/bin/env python3
"""Freeze exact V4 pre/post hashes for sixteen compatibility targets."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[3];STAGING=Path(__file__).resolve().parent;PAYLOAD=STAGING/"payload-v4";OUTPUT=STAGING/"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v4.json";WRITER="G02-V7-ATOMIC-IMPLEMENTATION-V4"
TARGETS=["skill_system/codex-v5/codex-prompt-v6.0-runtime.md","skill_system/codex-v5/codex-prompt-v6.0-full.md","00_RUNTIME_GOVERNANCE/state/runtime-version.json","portable-runtime/MANIFEST.md","scripts/audit_runtime_version_contract.py","00_RUNTIME_GOVERNANCE/state/prompt-slimming-contract.json","docs/governance/prompt-slimming-contract.md","scripts/validate_prompt_slimming_contract.py","tests/test_validate_prompt_slimming_contract.py","portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json","00_RUNTIME_GOVERNANCE/schemas/runtime-manifest-v7.schema.json","scripts/validate_runtime_manifest.py","portable-runtime/.codex/skills/yonghu-preferences/references/v6-bootstrap-history.md","portable-runtime/.codex/skills/yonghu-preferences/user-skills/INDEX.md","portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md","portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"]
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def main()->int:
 if OUTPUT.exists():raise SystemExit("manifest output exists")
 rows=[]
 for rel in TARGETS:
  actual=PROJECT/rel;payload=PAYLOAD/rel
  if not payload.is_file() or payload.is_symlink():raise SystemExit("payload missing:"+rel)
  if actual.exists() or actual.is_symlink():
   if not actual.is_file() or actual.is_symlink():raise SystemExit("target not regular:"+rel)
   pre=sha(actual);comp="Hold the verified pre-image in process memory and restore by same-directory atomic replace only if this transaction fails before commit."
  else:
   pre="missing";comp="Remove only this newly created file if this same transaction fails before commit."
  rows.append({"target_realpath":str(actual),"source_pre_sha256":pre,"payload_path":str(payload),"candidate_post_sha256":sha(payload),"writer_finding_id":WRITER,"writer_owner":"root-rule-governor","behavior_reason":"Compatibility-preserving V7 source cutover with runtime/display identity separation.","transaction_local_compensation":comp})
 data={"schema_version":"paishu-prompt-v7/atomic-exact-prepost-manifest-v4","queue_id":"queue-22f09843e55cef72a37e565c","run_id":"run-20260914-v7-prompt-migration-v4-successor","audit_id":"audit-20260914-070000","writer_finding_id":WRITER,"writer_owner":"root-rule-governor","target_count":16,"unique_writer_per_target":True,"cross_finding_target_overlap":0,"payload_complete":True,"mutation_authority":False,"transaction_model":"validate all bytes and projected gates, then one transaction-local atomic replace set with in-memory compensation","targets":rows,"excluded_surfaces":["Live","Current","Host memory","installed Skills","permissions","providers","cleanup","publication","deletion outside transaction-local compensation"]}
 OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return 0
if __name__=="__main__":raise SystemExit(main())
