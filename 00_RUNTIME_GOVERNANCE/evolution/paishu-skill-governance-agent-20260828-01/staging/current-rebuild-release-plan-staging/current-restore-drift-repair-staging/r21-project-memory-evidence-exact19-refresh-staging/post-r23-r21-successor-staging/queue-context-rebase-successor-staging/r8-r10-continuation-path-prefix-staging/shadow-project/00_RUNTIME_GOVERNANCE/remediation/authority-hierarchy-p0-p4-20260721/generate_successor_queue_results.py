#!/usr/bin/env python3
"""Generate redacted A1 result files for the fresh successor audit."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path


SUMMARIES = {
    "AUDIT-PREFLIGHT": "The fresh audit is bounded to the current workspace, the superseded rev99 source lineage, and isolated audit/candidate outputs. It grants no Portable, Live, Current, or memory mutation.",
    "AUDIT-AUTOMATION-SCRIPTS": "Allowlisted audit handlers are present and fixed; active validator and package-builder consumers still require candidate-only contract updates before release.",
    "AUDIT-TOOLS-APPS": "No provider, App, MCP, external executor, background process, or raw conversation export was invoked; tool evidence is local and redacted.",
    "AUDIT-G01": "Portable remains the sole canonical runtime source, but the canonical source is intentionally unchanged and cross-layer parity is not release-ready.",
    "AUDIT-G02": "The first candidate omitted active code, Agent metadata, user-skill, and documentation consumers, so authority and version-contract convergence is not yet proven.",
    "AUDIT-G03": "Project rules express the intended V6.0 model, while active governance summaries still carry stale task-count, route, authority, or Cleaner wording.",
    "AUDIT-G04": "The role mesh exists, but its active staged consumer still states two allowed routes and must converge on the sole PAISHU Source Route.",
    "AUDIT-G05": "The canonical route validator recognizes PAISHU Source Route; staged active consumers must retain compatibility groups without presenting them as routes.",
    "AUDIT-G06": "The CEO carrier remains structurally loadable, but the staged TOML task count, delegation wording, and source-attribution owner count are stale.",
    "AUDIT-G07": "Preference bootstrap remains available; no preference or durable-memory mutation is authorized in this transaction.",
    "AUDIT-G08": "Durable-memory union and post-fresh settlement remain a real manual blocker and are excluded from this candidate-only remediation.",
    "AUDIT-G09": "Append-only project evidence and the derived graph contain stale source hashes; historical rows must not be rewritten and require later invalidation/replacement bindings.",
    "AUDIT-G10": "Registered knowledge-root discovery remains read-only; the active graph index needs wording convergence without ingest or vector mutation.",
    "AUDIT-G11": "Fresh-session CEO and Cleaner discovery is intentionally pending until a separately authorized A4 Live synchronization.",
    "AUDIT-G12": "The first candidate migrated core Cleaner files but left active audit, package, routing, and documentation consumers on P0-P3 or scan-report-v1 semantics.",
    "AUDIT-G13": "No secret-bearing output or external data transfer occurred; all durable Queue evidence remains redacted and local.",
    "AUDIT-G14": "Restore readiness cannot establish release closure while memory settlement and the replacement Current remain pending.",
    "AUDIT-G15": "Live and Current are stale derived surfaces and remain explicitly outside this A3 candidate-only transaction.",
    "AUDIT-SYNTHESIZE": "The fresh audit retains six stable findings and expands the G02/G12 target surface to all necessary active consumers; G08, G11, G15, and G09 remain honest downstream/manual gates.",
    "AUDIT-GENERATE-ARTIFACTS": "Seven canonical audit artifacts were generated in the fresh isolated audit directory from current read-only evidence and the expanded semantic review.",
}


def write_private(path: Path, value: dict[str, object]) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.link(name, path, follow_symlinks=False)
    finally:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--audit-id", required=True)
    args = parser.parse_args()
    for task_id, summary in SUMMARIES.items():
        write_private(args.output_dir.resolve() / f"{task_id}.json", {
            "schema_version": "paishu-ceo-agent/task-result-v1",
            "task_id": task_id,
            "outcome": "SUCCEEDED",
            "redacted_summary": summary,
            "evidence_refs": [
                f"audit:{args.audit_id}",
                "source-queue:queue-1993f9571d3e6f8dd08cd68e:rev99:superseded",
                "candidate-boundary:A3-isolated-only",
            ],
            "runtime_mutation": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        })
    print(json.dumps({"ok": True, "created": len(SUMMARIES)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
