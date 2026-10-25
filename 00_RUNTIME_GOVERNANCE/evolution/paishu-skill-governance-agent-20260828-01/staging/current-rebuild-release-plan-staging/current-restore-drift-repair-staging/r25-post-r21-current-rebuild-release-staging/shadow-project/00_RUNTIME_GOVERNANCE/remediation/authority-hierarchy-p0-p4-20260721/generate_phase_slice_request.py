#!/usr/bin/env python3
"""Create one no-authority A3 phase-slice request from a frozen parent finding."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
BUNDLE = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-032819-authority-hierarchy-p0-p4-successor.json"
FINDINGS = {
    "G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT",
    "G09-PROJECT-EVIDENCE-HASH-DRIFT",
    "G12-CLEANER-P0-P4-SCHEMA-MIGRATION",
}


parser = argparse.ArgumentParser()
parser.add_argument("--finding-id", choices=sorted(FINDINGS), required=True)
args = parser.parse_args()
spec = importlib.util.spec_from_file_location("authority_slice_queue", ENGINE_PATH)
if spec is None or spec.loader is None:
    raise SystemExit("cannot load queue engine")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
queue = engine.load_queue(QUEUE_PATH)
record = queue["tasks"].get(f"REMEDIATE-FINDING-{args.finding_id}")
parent = record.get("definition", {}).get("finding_binding") if isinstance(record, dict) else None
if not isinstance(parent, dict) or parent.get("targets_bound") is not True:
    raise SystemExit("parent finding is not target-bound")
targets = parent["target_realpaths"]
project = Path(queue["project_root"]).resolve()
if any(not Path(target).is_relative_to(project) for target in targets):
    raise SystemExit("A3 source slice contains an out-of-project target")

value = {
    "schema_version": engine.PHASE_SLICE_REQUEST_SCHEMA,
    "queue_id": queue["queue_id"],
    "parent_finding_id": args.finding_id,
    "parent_binding_digest": engine.parent_finding_binding_digest(parent),
    "plan_digest": queue["plan_digest"],
    "target_bindings_digest": queue["target_bindings_digest"],
    "binding_revision": queue["revision"],
    "engine_sha256": engine.engine_sha256(),
    "creator": "rule-governor",
    "rationale": "Partition the frozen project and canonical Portable targets into one exact A3 source phase without granting mutation authority.",
    "issued_at": engine.now(),
    "remediation_authority": False,
    "sensitive_data_included": False,
    "raw_session_content_included": False,
    "slices": [{"phase": "A3", "target_realpaths": targets}],
}
output = BUNDLE / f"PHASE-SLICE-{args.finding_id}.json"
temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
os.chmod(temporary, 0o600)
os.replace(temporary, output)
print(json.dumps({"ok": True, "finding_id": args.finding_id, "binding_revision": queue["revision"], "output": str(output)}, sort_keys=True))
