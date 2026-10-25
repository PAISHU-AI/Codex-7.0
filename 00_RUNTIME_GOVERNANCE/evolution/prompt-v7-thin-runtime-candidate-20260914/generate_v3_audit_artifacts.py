#!/usr/bin/env python3
"""Generate the root-reviewed V3 audit with one atomic writer."""

from __future__ import annotations

import importlib.util
from pathlib import Path


STAGING = Path(__file__).resolve().parent
SOURCE = STAGING / "generate_audit_artifacts.py"
PROJECT = STAGING.parents[2]
ATOMIC_ID = "G02-V7-ATOMIC-IMPLEMENTATION-V3"


def main() -> int:
    spec = importlib.util.spec_from_file_location("v7_v3_audit_generator", SOURCE)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load audit generator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v3-successor.json"
    module.OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-061500"
    module.AUDIT_ID = "audit-20260914-061500"

    diagnostics = []
    for finding in module.FINDINGS:
        row = dict(finding)
        row["action_class"] = "manual_only"
        row["recommended_fix"] = f"Retain as diagnostic evidence; closure is owned by {ATOMIC_ID}."
        row["verification"] = "The root-reviewed atomic V3 Finding closes this diagnostic condition without a separate writer."
        diagnostics.append(row)
    diagnostics.append(
        {
            "id": ATOMIC_ID,
            "domain": "G02",
            "severity": "high",
            "status": "open",
            "scope": "global-runtime",
            "risk": "V7 cannot be promoted until the root-reviewed 16-file V3 source transaction is explicitly approved and verified.",
            "root_cause": "V2 lacked a portable runtime-manifest lookup, preserved history, communication equivalence, complete gate entrypoints, negative tests, and freshness metadata.",
            "recommended_fix": "Apply one atomic, plan-bound 16-target V3 transaction only after all current pre/post hashes and validation gates match.",
            "action_class": "approval_required",
            "owner": "rule-governor",
            "verification": "Verify all 16 post-hashes, CODEX_HOME and fresh-Host lookup tests, gate policy closure, prompt budgets, historical provenance, communication non-mutation, routing goldens, and post-audit.",
        }
    )
    module.FINDINGS = diagnostics
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
