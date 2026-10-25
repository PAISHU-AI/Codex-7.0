#!/usr/bin/env python3
"""Fail-closed validator for future project-validator evolution bundles."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
PROJECT = Path(__file__).resolve().parents[1]
SCHEMA = "paishu/project-validator-evolution-waiting-v1"
ALLOWED = {"scripts/validate_paishu_ceo_agent.py", "tests/test_validate_paishu_ceo_agent_preservation.py"}
def digest(path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()
def main() -> int:
    p=argparse.ArgumentParser();p.add_argument("--validate-waiting",type=Path,required=True);a=p.parse_args();v=json.loads(a.validate_waiting.read_text(encoding="utf-8"))
    if set(v)!={"schema_version","transaction_id","approved","mutation_authority","validator_target","test_target","frozen_evaluation"}: raise SystemExit("waiting packet field set is invalid")
    if v["schema_version"]!=SCHEMA or v["approved"] is not False or v["mutation_authority"] is not False: raise SystemExit("waiting packet grants forbidden authority")
    for key in ("validator_target","test_target"):
        row=v[key]
        if not isinstance(row,dict) or set(row)!={"path","pre_sha256"} or row["path"] not in ALLOWED: raise SystemExit("target escapes project-validator allowlist")
        target=PROJECT/row["path"]
        if not target.is_file() or target.is_symlink() or digest(target)!=row["pre_sha256"]: raise SystemExit("target pre-hash drift")
    print(json.dumps({"ok":True,"mutation_performed":False,"apply_available":False}))
    return 0
if __name__=="__main__": raise SystemExit(main())
