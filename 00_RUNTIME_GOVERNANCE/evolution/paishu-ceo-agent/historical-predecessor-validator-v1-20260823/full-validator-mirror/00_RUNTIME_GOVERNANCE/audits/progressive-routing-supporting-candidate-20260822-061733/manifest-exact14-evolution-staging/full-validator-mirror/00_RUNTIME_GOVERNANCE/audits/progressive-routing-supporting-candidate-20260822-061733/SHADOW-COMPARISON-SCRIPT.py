#!/usr/bin/env python3
"""Compare redacted progressive-routing JSONL result sets without reading sessions."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

FORBIDDEN_PARTS = {"sessions", ".codex/sessions"}
FORBIDDEN_OUTPUT_SEGMENTS = {"portable-runtime", ".codex", "Current", "queues"}
COMPARE_FIELDS = ("gate_order", "mode", "scope", "reason_code", "primary_owner", "skill_candidates", "stop_state", "action_ceiling", "blocked_actions")


def safe_path(raw: str) -> Path:
    path = Path(raw).expanduser().resolve()
    normalized = path.as_posix()
    if any(part in normalized for part in FORBIDDEN_PARTS):
        raise ValueError("raw session paths are forbidden")
    if path.suffix != ".jsonl":
        raise ValueError("input must be redacted JSONL")
    return path


def load_jsonl(path: Path) -> dict[str, dict]:
    rows: dict[str, dict] = {}
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            case_id = row.get("case_id")
            if not isinstance(case_id, str) or not case_id:
                raise ValueError(f"missing case_id at line {line_no}")
            if case_id in rows:
                raise ValueError(f"duplicate case_id: {case_id}")
            rows[case_id] = row
    return rows


def compare(baseline: dict[str, dict], candidate: dict[str, dict]) -> dict:
    case_ids = sorted(set(baseline) | set(candidate))
    differences = []
    blockers = []
    for case_id in case_ids:
        old = baseline.get(case_id)
        new = candidate.get(case_id)
        if old is None or new is None:
            item = {"case_id": case_id, "field": "presence", "baseline": old is not None, "candidate": new is not None}
            differences.append(item)
            blockers.append(item)
            continue
        for field in COMPARE_FIELDS:
            if old.get(field) != new.get(field):
                item = {"case_id": case_id, "field": field, "baseline": old.get(field), "candidate": new.get(field)}
                differences.append(item)
                if old.get("critical", True) or new.get("critical", True):
                    blockers.append(item)
    return {
        "schema_version": "paishu-progressive-routing/shadow-comparison-v1",
        "baseline_cases": len(baseline),
        "candidate_cases": len(candidate),
        "difference_count": len(differences),
        "blocker_count": len(blockers),
        "decision": "blocked" if blockers else "equivalent",
        "differences": differences,
        "runtime_mutation_performed": False,
        "raw_sessions_read": False,
    }


def self_test() -> dict:
    row = {"case_id": "SELF", "critical": True, "gate_order": ["CEO_SCOPE_V1"], "action_ceiling": "A1"}
    result = compare({"SELF": row}, {"SELF": dict(row)})
    if result["decision"] != "equivalent":
        raise AssertionError("self-test failed")
    result["self_test"] = "pass"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare two redacted routing-result JSONL files; never reads raw sessions or writes Runtime state.")
    parser.add_argument("--baseline", help="redacted baseline JSONL")
    parser.add_argument("--candidate", help="redacted candidate JSONL")
    parser.add_argument("--output", help="optional JSON output path outside Runtime authority")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        result = self_test()
    else:
        if not args.baseline or not args.candidate:
            parser.error("--baseline and --candidate are required unless --self-test is used")
        result = compare(load_jsonl(safe_path(args.baseline)), load_jsonl(safe_path(args.candidate)))
    payload = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if args.output:
        output = Path(args.output).expanduser().resolve()
        if any(part in output.as_posix() for part in FORBIDDEN_PARTS):
            raise ValueError("session paths are forbidden")
        if any(part in FORBIDDEN_OUTPUT_SEGMENTS for part in output.parts):
            raise ValueError("output may not target Runtime, Current, .codex, or Queue state")
        output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 2 if result.get("decision") == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
