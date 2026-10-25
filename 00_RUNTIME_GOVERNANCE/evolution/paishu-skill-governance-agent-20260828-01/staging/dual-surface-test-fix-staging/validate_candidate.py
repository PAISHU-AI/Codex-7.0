#!/usr/bin/env python3
import ast
import difflib
import hashlib
import json
import os
import stat
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
SOURCE = PROJECT / "portable-runtime/.codex/agents/paishu-skill-governance-agent/tests/test_frozen_evaluation.py"
CANDIDATE = Path(__file__).parent / "candidate/test_frozen_evaluation.py"
PRE = "239d03c263267811a79613caf87907a6bc55f01725ef0f1b16580fd600ab56c3"
POST = "404d1d61db5a7463dbcd81921ca7359c2d48e35e0682070ca48d8e9235a9f6d3"

def safe_regular(path, mode=0o644):
    try:
        item = os.lstat(path)
    except FileNotFoundError:
        return ["missing"]
    errors = []
    if not stat.S_ISREG(item.st_mode) or stat.S_ISLNK(item.st_mode) or item.st_nlink != 1:
        errors.append("unsafe")
    if stat.S_IMODE(item.st_mode) != mode:
        errors.append("mode")
    return errors

def validate_binding(target, expected_target):
    raw = os.fspath(target)
    if "\x00" in raw:
        return {"ok": False, "errors": ["target_nul"]}
    errors = []
    if any(part in (".", "..") for part in Path(raw).parts):
        errors.append("target_lexical_escape")
    if Path(raw) != Path(expected_target):
        errors.append("target_smuggling")
    errors.extend("target_" + item for item in safe_regular(Path(target)))
    return {"ok": not errors, "errors": errors}

def method_map(tree):
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FrozenEvaluationTests":
            return {child.name: ast.dump(child, include_attributes=False) for child in node.body if isinstance(child, ast.FunctionDef)}
    return {}

def validate(source=SOURCE, candidate=CANDIDATE):
    errors = []
    for label, path in (("source", source), ("candidate", candidate)):
        errors.extend(label + "_" + item for item in safe_regular(path))
    if errors:
        return {"ok": False, "errors": errors}
    before = source.read_text(encoding="utf-8")
    after = candidate.read_text(encoding="utf-8")
    if hashlib.sha256(source.read_bytes()).hexdigest() != PRE:
        errors.append("prehash")
    if hashlib.sha256(candidate.read_bytes()).hexdigest() != POST:
        errors.append("posthash")
    if "/Users/hinchamtsang/.codex/agents" in after or "PROJECT_ROOT" in after or "PORTABLE_AGENTS_ROOT" in after:
        errors.append("cross_surface_model")
    for marker in ("ACTIVE_AGENTS_ROOT = AGENT_ROOT.parent", "path.is_relative_to(ACTIVE_AGENTS_ROOT)", "test_integrated_active_sources_match_hashes_and_legal_semantics"):
        if marker not in after:
            errors.append("missing_active_semantics")
    before_tree = ast.parse(before)
    after_tree = ast.parse(after)
    before_imports = [ast.dump(node) for node in before_tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    after_imports = [ast.dump(node) for node in after_tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    if before_imports != after_imports:
        errors.append("import_drift")
    before_methods = method_map(before_tree)
    after_methods = method_map(after_tree)
    for name, value in before_methods.items():
        if name != "test_integrated_portable_sources_match_hashes_and_legal_semantics" and after_methods.get(name) != value:
            errors.append("unrelated_method_drift")
    expected_methods = set(before_methods) - {"test_integrated_portable_sources_match_hashes_and_legal_semantics"}
    expected_methods.add("test_integrated_active_sources_match_hashes_and_legal_semantics")
    if set(after_methods) != expected_methods:
        errors.append("method_set_drift")
    operations = [item for item in difflib.SequenceMatcher(a=before.splitlines(), b=after.splitlines()).get_opcodes() if item[0] != "equal"]
    if len(operations) > 4:
        errors.append("diff_scope")
    return {"ok": not errors, "errors": errors, "pre": PRE, "post": POST, "diff_hunks": len(operations)}

if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, sort_keys=True, indent=2))
    raise SystemExit(0 if result["ok"] else 1)
