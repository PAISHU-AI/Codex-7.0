#!/usr/bin/env python3
"""Validate a PAISHU investment evidence ledger without network access."""

import argparse
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


def decimal_value(raw):
    try:
        return Decimal(str(raw).replace(",", ""))
    except (InvalidOperation, AttributeError) as exc:
        raise ValueError(f"invalid decimal value: {raw}") from exc


def relative_pct(left: Decimal, right: Decimal) -> Decimal:
    if left == 0:
        return Decimal("0") if right == 0 else Decimal("Infinity")
    return abs(left - right) / abs(left) * Decimal("100")


def validate(payload: dict, warn_pct=Decimal("1"), block_pct=Decimal("5")) -> dict:
    errors = []
    warnings = []
    if payload.get("schema") != "paishu-investment-evidence-ledger/v1":
        errors.append("unsupported or missing schema")
    for field in ("company", "security", "cutoff_date", "source_sufficiency", "metrics"):
        if field not in payload:
            errors.append(f"missing top-level field: {field}")
    if payload.get("source_sufficiency") not in {"A", "B", "C"}:
        errors.append("source_sufficiency must be A, B, or C")
    try:
        cutoff = date.fromisoformat(payload.get("cutoff_date", ""))
        if cutoff > date.today():
            errors.append("cutoff_date cannot be in the future")
    except ValueError:
        errors.append("cutoff_date must be ISO YYYY-MM-DD")

    metrics = payload.get("metrics", [])
    if not isinstance(metrics, list) or not metrics:
        errors.append("metrics must be a non-empty list")
        metrics = []
    seen = set()
    for index, metric in enumerate(metrics):
        prefix = f"metric[{index}]"
        metric_id = metric.get("id")
        if not metric_id or metric_id in seen:
            errors.append(f"{prefix}: id is missing or duplicated")
        seen.add(metric_id)
        for field in ("label", "period", "currency", "unit", "accounting_basis"):
            if not metric.get(field):
                errors.append(f"{prefix}: missing {field}")
        primary = metric.get("primary")
        secondary = metric.get("secondary")
        if metric.get("material") is True and (not isinstance(primary, dict) or not isinstance(secondary, dict)):
            errors.append(f"{prefix}: material metric requires primary and secondary sources")
            continue
        if not isinstance(primary, dict) or not isinstance(secondary, dict):
            warnings.append(f"{prefix}: non-material metric lacks two-source evidence")
            continue
        for side_name, side in (("primary", primary), ("secondary", secondary)):
            for field in ("source_id", "source_class", "value", "retrieved_at"):
                if not side.get(field):
                    errors.append(f"{prefix}.{side_name}: missing {field}")
            try:
                date.fromisoformat(side.get("retrieved_at", ""))
            except ValueError:
                errors.append(f"{prefix}.{side_name}: retrieved_at must be ISO YYYY-MM-DD")
        if primary.get("source_id") == secondary.get("source_id"):
            errors.append(f"{prefix}: source IDs are not independent")
        if primary.get("source_class") == secondary.get("source_class") == "aggregator_same_upstream":
            errors.append(f"{prefix}: sources declare the same upstream aggregator")
        try:
            deviation = relative_pct(decimal_value(primary.get("value")), decimal_value(secondary.get("value")))
            if deviation > block_pct:
                errors.append(f"{prefix}: source deviation {deviation:.4f}% exceeds block threshold")
            elif deviation > warn_pct:
                warnings.append(f"{prefix}: source deviation {deviation:.4f}% exceeds warning threshold")
        except ValueError as exc:
            errors.append(f"{prefix}: {exc}")

    verdict = "block" if errors else ("revise" if warnings or payload.get("source_sufficiency") != "A" else "pass")
    return {"schema": "paishu-investment-evidence-ledger-validation/v1", "verdict": verdict, "errors": errors, "warnings": warnings}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--warn-pct", type=Decimal, default=Decimal("1"))
    parser.add_argument("--block-pct", type=Decimal, default=Decimal("5"))
    args = parser.parse_args()
    if args.warn_pct < 0 or args.block_pct < args.warn_pct:
        raise SystemExit("invalid thresholds")
    payload = json.loads(args.ledger.read_text(encoding="utf-8"))
    result = validate(payload, args.warn_pct, args.block_pct)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if result["verdict"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
