#!/usr/bin/env python3
"""Run the frozen static forward-evaluation rubric against baseline and candidate."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def corpus_text(folder: Path) -> str:
    chunks = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".md", ".json", ".yaml", ".yml"}:
            chunks.append(path.read_text(encoding="utf-8").lower())
    return "\n".join(chunks)


def tree_hash(folder: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        digest.update(path.relative_to(folder).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return "sha256:" + digest.hexdigest()


def score(folder: Path, cases: list[dict]) -> dict:
    text = corpus_text(folder)
    rows = []
    for case in cases:
        missing = [token for token in case["required_tokens"] if token.lower() not in text]
        rows.append({"case_id": case["case_id"], "score": 0 if missing else 1, "missing_tokens": missing})
    value = sum(row["score"] for row in rows) / len(rows)
    return {"folder_hash": tree_hash(folder), "score": value, "cases": rows}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--rubric", type=Path, required=True)
    args = parser.parse_args()
    rubric = json.loads(args.rubric.read_text(encoding="utf-8"))
    baseline = score(args.baseline.resolve(), rubric["cases"])
    candidate = score(args.candidate.resolve(), rubric["cases"])
    result = {
        "schema_version": "business-format-strategy-workbench/evaluation-result-v1",
        "rubric_hash": "sha256:" + hashlib.sha256(args.rubric.read_bytes()).hexdigest(),
        "baseline": baseline,
        "candidate": candidate,
        "gain": candidate["score"] - baseline["score"],
        "minimum_effect": 0.15,
        "pass": candidate["score"] >= 0.85 and candidate["score"] - baseline["score"] > 0.15,
        "note": "Static contract coverage only; it does not prove business outcomes or future model behavior."
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
