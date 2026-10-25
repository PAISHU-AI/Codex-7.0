#!/usr/bin/env python3
"""Freeze exact targets for the three approval-required findings."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
BUNDLE = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-032819-authority-hierarchy-p0-p4-successor.json"
MANIFEST_PATH = BUNDLE / "CANDIDATE-MANIFEST.json"
OUTPUT = BUNDLE / "REMEDIATE-TARGET-BINDINGS.json"


spec = importlib.util.spec_from_file_location("authority_binding_queue", ENGINE_PATH)
if spec is None or spec.loader is None:
    raise SystemExit("cannot load queue engine")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
queue = engine.load_queue(QUEUE_PATH)
record = queue["tasks"].get("REMEDIATE-TARGET-BINDINGS")
if not isinstance(record, dict) or record.get("status") != "RUNNING":
    raise SystemExit("REMEDIATE-TARGET-BINDINGS must be RUNNING")

manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
if manifest.get("queue_id") != queue["queue_id"] or manifest.get("audit_id") != queue["audit_lineage"]["audit_id"]:
    raise SystemExit("candidate lineage mismatch")

grouped: dict[str, list[str]] = {
    "G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT": [],
    "G12-CLEANER-P0-P4-SCHEMA-MIGRATION": [],
}
for row in manifest.get("targets", []):
    finding_id = row.get("finding_id")
    if finding_id not in grouped:
        raise SystemExit(f"unexpected candidate finding: {finding_id}")
    target = row.get("target_realpath")
    if not isinstance(target, str) or engine.sha256_path(Path(target)) != row.get("pre_sha256"):
        raise SystemExit(f"candidate pre-hash drift: {target}")
    grouped[finding_id].append(target)
for finding_id, targets in grouped.items():
    grouped[finding_id] = sorted(set(targets))
    if not grouped[finding_id]:
        raise SystemExit(f"candidate has no target for {finding_id}")

g09_targets = [
    str((ROOT / "docs/memory/evidence/index.jsonl").resolve()),
    str((ROOT / "docs/memory/invalidations.jsonl").resolve()),
    str((ROOT / "docs/knowledge/project-graph.json").resolve()),
]


def binding(finding_id: str, targets: list[str], scope: str) -> dict[str, object]:
    return {
        "finding_id": finding_id,
        "target_realpaths": targets,
        "current_pre_hashes": {target: engine.sha256_path(Path(target)) for target in targets},
        "compensation_scope": scope,
    }


rows = [
    binding("G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT", grouped["G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT"], "authority-hierarchy-source-and-contracts"),
    binding("G09-PROJECT-EVIDENCE-HASH-DRIFT", g09_targets, "append-only-evidence-and-derived-project-graph"),
    binding("G12-CLEANER-P0-P4-SCHEMA-MIGRATION", grouped["G12-CLEANER-P0-P4-SCHEMA-MIGRATION"], "cleaner-p0-p4-source-schema-engine-tests"),
]
value = {
    "schema_version": engine.RESULT_SCHEMA,
    "task_id": "REMEDIATE-TARGET-BINDINGS",
    "outcome": "SUCCEEDED",
    "redacted_summary": "Frozen exact current pre-hashes for the isolated authority hierarchy candidate, Cleaner P0-P4 candidate, and append-only G09 evidence refresh; manual-only G08, G11, and G15 findings have no mutation targets in this transaction.",
    "evidence_refs": [
        "candidate-manifest:CANDIDATE-MANIFEST.json",
        "finding:G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT",
        "finding:G09-PROJECT-EVIDENCE-HASH-DRIFT",
        "finding:G12-CLEANER-P0-P4-SCHEMA-MIGRATION",
        "authority:not-granted-by-binding",
    ],
    "sensitive_data_included": False,
    "raw_session_content_included": False,
    "runtime_mutation": False,
    "finding_bindings": rows,
}
engine.validate_result(value, "REMEDIATE-TARGET-BINDINGS", record)
engine.apply_target_bindings(json.loads(json.dumps(queue)), rows)
temporary = OUTPUT.with_name(f".{OUTPUT.name}.tmp-{os.getpid()}")
temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
os.chmod(temporary, 0o600)
os.replace(temporary, OUTPUT)
print(json.dumps({"ok": True, "finding_binding_count": len(rows), "output": str(OUTPUT)}, sort_keys=True))
