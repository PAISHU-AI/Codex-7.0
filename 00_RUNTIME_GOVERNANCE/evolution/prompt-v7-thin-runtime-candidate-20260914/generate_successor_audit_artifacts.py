#!/usr/bin/env python3
"""Generate the fresh successor audit with one atomic implementation writer."""

from __future__ import annotations

import importlib.util
from pathlib import Path


STAGING = Path(__file__).resolve().parent
SOURCE = STAGING / "generate_audit_artifacts.py"
PROJECT = STAGING.parents[2]


def main() -> int:
    spec = importlib.util.spec_from_file_location("v7_audit_generator", SOURCE)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load audit generator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-successor.json"
    module.OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-055000"
    module.AUDIT_ID = "audit-20260914-055000"
    diagnostics = []
    for finding in module.FINDINGS:
        row = dict(finding)
        row["action_class"] = "manual_only"
        row["recommended_fix"] = "Retain as diagnostic evidence; closure is owned by G02-V7-ATOMIC-IMPLEMENTATION."
        row["verification"] = "The atomic implementation Finding closes this diagnostic condition without a separate writer."
        diagnostics.append(row)
    atomic = {
        "id": "G02-V7-ATOMIC-IMPLEMENTATION",
        "domain": "G02",
        "severity": "high",
        "status": "open",
        "scope": "global-runtime",
        "risk": "V7 cannot be promoted until the complete 16-file source transaction is staged and verified as one writer.",
        "root_cause": "The predecessor plan split shared files across six approval-required Findings.",
        "recommended_fix": "Apply one atomic, plan-bound 16-target source transaction after all candidate payload and validation gates pass.",
        "action_class": "approval_required",
        "owner": "rule-governor",
        "verification": "All 16 post-hashes, prompt and manifest validators, routing goldens, dependency closure, context-size proxy, behavior accounting, and post-audit pass.",
    }
    module.FINDINGS = diagnostics + [atomic]
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())

