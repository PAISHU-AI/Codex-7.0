#!/usr/bin/env python3
"""Deterministic unit-economics calculator for commerce advertising.

Input is JSON. Percentages are decimals (0.15 = 15%). This tool models expected
order economics and does not reproduce any platform's attribution logic.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

REQUIRED = [
    "gross_revenue_per_order",
    "refund_rate",
    "seller_discount_per_order",
    "cogs_per_order",
    "platform_fee_rate",
    "payment_fee_rate",
    "affiliate_commission_rate",
    "shipping_per_order",
    "fulfillment_per_order",
    "other_variable_cost_per_order",
]


def _number(data: dict, key: str) -> float:
    if key not in data:
        raise ValueError(f"Missing required field: {key}")
    value = data[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{key} must be a number")
    return float(value)


def calculate(data: dict) -> dict:
    values = {key: _number(data, key) for key in REQUIRED}
    g = values["gross_revenue_per_order"]
    if g <= 0:
        raise ValueError("gross_revenue_per_order must be > 0")
    for key in ["refund_rate", "platform_fee_rate", "payment_fee_rate", "affiliate_commission_rate"]:
        if not 0 <= values[key] <= 1:
            raise ValueError(f"{key} must be between 0 and 1")
    for key, value in values.items():
        if key not in {"refund_rate", "platform_fee_rate", "payment_fee_rate", "affiliate_commission_rate"} and value < 0:
            raise ValueError(f"{key} must be >= 0")

    target_profit = data.get("target_profit_per_order", 0)
    if isinstance(target_profit, bool) or not isinstance(target_profit, (int, float)):
        raise ValueError("target_profit_per_order must be a number")
    target_profit = float(target_profit)

    net_revenue = g * (1 - values["refund_rate"]) - values["seller_discount_per_order"]
    if net_revenue < 0:
        raise ValueError("Expected net revenue is negative; check refund/discount assumptions")
    rate_sum = (
        values["platform_fee_rate"]
        + values["payment_fee_rate"]
        + values["affiliate_commission_rate"]
    )
    rate_cost = net_revenue * rate_sum
    fixed_variable_cost = (
        values["cogs_per_order"]
        + values["shipping_per_order"]
        + values["fulfillment_per_order"]
        + values["other_variable_cost_per_order"]
    )
    pre_ad_contribution = net_revenue - rate_cost - fixed_variable_cost
    break_even_cpa = max(pre_ad_contribution, 0.0)
    allowed_cpa = pre_ad_contribution - target_profit

    def safe_ratio(numerator: float, denominator: float):
        return None if denominator <= 0 else numerator / denominator

    return {
        "expected_net_revenue_per_order": round(net_revenue, 6),
        "rate_based_cost_per_order": round(rate_cost, 6),
        "fixed_variable_cost_per_order": round(fixed_variable_cost, 6),
        "pre_ad_contribution_per_order": round(pre_ad_contribution, 6),
        "break_even_cpa_cpo": round(break_even_cpa, 6),
        "break_even_ad_cost_rate_on_gross_revenue": None if break_even_cpa <= 0 else round(break_even_cpa / g, 6),
        "break_even_roas_on_gross_revenue": None if break_even_cpa <= 0 else round(g / break_even_cpa, 6),
        "target_profit_per_order": round(target_profit, 6),
        "allowed_cpa_for_target_profit": round(allowed_cpa, 6),
        "required_roas_for_target_profit": None if allowed_cpa <= 0 else round(g / allowed_cpa, 6),
        "profitability_possible_before_ads": pre_ad_contribution > 0,
        "target_profit_feasible_before_ads": allowed_cpa > 0,
        "model_note": "Financial unit-economics model only; platform attribution definitions may differ."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Top-level JSON must be an object")
        print(json.dumps(calculate(data), ensure_ascii=False, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
