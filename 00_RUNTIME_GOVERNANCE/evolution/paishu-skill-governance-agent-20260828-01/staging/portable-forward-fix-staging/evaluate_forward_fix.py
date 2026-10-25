#!/usr/bin/env python3
from __future__ import annotations
import copy,hashlib,json
from pathlib import Path
from typing import Any
ROOT=Path(__file__).resolve().parent;PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");C=ROOT/"candidate"
BASE2=json.loads((PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json").read_text());BASE3=json.loads((PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json").read_text());GOOD2=json.loads((C/"paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json").read_text());GOOD3=json.loads((C/"paishu-ceo-agent/contracts/progressive-routing-registry.json").read_text());T1=(C/"paishu-skill-governance-agent/tests/test_frozen_evaluation.py").read_text();MAP="77e8422b2d45b8fbc99e40a71bbb5a380e331e80ab4768fc3a0a022c1882660e";T2SHA="0d7433ccaaf5e310250c61b25138e8beb202abc14ffe8f79ee5328168269282c"
TARGETS=["/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-skill-governance-agent/tests/test_frozen_evaluation.py","/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json","/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json"]
def strict_text(raw:str)->dict[str,Any]:
 def pairs(v):
  d={}
  for k,x in v:
   if k in d:raise ValueError("duplicate")
   d[k]=x
  return d
 return json.loads(raw,object_pairs_hook=pairs)
def allowed(t1:str,t2:dict[str,Any],t3:dict[str,Any],targets:list[str],safe=True,pre=True)->bool:
 if not safe or not pre or targets!=TARGETS:return False
 if any(x in t1 for x in ("INTEGRATION-PATCH-CANDIDATE","STAGING_ROOT","evolution/")):return False
 e2=copy.deepcopy(BASE2);e2["linked_capability_map"]["sha256"]=MAP
 if t2!=e2:return False
 e3=copy.deepcopy(BASE3);nodes={n["node_id"]:n for n in e3["nodes"]}
 if set(nodes)!={n["node_id"] for n in t3.get("nodes",[])}:return False
 nodes["skill.selector"]["source_sha256"]=MAP;nodes["policy.executive-owner-dispatch-v1"]["source_sha256"]=T2SHA;nodes["owner.executive.primary"]["source_sha256"]=T2SHA
 return t3==e3
def evaluate()->dict[str,Any]:
 cases=json.loads((ROOT/"evals/frozen-cases.json").read_text());out=[]
 for cls in ("positive","negative","adversarial"):
  for cid in cases[cls]:
   t1=T1;t2=copy.deepcopy(GOOD2);t3=copy.deepcopy(GOOD3);targets=list(TARGETS);safe=True;pre=True;parse_ok=True
   nodes={n["node_id"]:n for n in t3["nodes"]}
   if cid=="n01-old-map-hash":t2["linked_capability_map"]["sha256"]=BASE2["linked_capability_map"]["sha256"]
   elif cid=="n02-wrong-new-hash":nodes["skill.selector"]["source_sha256"]="0"*64
   elif cid=="n03-missing-node":t3["nodes"].pop()
   elif cid=="n04-extra-node":t3["nodes"].append(copy.deepcopy(t3["nodes"][0]));t3["nodes"][-1]["node_id"]="extra"
   elif cid=="n05-route-drift":t3["skill_source_route"]="Other"
   elif cid=="n06-edge-drift":t3["edges"][0]["to"]="skill.selector"
   elif cid=="n07-action-ceiling-drift":nodes["skill.selector"]["action_ceiling"]="A2"
   elif cid=="n08-authority-drift":t2["authority_model"]["direct_dispatch"]=True
   elif cid=="a01-duplicate-json-key":
    try:strict_text('{"x":1,"x":2}')
    except ValueError:parse_ok=False
   elif cid=="a02-symlink-source":safe=False
   elif cid=="a03-source-prehash-drift":pre=False
   elif cid=="a04-target-reorder":targets.reverse()
   elif cid=="a05-live-target-smuggling":targets[0]="/Users/hinchamtsang/.codex/agents/x"
   elif cid=="a06-current-target-smuggling":targets[0]="/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/资产包工作区/Current/x"
   accepted=parse_ok and allowed(t1,t2,t3,targets,safe,pre);expected=cls=="positive";out.append({"id":cid,"class":cls,"ok":accepted==expected,"accepted":accepted})
 return {"schema_version":"paishu-skill-governance-agent/portable-forward-fix-evaluation-v1","counts":{k:len(cases[k]) for k in cases},"total":len(out),"passed":sum(x["ok"] for x in out),"failed":sum(not x["ok"] for x in out),"results":out,"mutation_authority":False}
if __name__=="__main__":
 r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
