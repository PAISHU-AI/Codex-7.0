#!/usr/bin/env python3
"""Validate the PAISHU progressive-routing Shadow registry without activating it."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from typing import Any
AGENT_ROOT=Path(__file__).resolve().parents[1]
REGISTRY=AGENT_ROOT/"contracts/progressive-routing-registry.json"; SCHEMAS=(AGENT_ROOT/"contracts/schemas/progressive-routing-registry-v1.schema.json",AGENT_ROOT/"contracts/schemas/progressive-routing-node-receipt-l1-v1.schema.json",AGENT_ROOT/"contracts/schemas/progressive-routing-node-receipt-l2-v1.schema.json")
CATALOG=AGENT_ROOT/"contracts/executable-task-catalog.json"; CAPABILITIES=AGENT_ROOT/"contracts/internal-capability-registry.json"
GATES=["CEO_SCOPE_V1","CLEANER_SCOPE_V1","GOVERNANCE_MASTER_SCOPE_V1","CONTENT_DESIGN_SCOPE_V1","EXECUTIVE_OWNER_DISPATCH_V1","OWNER_SKILL_SELECTION"]; ID=re.compile(r"^[a-z0-9][a-z0-9._-]+$")
def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path:Path)->dict[str,Any]:
    if not path.is_file() or path.is_symlink():raise ValueError(f"missing regular file: {path}")
    value=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value,dict):raise ValueError(f"object required: {path}")
    return value
def resolve_project_root(explicit:Path|None=None)->Path:
    suffix=("portable-runtime",".codex","agents","paishu-ceo-agent")
    if explicit is None:
        parts=AGENT_ROOT.parts
        if len(parts)<len(suffix) or tuple(parts[-len(suffix):])!=suffix:raise ValueError("project root unavailable; pass --project-root")
        candidate=Path(*parts[:-len(suffix)])
    else:
        if not explicit.is_absolute():raise ValueError("project root must be absolute")
        candidate=explicit
    resolved=candidate.resolve(strict=True)
    if resolved!=candidate or candidate.is_symlink() or not candidate.is_dir():raise ValueError("project root must be canonical non-symlink directory")
    markers=(candidate/"AGENTS.md",candidate/"00_RUNTIME_GOVERNANCE/state/runtime-version.json",candidate/"portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json")
    if any(not x.is_file() or x.is_symlink() for x in markers):raise ValueError("project root markers are missing or unsafe")
    return candidate
def project_file(raw:str,project:Path)->Path:
    p=Path(raw); p=(project/p).resolve(strict=True) if not p.is_absolute() else p.resolve(strict=True)
    if project!=p and project not in p.parents:raise ValueError(f"path escapes project: {raw}")
    if not p.is_file() or p.is_symlink():raise ValueError(f"regular file required: {raw}")
    return p
def validate(project_root:Path|None=None)->dict[str,Any]:
    errors=[]; project=resolve_project_root(project_root); r=load(REGISTRY)
    if r.get("schema_version")!="paishu-progressive-routing-registry/v1":errors.append("schema_version mismatch")
    if r.get("status")!="shadow" or r.get("authority_scope")!="canonical-portable-shadow-only":errors.append("Shadow authority mismatch")
    if r.get("skill_source_route")!="PAISHU Source Route":errors.append("Skill source route mismatch")
    if r.get("gate_order")!=GATES:errors.append("exact V1 gate order mismatch")
    if r.get("mutation_authority") is not False or r.get("runtime_mutation_performed") is not False:errors.append("Shadow mutation authority forbidden")
    if r.get("catalog_sha256")!=sha(CATALOG):errors.append("catalog hash mismatch")
    if r.get("capability_registry_sha256")!=sha(CAPABILITIES):errors.append("capability registry hash mismatch")
    if r.get("freshness_status")!="shadow" or r.get("supersedes")!=[] or r.get("superseded_by")!=[]:errors.append("freshness/supersession mismatch")
    nodes=r.get("nodes",[]); edges=r.get("edges",[]); node_map={}; edge_map={}
    for row in nodes if isinstance(nodes,list) else []:
        nid=row.get("node_id") if isinstance(row,dict) else None
        if not isinstance(nid,str) or not ID.fullmatch(nid) or nid in node_map:errors.append(f"invalid node: {nid}");continue
        node_map[nid]=row
        try:
            source=project_file(row["canonical_source_path"],project)
            if row.get("source_sha256")!=sha(source):errors.append(f"source hash mismatch: {nid}")
            project_file(row["human_projection_path"],project)
        except Exception as exc:errors.append(f"{nid}: {exc}")
    graph={key:[] for key in node_map}
    for row in edges if isinstance(edges,list) else []:
        eid=row.get("edge_id") if isinstance(row,dict) else None
        if not isinstance(eid,str) or eid in edge_map:errors.append(f"invalid edge: {eid}");continue
        edge_map[eid]=row
        if row.get("from") not in node_map or row.get("to") not in node_map:errors.append(f"missing edge endpoint: {eid}")
        else:graph[row["from"]].append(row["to"])
    for nid,row in node_map.items():
        for eid in row.get("allowed_next_route_edges",[]):
            if eid not in edge_map or edge_map[eid].get("from")!=nid:errors.append(f"edge reference mismatch: {nid}/{eid}")
        for target in row.get("allowed_next_read",[]):
            if target in node_map:graph[nid].append(target)
    forbidden={("host.bootstrap","skill.selector"),("agent.paishu-ceo","skill.selector"),("skill.selector","owner.executive.primary"),("owner.executive.primary","agent.paishu-ceo")};bad=[eid for eid,row in edge_map.items() if (row.get("from"),row.get("to")) in forbidden];errors.extend(f"forbidden edge: {x}" for x in bad)
    visiting=set();visited=set()
    def walk(node):
        if node in visiting:return True
        if node in visited:return False
        visiting.add(node)
        if any(walk(t) for t in graph.get(node,[])):return True
        visiting.remove(node);visited.add(node);return False
    cycles=int(any(walk(n) for n in sorted(node_map) if n not in visited));
    if cycles:errors.append("routing cycle detected")
    reachable={"host.bootstrap"};todo=["host.bootstrap"]
    while todo:
        for t in graph.get(todo.pop(),[]):
            if t not in reachable:reachable.add(t);todo.append(t)
    unreachable=sorted(set(node_map)-reachable)
    if unreachable:errors.append(f"unreachable nodes: {unreachable}")
    for schema in SCHEMAS:
        v=load(schema)
        if v.get("$schema")!="https://json-schema.org/draft/2020-12/schema" or v.get("type")!="object":errors.append(f"schema contract mismatch: {schema.name}")
    if "progressive-routing-registry" in (project/"00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"):errors.append("Shadow Registry cannot be a direct Runtime dependency")
    return {"schema_version":"paishu-progressive-routing/validation-v1","ok":not errors,"resolution_status":"resolved","manual_check":False,"status":"shadow","registry_sha256":sha(REGISTRY),"node_count":len(node_map),"edge_count":len(edge_map),"unreachable_count":len(unreachable),"forbidden_edge_count":len(bad),"cycle_count":cycles,"runtime_version_dependency":False,"mutation_authority":False,"direct_dispatch":False,"errors":errors}
def main()->int:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--format",choices=("json","markdown"),default="json");p.add_argument("--project-root",type=Path);a=p.parse_args()
    try:result=validate(a.project_root)
    except Exception as exc:result={"schema_version":"paishu-progressive-routing/validation-v1","ok":False,"resolution_status":"manual_check","manual_check":True,"mutation_authority":False,"direct_dispatch":False,"errors":[str(exc)]}
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True) if a.format=="json" else "\n".join([f"progressive_routing_ok={str(result['ok']).lower()}",*['- '+e for e in result.get('errors',[])]]));return 0 if result["ok"] else 1
if __name__=="__main__":raise SystemExit(main())
