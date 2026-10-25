#!/usr/bin/env python3
"""Build redacted manual task results for the V3 STATUS/AUDIT queue."""

from __future__ import annotations

import json
from pathlib import Path


STAGING = Path(__file__).resolve().parent
OUTPUT = STAGING / "v3-results"


SUMMARIES = {
    "AUDIT-PREFLIGHT": "Frozen the fresh V3 evidence-only audit boundary, Canonical Portable authority, isolated audit output, 16-target staging scope, and explicit exclusions. No governed target or runtime surface was modified.",
    "AUDIT-AUTOMATION-SCRIPTS": "Reviewed the V3 generator and validators as isolated staging tools. They expose no provider, Live, Current, Host-memory, install, cleanup, or target-apply authority.",
    "AUDIT-TOOLS-APPS": "Recorded capability classes separately from current Host availability. V3 stores no model, credential, plugin, app, or provider availability as a durable prompt fact.",
    "AUDIT-G01": "V3 defines a non-empty absolute CODEX_HOME contract, an unset home fallback, explicit empty/relative failure, and a Live manifest path below the runtime root. Workspace fallback is forbidden.",
    "AUDIT-G02": "The V3 runtime prompt is thin and keeps pre-routing authority, safety, routing, privacy, and acceptance invariants while moving mutable facts to the canonical manifest.",
    "AUDIT-G03": "V3 preserves the V6 bootstrap body and changelog in a cold historical reference, appends rather than rewrites the role-mesh history, and keeps one owner per rule ID.",
    "AUDIT-G04": "The existing 16-role visible mesh and 12 Executive Owner distinction remain intact. V7 adds a current title marker without rewriting the 2026-07-20 V6 entry.",
    "AUDIT-G05": "V3 retains yonghu-preferences, adds a canonical Portable manifest and cold V6 bootstrap history, and creates no absent zhuluyou, installer, or Skill claim.",
    "AUDIT-G06": "All five pre-Skill gates bind existing policy or registry entrypoints; current routing golden controls remain the behavior baseline and direct Skill bypass remains forbidden.",
    "AUDIT-G07": "The active communication-style file is not a V3 target, so identity, visualization-first behavior, progress reporting, human-voice rules, and fixed ending remain unchanged.",
    "AUDIT-G08": "V3 neither reads private sessions nor writes, restores, unions, promotes, or reclassifies Host memory. Existing memory differences remain manual-check evidence.",
    "AUDIT-G09": "Project-specific facts remain outside the global prompt. V3 writes only isolated staging, Queue, and audit evidence in this planning transaction.",
    "AUDIT-G10": "Knowledge, content grounding, and vector workflows remain conditional cold paths; V3 performs no ingest, retrieval, embedding, or knowledge mutation.",
    "AUDIT-G11": "Manifest expectations are distinct from live capability discovery. Missing models, tools, plugins, apps, credentials, or providers remain unavailable/manual_check rather than prompt-defined pass.",
    "AUDIT-G12": "V3 adds resolver, missing-policy, owner-conflict, gate-order, fresh-Host, dead-reference, hot-closure, registered-closure, and prompt-budget validation with negative tests.",
    "AUDIT-G13": "Authorization, untrusted-input, secrets, memory, deletion, external-write, platform-permission, and fail-closed manifest rules remain hot or mandatory and cannot be Skill-only.",
    "AUDIT-G14": "The canonical manifest lives in Portable and specifies a CODEX_HOME-derived Live lookup. Promotion, Live mirror, fresh-session discovery, restore, and Current remain separate later gates.",
    "AUDIT-G15": "V3 is staged only. All 16 actual targets, Live, Current, Host memory, provider, permissions, installation, cleanup, and deletion remain unchanged.",
    "AUDIT-SYNTHESIZE": "Synthesized 15/15 V3 domains. Six prior acceptance defects are corrected in staging; one atomic implementation Finding remains approval-required and all delivery surfaces remain excluded.",
}


def write_result(task_id: str, summary: str) -> None:
    payload = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "evidence_refs": [
            "payload-v3-validator:pass",
            "root-v2-acceptance-failure-sha256:7aa6ac81eb7a5f051699e86e8e7ce0b40dfe06b54735e02d400f2e952c5524f8",
        ],
        "redacted_summary": summary,
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    (OUTPUT / f"{task_id}.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main() -> int:
    OUTPUT.mkdir(exist_ok=True)
    for task_id, summary in SUMMARIES.items():
        path = OUTPUT / f"{task_id}.json"
        if path.exists() and task_id not in {"AUDIT-PREFLIGHT"}:
            raise SystemExit(f"refusing to overwrite existing result: {path.name}")
        write_result(task_id, summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
