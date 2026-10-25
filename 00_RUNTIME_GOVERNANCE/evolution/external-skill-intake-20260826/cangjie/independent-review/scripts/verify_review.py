#!/usr/bin/env python3
"""Read-only verifier for the RIA-TV++ independent-review artifacts."""

import argparse
import hashlib
import json
import re
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_state(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    source = re.search(r"^source_sha256:\s*([0-9a-f]{64})$", text, re.M)
    if not source:
        raise ValueError("state lacks source_sha256")
    artifacts = []
    for match in re.finditer(r"^\s+- path:\s*(.+)\n\s+sha256:\s*([0-9a-f]{64})$", text, re.M):
        artifacts.append((match.group(1).strip(), match.group(2)))
    return {"source_sha256": source.group(1), "artifacts": artifacts}


def verify_state(state_path: Path, source_path: Path, root: Path) -> dict:
    state = parse_state(state_path)
    issues = []
    actual_source = sha256(source_path)
    if actual_source != state["source_sha256"]:
        issues.append({"kind": "source_fingerprint_drift", "earliest_stage": "intake", "expected": state["source_sha256"], "actual": actual_source})
    for rel, expected in state["artifacts"]:
        target = (root / rel).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            issues.append({"kind": "artifact_path_escape", "path": rel})
            continue
        if not target.is_file():
            issues.append({"kind": "missing_artifact", "path": rel})
        elif sha256(target) != expected:
            issues.append({"kind": "artifact_hash_drift", "path": rel, "expected": expected, "actual": sha256(target)})
    return {"resumable": not issues, "issues": issues, "checked_artifacts": len(state["artifacts"])}


def verify_evals(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    cases = payload.get("cases", [])
    required = {"should_trigger", "should_not_trigger", "sibling_decoy", "boundary"}
    kinds = {case.get("kind") for case in cases}
    failures = [case.get("id") for case in cases if not case.get("pass") or case.get("selected") != case.get("expected")]
    negative_failures = [case.get("id") for case in cases if case.get("kind") in {"should_not_trigger", "sibling_decoy"} and (not case.get("pass") or case.get("selected") != case.get("expected"))]
    return {
        "valid": bool(cases) and required.issubset(kinds) and not failures and not negative_failures,
        "total": len(cases),
        "failures": failures,
        "negative_and_decoy_failures": negative_failures,
        "kinds": sorted(kinds),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--evals", type=Path, required=True)
    args = parser.parse_args()
    state_result = verify_state(args.state, args.source, args.root)
    eval_result = verify_evals(args.evals)
    result = {"state": state_result, "evals": eval_result, "pass": state_result["resumable"] and eval_result["valid"]}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if result["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
