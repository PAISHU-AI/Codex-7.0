#!/usr/bin/env python3
"""Independently verify a bounded G09 candidate against staged target bytes."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
TARGETS = {
    "docs/memory/evidence/index.jsonl",
    "docs/memory/invalidations.jsonl",
    "docs/knowledge/project-graph.json",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def source_hash(candidate: Path, source: str) -> str:
    relative = Path(source)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise ValueError("unsafe source")
    target = (candidate if source in TARGETS else ROOT) / relative
    if not target.is_file() or target.is_symlink():
        raise ValueError("missing or unsafe source")
    return "sha256:" + sha256_file(target)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", required=True, type=Path)
    args = parser.parse_args()
    candidate = args.candidate_root.resolve()
    if not candidate.is_relative_to(ROOT / "00_RUNTIME_GOVERNANCE/remediation") or candidate.is_symlink():
        raise SystemExit("candidate root is outside the remediation boundary")
    evidence = read_jsonl(candidate / "docs/memory/evidence/index.jsonl")
    invalidations = read_jsonl(candidate / "docs/memory/invalidations.jsonl")
    graph = json.loads((candidate / "docs/knowledge/project-graph.json").read_text(encoding="utf-8"))
    invalidated = {str(row.get("target_id", "")) for row in invalidations}
    evidence_errors = 0
    for row in evidence:
        if str(row.get("id", "")) in invalidated:
            continue
        try:
            valid = row.get("source_hash") == source_hash(candidate, str(row.get("source", "")))
        except ValueError:
            valid = False
        if not valid:
            evidence_errors += 1
    graph_errors = 0
    for group in ("nodes", "edges"):
        for row in graph.get(group, []):
            sources = row.get("evidence") if isinstance(row, dict) else None
            try:
                valid = isinstance(sources, list) and len(sources) == 1 and row.get("source_hash") == source_hash(candidate, str(sources[0]))
            except ValueError:
                valid = False
            if not valid:
                graph_errors += 1
    result = {"ok": evidence_errors == 0 and graph_errors == 0, "evidence_errors": evidence_errors, "graph_errors": graph_errors, "evidence_records": len(evidence), "invalidation_records": len(invalidations)}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
