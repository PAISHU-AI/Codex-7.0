#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat
from pathlib import Path
from typing import Any

PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/portable-forward-fix-staging"
CANDIDATE=ROOT/"candidate"
MAP=PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json"
TARGETS=[
 {"id":"T1","target":PROJECT/"portable-runtime/.codex/agents/paishu-skill-governance-agent/tests/test_frozen_evaluation.py","pre":"6f77176da630d49f42dd41bdb57d64dfee47fed09d6221778b6ad2abd6b05811","source":CANDIDATE/"paishu-skill-governance-agent/tests/test_frozen_evaluation.py","post":"239d03c263267811a79613caf87907a6bc55f01725ef0f1b16580fd600ab56c3"},
 {"id":"T2","target":PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json","pre":"f41a93f3e233489cc969f87225dbd4a92580996d99c430b248b87539d9eae403","source":CANDIDATE/"paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json","post":"0d7433ccaaf5e310250c61b25138e8beb202abc14ffe8f79ee5328168269282c"},
 {"id":"T3","target":PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json","pre":"4689c48251b76989d6638a402f345222b921aa3e9404733af8d59f5e0ccfb135","source":CANDIDATE/"paishu-ceo-agent/contracts/progressive-routing-registry.json","post":"abe60c462d8d5cb5d2a0e4ce3a801c4573c544ade17409fc1547b935f9d32703"},
]
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def strict(p:Path)->dict[str,Any]:
 def pairs(v):
  d={}
  for k,x in v:
   if k in d:raise ValueError("duplicate_json_key")
   d[k]=x
  return d
 v=json.loads(p.read_text(encoding="utf-8"),object_pairs_hook=pairs)
 if not isinstance(v,dict):raise ValueError("json_root")
 return v
def validate()->dict[str,Any]:
 errors=[]
 if sha(MAP)!="77e8422b2d45b8fbc99e40a71bbb5a380e331e80ab4768fc3a0a022c1882660e":errors.append("capability_map_drift")
 for r in TARGETS:
  for key in ("target","source"):
   p=r[key];st=os.lstat(p)
   if not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode) or st.st_nlink!=1:errors.append(f"{r['id']}_{key}_unsafe")
  if sha(r["target"])!=r["pre"]:errors.append(f"{r['id']}_prehash")
  if sha(r["source"])!=r["post"] or stat.S_IMODE(os.lstat(r["source"]).st_mode)!=0o644:errors.append(f"{r['id']}_candidate")
 t1=TARGETS[0]["source"].read_text(encoding="utf-8")
 for forbidden in ("INTEGRATION-PATCH-CANDIDATE","STAGING_ROOT","evolution/"):
  if forbidden in t1:errors.append("T1_forbidden_dependency")
 for marker in ("PORTABLE_AGENTS_ROOT","EXPECTED_HASHES","skill-runtime-health-workbench","CQO remains the sole quality"):
  if marker not in t1:errors.append("T1_missing_semantics:"+marker)
 base2=strict(TARGETS[1]["target"]);cand2=strict(TARGETS[1]["source"]);expected2=json.loads(json.dumps(base2));expected2["linked_capability_map"]["sha256"]="77e8422b2d45b8fbc99e40a71bbb5a380e331e80ab4768fc3a0a022c1882660e"
 if cand2!=expected2:errors.append("T2_scope_drift")
 base3=strict(TARGETS[2]["target"]);cand3=strict(TARGETS[2]["source"]);expected3=json.loads(json.dumps(base3));nodes={n["node_id"]:n for n in expected3["nodes"]};nodes["skill.selector"]["source_sha256"]="77e8422b2d45b8fbc99e40a71bbb5a380e331e80ab4768fc3a0a022c1882660e";nodes["policy.executive-owner-dispatch-v1"]["source_sha256"]=TARGETS[1]["post"];nodes["owner.executive.primary"]["source_sha256"]=TARGETS[1]["post"]
 if cand3!=expected3:errors.append("T3_scope_drift")
 if len(cand3.get("nodes",[]))!=12 or len(cand3.get("edges",[]))!=11:errors.append("T3_graph_count")
 if cand2["linked_capability_map"]["sha256"]!=sha(MAP):errors.append("T2_link_hash")
 for node in cand3["nodes"]:
  if node["canonical_source_path"].endswith("executive-owner-collaboration-rules.json") and node["source_sha256"]!=TARGETS[1]["post"]:errors.append("T3_collaboration_node_hash")
  if node["node_id"]=="skill.selector" and node["source_sha256"]!=sha(MAP):errors.append("T3_map_node_hash")
 return {"schema_version":"paishu-skill-governance-agent/portable-forward-fix-validation-v1","ok":not errors,"errors":errors,"target_count":3,"node_count":len(cand3["nodes"]),"edge_count":len(cand3["edges"]),"executive_shadow_equivalent":not any(x.startswith("T2") for x in errors),"ceo_progressive_shadow_equivalent":not any(x.startswith("T3") for x in errors),"mutation_authority":False}
if __name__=="__main__":
 out=validate();print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2));raise SystemExit(0 if out["ok"] else 1)
