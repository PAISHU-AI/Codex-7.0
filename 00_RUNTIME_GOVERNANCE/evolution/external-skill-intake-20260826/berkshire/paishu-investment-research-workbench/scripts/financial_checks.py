#!/usr/bin/env python3
"""Offline exact-decimal checks for the PAISHU investment research candidate."""

import argparse
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext


def number(raw: str) -> Decimal:
    try:
        return Decimal(str(raw).replace(",", ""))
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError(f"invalid decimal: {raw}") from exc


def pct_difference(left: Decimal, right: Decimal) -> Decimal:
    if left == 0:
        return Decimal("0") if right == 0 else Decimal("Infinity")
    return abs(left - right) / abs(left) * Decimal("100")


def emit(payload: dict) -> None:
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2))


def market_cap(args: argparse.Namespace) -> int:
    calculated = args.price * args.shares
    deviation = pct_difference(args.reported, calculated)
    status = "pass" if deviation <= args.warn_pct else "revise"
    if deviation > args.block_pct:
        status = "block"
    emit({
        "check": "market_cap",
        "status": status,
        "price": str(args.price),
        "shares": str(args.shares),
        "calculated": str(calculated),
        "reported": str(args.reported),
        "deviation_pct": str(deviation.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)),
    })
    return 0 if status == "pass" else 2


def reconcile(args: argparse.Namespace) -> int:
    raw = json.loads(args.values)
    if not isinstance(raw, dict) or len(raw) < 2:
        raise SystemExit("--values must be a JSON object with at least two independent sources")
    values = {key: number(value) for key, value in raw.items()}
    ordered = sorted(values.values())
    mid = len(ordered) // 2
    reference = ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / Decimal("2")
    deviations = {key: pct_difference(reference, value) for key, value in values.items()}
    maximum = max(deviations.values())
    status = "pass" if maximum <= args.warn_pct else "revise"
    if maximum > args.block_pct:
        status = "block"
    emit({
        "check": "source_reconciliation",
        "status": status,
        "reference_median": str(reference),
        "values": {key: str(value) for key, value in values.items()},
        "deviation_pct": {key: str(value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)) for key, value in deviations.items()},
    })
    return 0 if status == "pass" else 2


def percent_change(args: argparse.Namespace) -> int:
    if args.old == 0:
        raise SystemExit("--old cannot be zero")
    with localcontext() as context:
        context.prec = 28
        change = (args.new - args.old) / abs(args.old) * Decimal("100")
    emit({
        "check": "percent_change",
        "status": "pass",
        "old": str(args.old),
        "new": str(args.new),
        "change_pct": str(change.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)),
    })
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser()
    sub = root.add_subparsers(dest="command", required=True)

    cap = sub.add_parser("market-cap")
    cap.add_argument("--price", required=True, type=number)
    cap.add_argument("--shares", required=True, type=number)
    cap.add_argument("--reported", required=True, type=number)
    cap.add_argument("--warn-pct", type=number, default=Decimal("1"))
    cap.add_argument("--block-pct", type=number, default=Decimal("5"))
    cap.set_defaults(handler=market_cap)

    rec = sub.add_parser("reconcile")
    rec.add_argument("--values", required=True)
    rec.add_argument("--warn-pct", type=number, default=Decimal("1"))
    rec.add_argument("--block-pct", type=number, default=Decimal("5"))
    rec.set_defaults(handler=reconcile)

    change = sub.add_parser("percent-change")
    change.add_argument("--old", required=True, type=number)
    change.add_argument("--new", required=True, type=number)
    change.set_defaults(handler=percent_change)
    return root


def main() -> int:
    args = parser().parse_args()
    if hasattr(args, "warn_pct") and args.warn_pct < 0:
        raise SystemExit("thresholds must be non-negative")
    if hasattr(args, "block_pct") and args.block_pct < args.warn_pct:
        raise SystemExit("--block-pct must be greater than or equal to --warn-pct")
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
