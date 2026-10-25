#!/usr/bin/env python3
"""True no-write preflight for the exact three-target Live plan."""

from __future__ import annotations

import argparse, hashlib, json, stat
from pathlib import Path


def sha_bytes(data): return hashlib.sha256(data).hexdigest()
def sha(path): return sha_bytes(path.read_bytes())
def canonical(value): return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
def tree_hash(root):
    if not root.is_dir() or root.is_symlink(): return None
    rows=[]
    for p in root.rglob("*"):
        if p.is_symlink(): raise ValueError(f"symlink:{p}")
        if p.is_file() and p.name!=".DS_Store" and "__pycache__" not in p.parts and p.suffix not in {".pyc",".pyo"}:
            r=p.relative_to(root).as_posix(); rows.append((r,f"{sha(p)}  ./{r}\n"))
    return "sha256:"+sha_bytes("".join(x for _,x in sorted(rows)).encode())
def inventory(root):
    return [{"path":p.relative_to(root).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size,"mode":f"0o{stat.S_IMODE(p.stat().st_mode):03o}"} for p in sorted(x for x in root.rglob("*") if x.is_file() and x.name!=".DS_Store" and "__pycache__" not in x.parts and x.suffix not in {".pyc",".pyo"})]


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--check",action="store_true",required=True); ap.add_argument("--plan",type=Path,required=True); ap.add_argument("--workspace-root",type=Path,required=True); a=ap.parse_args()
    workspace=a.workspace_root.resolve(strict=True); plan_path=a.plan.resolve(strict=True); root=plan_path.parent; p=json.loads(plan_path.read_text()); e=[]
    subject=dict(p); embedded=subject.pop("plan_sha256",None)
    if p.get("schema")!="paishu-live-skill-sync-plan/v2": e.append("schema")
    if embedded!=sha_bytes(canonical(subject)): e.append("plan-digest")
    if p.get("target_set_sha256")!=sha_bytes(canonical(p.get("targets",[]))): e.append("target-set")
    if p.get("logical_target_count")!=3 or len(p.get("targets",[]))!=3: e.append("target-count")
    if p.get("mutation_authority") is not False or p.get("authorized_now") is not False or p.get("platform_permission_confirmed") is not False or p.get("apply_performed") is not False: e.append("authority")
    predecessor=p.get("predecessor",{})
    if predecessor.get("plan_sha256")!="80697e0a64150f5f5868746c2ac493b22ca31c8a8d7b1648248d4033b9c32bf2" or predecessor.get("authorization_transferable") is not False: e.append("predecessor")
    attempt=root/predecessor.get("attempt_receipt","")
    if not attempt.is_file() or attempt.is_symlink() or sha(attempt)!=predecessor.get("attempt_receipt_sha256"): e.append("predecessor-receipt")
    boundary=p.get("authorization_boundary",{})
    if boundary.get("predecessor_authorization_transferable") is not False or boundary.get("user_a2_required") is not True or boundary.get("platform_permission_required") is not True: e.append("authorization-boundary")
    if "postgate_argv" in p: e.append("legacy-postgate-field")
    precleanup=p.get("postgate_argv_precleanup",[]); aftercleanup=p.get("postgate_argv_after_cleanup",[])
    if not precleanup or len(aftercleanup)!=1: e.append("postgate-phases")
    if any("validate_residual_audit.py" in token for gate in precleanup for token in gate.get("argv",[])): e.append("residual-before-cleanup")
    if not any("validate_residual_audit.py" in token for token in aftercleanup[0].get("argv",[])): e.append("residual-after-cleanup-missing")
    live=Path(p["live_root"])
    if live!=Path("/Users/hinchamtsang/.codex/skills") or not live.is_dir() or live.is_symlink(): e.append("live-root")
    h=p["handler"]
    if sha(root/h["path"])!=h["sha256"] or sha(root/h["authorization_schema"])!=h["authorization_schema_sha256"]: e.append("handler")
    pm=root/p["preimages"]["manifest"]
    if sha(pm)!=p["preimages"]["manifest_sha256"]: e.append("preimages")
    pre=json.loads(pm.read_text()); by={x["target"]:x for x in pre["records"]}
    if pre.get("record_count")!=3: e.append("preimage-count")
    for record in p["source_evidence"].values():
        if sha(root/record["path"])!=record["sha256"]: e.append("source-evidence")
    for asset in p["validation_assets"]:
        path=Path(asset["path"]); path=path if asset["path_scope"]=="absolute" else workspace/path
        if not path.is_file() or path.is_symlink() or sha(path)!=asset["sha256"]: e.append("validation-asset")
    allowed={"paishu-srt-whiteboard-animation","37-skill-distillation-pro","yonghu-preferences/user-skills/installed-professional-skills-index.md"}
    for t in p["targets"]:
        src=root/t["source"]; target=live/t["target"]
        if t["target"] not in allowed or t["absolute_target"]!=str(target): e.append("target-scope")
        if t["kind"]=="skill-tree":
            if tree_hash(src)!=t["post_tree_sha256"] or inventory(src)!=t["post_inventory"]: e.append("post-tree")
            if t["operation"]=="create-exact-tree":
                if target.exists() or by[t["target"]]["kind"]!="absent": e.append("white-absent")
            else:
                if tree_hash(target)!=t["pre_tree_sha256"] or inventory(target)!=t["pre_inventory"]: e.append("live-pre-tree")
                if tree_hash(root/t["preimage"])!=t["preimage_tree_sha256"]: e.append("frozen-tree")
        else:
            if not src.is_file() or sha(src)!=t["post_sha256"] or sha(target)!=t["pre_sha256"] or sha(root/t["preimage"])!=t["preimage_sha256"]: e.append("index-binding")
    if (root/"authorization.json").exists(): e.append("authorization-artifact-present")
    out={"schema":"paishu-live-sync-plan-check/v1","ok":not e,"plan_sha256":embedded,"plan_file_sha256":sha(plan_path),"target_set_sha256":p["target_set_sha256"],"target_count":3,"persistent_write":False,"errors":e}; print(json.dumps(out,indent=2)); raise SystemExit(0 if not e else 1)
if __name__=="__main__": main()
