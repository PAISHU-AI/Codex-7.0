#!/usr/bin/env python3
"""Require Skill parity while reporting only unrelated residual Runtime drift."""
from __future__ import annotations
import argparse,json,subprocess
from pathlib import Path
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--check",action="store_true",required=True);ap.add_argument("--workspace-root",type=Path,required=True);a=ap.parse_args();root=a.workspace_root.resolve(strict=True)
 r=subprocess.run(["python3","-B",str(root/"scripts/audit_portable_runtime.py")],cwd=root,text=True,capture_output=True);e=[]
 try:p=json.loads(r.stdout)
 except json.JSONDecodeError:p={};e.append("audit-json")
 diffs=p.get("diffs",{}); parity=p.get("skill_content_parity",{}).get("live_vs_portable",{});routing=p.get("routing",{});sv=p.get("skill_validation",{})
 if diffs.get("codex_skills"):e.append("codex-skill-drift")
 if diffs.get("custom_agents"):e.append("custom-agent-drift")
 if diffs.get("agent_skills"):e.append("agent-skill-drift")
 if parity.get("ok") is not True:e.append("skill-content-parity")
 if routing.get("active_route_ok") is not True or routing.get("missing_routed_skills") or routing.get("unassigned_skills") or routing.get("duplicate_compatibility_mappings"):e.append("routing")
 if sv.get("validator_failures") or sv.get("frontmatter_errors") or sv.get("duplicate_frontmatter_names"):e.append("skill-validation")
 residual={"codex_memory_diff_count":len(diffs.get("codex_memories",[])),"sensitive_name_hit_count":len(p.get("sensitive_name_hits",[])),"overall_audit_ok":p.get("ok"),"audit_returncode":r.returncode}
 print(json.dumps({"schema":"paishu-live-residual-audit/v1","ok":not e,"skill_scope_green":not e,"accepted_unrelated_residual":residual,"fresh_session_discovery":"separate","errors":e},indent=2));raise SystemExit(0 if not e else 1)
if __name__=="__main__":main()
