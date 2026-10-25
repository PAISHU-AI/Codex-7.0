#!/usr/bin/env python3
"""Freeze Phase-3 internal vector candidates without granting publication."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


COLLECTION="paishu-global-v4-siliconflow-qwen3-text06b"
AUDIT_FINDING="KG-VECTOR-ENABLED-EXTRA=52"


def digest(value:object)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def build(root:Path,catalog:dict,owner_plan:dict)->dict:
    docs={r["knowledge_id"]:r for r in catalog["documents"]}; targets=[]; excluded=[]
    for row in owner_plan["documents"]:
        if row["recommendation"]!="accept_active": continue
        doc=docs[row["knowledge_id"]]
        if doc["status"]!="active" or doc["freshness_status"]!="current" or doc["owner"]!="PAISHU": raise ValueError("local activation drift")
        if doc["access_tier"]=="confidential": excluded.append(row["knowledge_id"]); continue
        if doc["access_tier"]!="internal": raise ValueError("access drift")
        path=root/doc["document_path"]; targets.append({"knowledge_id":row["knowledge_id"],"external_id":row["knowledge_id"]+".md","canonical_document":doc["document_path"],"sha256":"sha256:"+hashlib.sha256(path.read_bytes()).hexdigest(),"access_tier":"internal","owner":"PAISHU","status":"active","freshness_status":"current"})
    targets.sort(key=lambda r:r["knowledge_id"]); excluded.sort()
    if len(targets)!=8 or len(excluded)!=1: raise ValueError("candidate lane drift")
    contract={"expected_pre_enabled":52,"expected_added":8,"expected_post_enabled":60,"blocked_until":"global audit manifest/external_id contract is upgraded and passes read-only audit","forbidden":["publish while audit contract reports all current documents as extras","confidential projection","disable/delete existing52","collection/provider/model/dimension/schema change"]}
    payload={"collection":COLLECTION,"targets":targets,"excluded_confidential":excluded,"contract":contract,"owner_plan_digest":owner_plan["plan_digest"]}
    return {"schema_version":"paishu/phase3-vector-candidate-plan-v1","collection":COLLECTION,"owner":"PAISHU","access_tier":"internal","target_count":8,"targets":targets,"excluded_confidential":excluded,"contract":contract,"blocking_finding":AUDIT_FINDING,"owner_plan_digest":owner_plan["plan_digest"],"plan_digest":digest(payload),"mutation_authority":False,"provider_called":False,"vector_changed":False,"database_changed":False}


def render(p:dict)->str:
    lines=["# 第三阶段8份Internal向量候选计划","",f"- 计划摘要：`{p['plan_digest']}`",f"- 目标：8份internal，预期52→60",f"- 排除confidential：{len(p['excluded_confidential'])}份",f"- 阻断：`{p['blocking_finding']}`，必须先升级审计manifest/external_id合同并通过只读审计。","- 当前权限：只读候选计划；未调用Provider、未写向量或数据库。","","| knowledge_id | SHA-256 |","|---|---|"]
    for r in p["targets"]: lines.append(f"| {r['knowledge_id']} | `{r['sha256']}` |")
    lines.extend(["","禁止在审计合同未收口前发布；禁止把1份confidential候选混入当前internal集合。",""])
    return "\n".join(lines)


def main()->int:
    p=argparse.ArgumentParser(); p.add_argument("--root",required=True,type=Path); p.add_argument("--catalog",required=True,type=Path); p.add_argument("--owner-plan",required=True,type=Path); p.add_argument("--output-json",required=True,type=Path); p.add_argument("--output-md",required=True,type=Path); a=p.parse_args()
    if a.output_json.exists() or a.output_md.exists(): raise SystemExit("outputs exist")
    r=build(a.root.resolve(),json.loads(a.catalog.read_text()),json.loads(a.owner_plan.read_text())); a.output_json.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); a.output_md.write_text(render(r),encoding="utf-8"); print(json.dumps({"ok":True,"targets":8,"plan_digest":r["plan_digest"],"blocked":True},ensure_ascii=False)); return 0
if __name__=="__main__": raise SystemExit(main())
