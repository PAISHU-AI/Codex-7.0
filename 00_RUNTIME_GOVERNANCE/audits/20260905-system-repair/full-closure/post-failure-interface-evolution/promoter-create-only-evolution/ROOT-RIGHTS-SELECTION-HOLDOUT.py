#!/usr/bin/env python3
"""Independent actual-tree holdout for the isolated rights-selection candidate."""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile


PROJECT = Path(__file__).resolve().parents[6]
CANDIDATE = Path(__file__).with_name("rights-selection-rebase-candidate") / "scripts" / "rights_source_selection.py"
SPEC = importlib.util.spec_from_file_location("root_holdout_rights_selection", CANDIDATE)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def expect_failure(label: str, callback) -> dict[str, object]:
    try:
        callback()
    except (OSError, ValueError) as exc:
        return {"case": label, "passed": True, "error": str(exc)}
    return {"case": label, "passed": False, "error": "unexpected_success"}


def main() -> int:
    frozen = json.loads((PROJECT / MODULE.FREEZE_PATH).read_text(encoding="utf-8"))
    now = dt.datetime.now(dt.timezone.utc)
    policy = {
        "schema_version": "paishu/rights-source-selection-v1",
        "project_root": str(PROJECT),
        "canonical_skill_root": str(PROJECT / "portable-runtime/.codex/skills"),
        "scope": "current-and-public-delivery",
        "decision": "exclude_pending_rights",
        "excluded": frozen["excluded_trees"],
        "raw_portable_count": 340,
        "selected_skill_count": 337,
        "selected_source_inventory_sha256": MODULE.sha(MODULE.packed(MODULE.selected_inventory(PROJECT))),
        "source_review_manifest_sha256": hashlib.sha256((PROJECT / MODULE.REVIEW).read_bytes()).hexdigest(),
        "root_decision_sha256": MODULE.FREEZE,
        "issued_at": (now - dt.timedelta(minutes=1)).isoformat(),
        "expires_at": (now + dt.timedelta(hours=1)).isoformat(),
        "mutation_authority": False,
    }
    results: list[dict[str, object]] = []
    audit_root = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="root-rights-holdout-", dir=audit_root) as temporary:
        policy_path = Path(temporary) / "policy.json"

        def save(value: dict[str, object]) -> str:
            raw = MODULE.packed(value)
            policy_path.write_bytes(raw)
            return hashlib.sha256(raw).hexdigest()

        digest = save(policy)
        selected = MODULE.Selection(PROJECT, policy_path, digest)
        parity = selected.parity()
        results.append({
            "case": "actual_tree_selected_parity",
            "passed": parity == {
                "raw_portable_count": 340,
                "live_count": 340,
                "raw_skill_parity": True,
                "selected_skill_count": 337,
                "selected_live_count": 337,
                "selected_skill_parity": True,
                "exclusion_rights": "unknown",
            },
            "observed": parity,
        })

        results.append(expect_failure(
            "external_digest_mismatch",
            lambda: MODULE.Selection(PROJECT, policy_path, "0" * 64),
        ))

        fourth = dict(policy)
        fourth["excluded"] = [*policy["excluded"], policy["excluded"][0]]
        fourth_digest = save(fourth)
        results.append(expect_failure(
            "fourth_exclusion_rejected",
            lambda: MODULE.Selection(PROJECT, policy_path, fourth_digest),
        ))

        stale = dict(policy)
        stale["selected_source_inventory_sha256"] = "0" * 64
        stale_digest = save(stale)
        results.append(expect_failure(
            "selected_inventory_drift_rejected",
            lambda: MODULE.Selection(PROJECT, policy_path, stale_digest),
        ))

        expired = dict(policy)
        expired["expires_at"] = "2000-01-01T00:00:00+00:00"
        expired_digest = save(expired)
        results.append(expect_failure(
            "expired_policy_rejected",
            lambda: MODULE.Selection(PROJECT, policy_path, expired_digest),
        ))

    outcome = {
        "schema": "root-rights-selection-holdout-v1",
        "candidate_sha256": hashlib.sha256(CANDIDATE.read_bytes()).hexdigest(),
        "cases": results,
        "passed": sum(row["passed"] is True for row in results),
        "total": len(results),
    }
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    return 0 if outcome["passed"] == outcome["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
