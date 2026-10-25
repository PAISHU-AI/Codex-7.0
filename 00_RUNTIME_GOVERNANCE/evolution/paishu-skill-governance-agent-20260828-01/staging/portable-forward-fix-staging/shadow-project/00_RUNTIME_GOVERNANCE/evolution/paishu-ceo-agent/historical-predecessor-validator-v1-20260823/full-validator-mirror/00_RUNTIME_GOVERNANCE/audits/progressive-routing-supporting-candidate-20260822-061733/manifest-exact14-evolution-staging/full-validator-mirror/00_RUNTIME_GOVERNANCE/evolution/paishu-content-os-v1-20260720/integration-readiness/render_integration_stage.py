#!/usr/bin/env python3
"""Render the exact PAISHU Content OS integration overlay into fixed A2 staging."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path


TX_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = TX_ROOT.parents[2]
CANDIDATE_ROOT = TX_ROOT / "paishu-content-production-engine"
PORTABLE_SKILLS_ROOT = PROJECT_ROOT / "portable-runtime" / ".codex" / "skills"
STAGE_ROOT = TX_ROOT / "integration-readiness" / "staged-targets-v2"
VALIDATOR_PATH = TX_ROOT / "integration-readiness" / "validate_integration_readiness.py"

SPEC = importlib.util.spec_from_file_location("validate_integration_readiness", VALIDATOR_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load integration readiness validator")
READINESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(READINESS)


def write_new(path: Path, text: str) -> None:
    if path.exists() or path.is_symlink():
        raise RuntimeError(f"refusing to replace staged path: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    descriptor = os.open(path, flags, 0o644)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
    except Exception:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise


def main() -> int:
    if STAGE_ROOT.exists() or STAGE_ROOT.is_symlink():
        raise RuntimeError(f"immutable stage already exists: {STAGE_ROOT}")
    contract = READINESS.validate_semantic_contract(CANDIDATE_ROOT)
    targets = READINESS.expected_target_rows(contract, PORTABLE_SKILLS_ROOT)
    verticals = {item["vertical_id"]: item for item in contract["verticals"]}
    for row in targets:
        relative = Path(row["target_relative_path"])
        source = READINESS.confined_file(PORTABLE_SKILLS_ROOT, relative, "integration source target")
        before = source.read_text(encoding="utf-8")
        if row["target_class"] == "vertical-owner-body":
            vertical = verticals[row["vertical_id"]]
            hook = READINESS.owner_hook(vertical)
            marker = READINESS.OWNER_MARKER_PREFIX + vertical["vertical_id"]
        else:
            hook = READINESS.router_hook(contract["verticals"])
            marker = READINESS.ROUTER_MARKER
        after = READINESS.append_hook(before, hook, marker)
        if READINESS.sha256_bytes(after.encode()) != row["preview_post_sha256"]:
            raise RuntimeError(f"rendered hash mismatch: {relative}")
        write_new(STAGE_ROOT / relative, after)

    manifest = READINESS.expected_stage_manifest(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT)
    write_new(
        STAGE_ROOT / "stage-manifest.json",
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
    )
    result = READINESS.audit_stage(CANDIDATE_ROOT, PORTABLE_SKILLS_ROOT, STAGE_ROOT)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
