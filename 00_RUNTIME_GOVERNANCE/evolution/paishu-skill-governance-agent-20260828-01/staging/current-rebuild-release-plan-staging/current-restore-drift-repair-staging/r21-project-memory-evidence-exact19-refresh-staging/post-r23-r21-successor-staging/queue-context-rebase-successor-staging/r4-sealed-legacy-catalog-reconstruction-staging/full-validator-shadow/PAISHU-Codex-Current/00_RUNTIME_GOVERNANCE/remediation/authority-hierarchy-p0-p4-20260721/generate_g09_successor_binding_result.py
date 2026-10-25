#!/usr/bin/env python3
"""Generate one exact fresh target-binding result for the successor G09 Finding."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-082900-g09-selfhash-successor.json"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/successor-results/REMEDIATE-TARGET-BINDINGS.json"
TASK_ID = "REMEDIATE-TARGET-BINDINGS"
FINDING_ID = "G09-PROJECT-EVIDENCE-HASH-DRIFT"
TARGETS = [
    ROOT / "docs/memory/evidence/index.jsonl",
    ROOT / "docs/memory/invalidations.jsonl",
    ROOT / "docs/knowledge/project-graph.json",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_create(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("target-binding result output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    record = queue.get("tasks", {}).get(TASK_ID)
    finding = queue.get("tasks", {}).get(f"REMEDIATE-FINDING-{FINDING_ID}")
    if not isinstance(record, dict) or record.get("status") != "READY":
        raise SystemExit("target-binding task is not ready")
    binding = finding.get("definition", {}).get("finding_binding") if isinstance(finding, dict) else None
    if not isinstance(binding, dict) or binding.get("finding_id") != FINDING_ID or binding.get("targets_bound") is not False:
        raise SystemExit("fresh G09 finding binding is unavailable")
    real_targets = [path.resolve() for path in TARGETS]
    if any(not path.is_file() or path.is_symlink() for path in real_targets):
        raise SystemExit("G09 target is unavailable or unsafe")
    value = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": TASK_ID,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Fresh G09 binding freezes only the three project evidence and graph targets; it grants no mutation authority.",
        "evidence_refs": [
            "audit:PAISHU-Codex-Global-Audit-20260721-082900",
            "finding:G09-PROJECT-EVIDENCE-HASH-DRIFT",
            "boundary:three-project-targets-only",
        ],
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "finding_bindings": [{
            "finding_id": FINDING_ID,
            "target_realpaths": [str(path) for path in real_targets],
            "current_pre_hashes": {str(path): sha256_file(path) for path in real_targets},
            "compensation_scope": "project",
        }],
    }
    atomic_create(OUTPUT, (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({"ok": True, "output": str(OUTPUT), "target_count": len(real_targets)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
