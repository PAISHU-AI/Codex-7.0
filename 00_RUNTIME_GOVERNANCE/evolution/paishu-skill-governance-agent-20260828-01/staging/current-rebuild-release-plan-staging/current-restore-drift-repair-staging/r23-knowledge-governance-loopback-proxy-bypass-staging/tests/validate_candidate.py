#!/usr/bin/env python3
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import stat


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[6]
BASELINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"
CANDIDATE = ROOT / "candidate/knowledge_governance.py"
BASELINE_SHA256 = "287a693bfffc79eaecc94857fa288fbf48a446d0579a3029a1c57a8d8bb03d1b"


def keyed_nodes(tree: ast.Module) -> dict[str, ast.AST]:
    rows = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            rows[f"{type(node).__name__}:{node.name}"] = node
    return rows


def calls(node: ast.AST) -> set[str]:
    found = set()
    for item in ast.walk(node):
        if not isinstance(item, ast.Call):
            continue
        if isinstance(item.func, ast.Name):
            found.add(item.func.id)
        elif isinstance(item.func, ast.Attribute):
            found.add(item.func.attr)
    return found


def main() -> int:
    baseline_bytes = BASELINE.read_bytes()
    candidate_bytes = CANDIDATE.read_bytes()
    baseline = ast.parse(baseline_bytes)
    candidate = ast.parse(candidate_bytes)
    base_nodes = keyed_nodes(baseline)
    cand_nodes = keyed_nodes(candidate)
    allowed = {"FunctionDef:request_json", "ClassDef:_LoopbackRedirectHandler"}
    assert hashlib.sha256(baseline_bytes).hexdigest() == BASELINE_SHA256
    assert set(cand_nodes) - set(base_nodes) == {"ClassDef:_LoopbackRedirectHandler"}
    assert set(base_nodes) - set(cand_nodes) == set()
    for key, node in base_nodes.items():
        if key not in allowed:
            assert ast.dump(node, include_attributes=False) == ast.dump(cand_nodes[key], include_attributes=False), key
    request_calls = calls(cand_nodes["FunctionDef:request_json"])
    assert {"loopback_service_url", "build_opener", "ProxyHandler", "_LoopbackRedirectHandler", "open"} <= request_calls
    assert "urlopen" not in request_calls
    redirect_calls = calls(cand_nodes["ClassDef:_LoopbackRedirectHandler"])
    assert {"urlparse", "loopback_service_url", "redirect_request"} <= redirect_calls
    assert candidate_bytes.count(b"ProxyHandler({})") == 1
    assert candidate_bytes.count(b"X-PAISHU-KB-Token") == baseline_bytes.count(b"X-PAISHU-KB-Token")
    assert candidate_bytes.count(b"/v1/collections") == baseline_bytes.count(b"/v1/collections")
    assert candidate_bytes.count(b"/v1/dashboard") == baseline_bytes.count(b"/v1/dashboard")
    assert candidate_bytes.count(b"/v1/documents/manifest") == baseline_bytes.count(b"/v1/documents/manifest")
    assert candidate_bytes.count(b"HTTPError") == baseline_bytes.count(b"HTTPError")
    st = CANDIDATE.lstat()
    assert stat.S_ISREG(st.st_mode) and not CANDIDATE.is_symlink() and st.st_nlink == 1 and stat.S_IMODE(st.st_mode) == 0o644
    result = {
        "schema_version": "paishu/r23-candidate-validation-v1",
        "baseline_sha256": "sha256:" + hashlib.sha256(baseline_bytes).hexdigest(),
        "candidate_sha256": "sha256:" + hashlib.sha256(candidate_bytes).hexdigest(),
        "candidate_size": len(candidate_bytes),
        "candidate_mode": stat.S_IMODE(st.st_mode),
        "unchanged_definition_count": len(base_nodes) - 1,
        "new_definitions": ["_LoopbackRedirectHandler"],
        "changed_definitions": ["request_json"],
        "route_token_error_semantics_preserved": True,
        "valid": True,
    }
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
