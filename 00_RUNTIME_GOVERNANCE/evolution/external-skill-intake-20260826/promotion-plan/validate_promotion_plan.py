#!/usr/bin/env python3
"""True no-write pre-state validation for the repaired promotion plan."""

from __future__ import annotations

import argparse
import hashlib
import json
import stat
from pathlib import Path


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def tree_hash(root: Path) -> str | None:
    if not root.is_dir() or root.is_symlink():
        return None
    rows = []
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"symlink:{path}")
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rel = path.relative_to(root).as_posix()
            rows.append((rel, f"{sha(path)}  ./{rel}\n"))
    return "sha256:" + sha_bytes("".join(row for _, row in sorted(rows)).encode())


def inventory(root: Path) -> list[dict[str, object]]:
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts and p.suffix not in {".pyc", ".pyo"}):
        rows.append({"path": path.relative_to(root).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size, "mode": f"0o{stat.S_IMODE(path.stat().st_mode):03o}"})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    args = parser.parse_args()
    project = args.project_root.resolve(strict=True)
    plan_path = (project / args.plan).resolve(strict=True) if not args.plan.is_absolute() else args.plan.resolve(strict=True)
    plan_root = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    errors = []
    embedded = plan.get("plan_sha256")
    subject = dict(plan); subject.pop("plan_sha256", None)
    if embedded != sha_bytes(canonical(subject)): errors.append("plan-digest")
    if plan.get("target_set_sha256") != sha_bytes(canonical(plan.get("targets", []))): errors.append("target-set")
    if plan.get("logical_target_count") != 9 or len(plan.get("targets", [])) != 9: errors.append("target-count")
    if plan.get("mutation_authority") is not False or plan.get("authorized_now") is not False or plan.get("apply_performed") is not False: errors.append("authority")
    handler = plan["handler"]
    if sha(plan_root / handler["path"]) != handler["sha256"] or handler["mutation_authority"] is not False: errors.append("handler")
    if sha(plan_root / handler["authorization_schema"]) != handler["authorization_schema_sha256"]: errors.append("auth-schema")
    preimages = plan["preimages"]
    manifest_path = plan_root / preimages["manifest"]
    if sha(manifest_path) != preimages["manifest_sha256"]: errors.append("preimage-manifest")
    pre_payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    pre_by = {row["target"]: row for row in pre_payload["records"]}
    if pre_payload["record_count"] != 9: errors.append("preimage-count")
    for branch in plan["source_evidence"].values():
        evidence = project / branch["cqo_pass_evidence"]
        if not evidence.is_file() or sha(evidence) != branch["cqo_pass_sha256"]: errors.append("cqo-evidence")
    if sha(plan_root / plan["derived_semantics_evidence"]["path"]) != plan["derived_semantics_evidence"]["sha256"]: errors.append("derived-semantics")
    if sha(plan_root / plan["excluded_reconciliation"]["path"]) != plan["excluded_reconciliation"]["sha256"]: errors.append("excluded-report")
    for target in plan["targets"]:
        source = plan_root / target["source"]
        destination = project / target["target"]
        if target["kind"] == "skill-tree":
            if tree_hash(source) != target["post_tree_sha256"] or inventory(source) != target["post_inventory"]: errors.append(f"post-tree:{target['name']}")
            if target["operation"] == "create-exact-tree":
                if destination.exists() or pre_by[target["target"]]["kind"] != "absent": errors.append("white-absent")
            else:
                if tree_hash(destination) != target["pre_tree_sha256"] or inventory(destination) != target["pre_inventory"]: errors.append("distill-pre")
                frozen = plan_root / target["preimage"]
                if tree_hash(frozen) != target["preimage_tree_sha256"] or tree_hash(frozen) != target["pre_tree_sha256"]: errors.append("distill-frozen")
        else:
            frozen = plan_root / target["preimage"]
            if not source.is_file() or sha(source) != target["post_sha256"] or source.stat().st_size != target["bytes"]: errors.append(f"derived-post:{target['target']}")
            if not destination.is_file() or sha(destination) != target["pre_sha256"]: errors.append(f"derived-pre:{target['target']}")
            if not frozen.is_file() or sha(frozen) != target["preimage_sha256"] or sha(frozen) != target["pre_sha256"]: errors.append(f"derived-frozen:{target['target']}")
    target_text = json.dumps([target["target"] for target in plan["targets"]])
    for prohibited in ("paishu-investment-research-workbench", "PAISHU-Codex-Current", "/Users/hinchamtsang/.codex/"):
        if prohibited in target_text: errors.append("prohibited-target")
    if (plan_root / "derived/00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").exists(): errors.append("runtime-manifest-not-excluded")
    if any("<" in token or ">" in token for argv in plan["check_argv"] for token in argv): errors.append("placeholder-check-argv")
    result = {"schema": "paishu-promotion-plan-check/v2", "ok": not errors, "plan_sha256": embedded, "plan_file_sha256": sha(plan_path), "target_set_sha256": plan["target_set_sha256"], "target_count": len(plan["targets"]), "preimage_record_count": pre_payload["record_count"], "persistent_write": False, "errors": errors}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
