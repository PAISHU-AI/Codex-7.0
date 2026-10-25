#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
MEMORY_STAGING = PROJECT / "memory_staging/post-delivery"


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", text).strip("-")
    return slug[:48] or "delivery"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create one mutation-authority=false post-delivery memory proposal "
            "under project staging; never write Canonical Portable or Live memory."
        )
    )
    parser.add_argument("--title", required=True, help="Delivery title.")
    parser.add_argument("--summary", required=True, help="What was delivered.")
    parser.add_argument("--deliverable", action="append", default=[], help="Delivered file/path/link. Can be repeated.")
    parser.add_argument("--validation", action="append", default=[], help="Validation performed. Can be repeated.")
    parser.add_argument("--memory", default="", help="Durable memory/update to preserve for future runs.")
    return parser.parse_args()


def build_note(args: argparse.Namespace, timestamp: str) -> str:
    deliverables = "\n".join(f"- {item}" for item in args.deliverable) or "- Not specified"
    validations = "\n".join(f"- {item}" for item in args.validation) or "- Not specified"
    memory = args.memory.strip() or "No durable cross-session memory requested beyond this delivery record."
    return f"""# Post-Delivery Memory Proposal: {args.title}

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

{timestamp}

## Summary

{args.summary}

## Deliverables

{deliverables}

## Validation

{validations}

## Durable Memory

{memory}
"""


def write_note(root: Path, filename: str, text: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink() or not root.is_dir() or PROJECT.resolve() not in root.resolve().parents:
        raise RuntimeError("unsafe memory proposal staging root")
    path = root / filename
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    return path


def main() -> None:
    args = parse_args()
    now = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    filename = f"{now}-{slugify(args.title)}.md"
    note = build_note(args, now)

    staged = write_note(MEMORY_STAGING, filename, note)
    print(f"memory_proposal={staged}")
    print("mutation_authority=false")
    print("portable_promotion=pending_exact_a3")
    print("live_mirror=pending_portable_to_live_a4")


if __name__ == "__main__":
    main()
