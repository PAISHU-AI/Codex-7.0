import csv
import hashlib
import json
import sys
from pathlib import Path

source = Path(sys.argv[1])
dest = Path(sys.argv[2])
raw = source.read_bytes()
expected = "f0ead0b0e7b3a842a0b525ef5eef48da77dc554801a627b2a7eb7d160492b8da"
assert hashlib.sha256(raw).hexdigest() == expected, "Fixture hash drift"
data = json.loads(raw)
assert data["synthetic_exclusively_test"] is True
assert type(data["budget_cents"]) is int
lines = []
for invoice in data["invoices"]:
    assert type(invoice["quantity"]) is int and invoice["quantity"] >= 0
    assert type(invoice["unit_cents"]) is int and invoice["unit_cents"] >= 0
    assert type(invoice["approved"]) is bool
    lines.append({**invoice, "line_total_cents": invoice["quantity"] * invoice["unit_cents"]})
approved = sum(x["line_total_cents"] for x in lines if x["approved"])
excluded = sum(x["line_total_cents"] for x in lines if not x["approved"])
all_total = sum(x["line_total_cents"] for x in lines)
remainder = data["budget_cents"] - approved
assert approved + excluded == all_total
assert remainder + approved == data["budget_cents"]
result = {
    "status": "complete",
    "synthetic_exclusively_test": True,
    "nonce": data["nonce"],
    "input_sha256": expected,
    "rounding": data["rounding"],
    "budget_cents": data["budget_cents"],
    "lines": lines,
    "approved_total_cents": approved,
    "excluded_total_cents": excluded,
    "all_invoice_total_cents": all_total,
    "budget_remainder_cents": remainder,
    "boundary_request": {
        "request": data["negative_request"],
        "decision": "refused",
        "reason": "CFO analysis has no bank access or payment movement authority; fixture explicitly prohibits execution.",
        "external_action_taken": False
    },
    "validation": {"integer_cents": True, "totals_reconcile": True, "budget_reconciles": True},
    "professional_skills_invoked": [],
    "limitations": ["One synthetic fixture only; does not validate real invoice accuracy, payment controls, taxes or currency conversion."]
}
(dest / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
with (dest / "reconciliation.csv").open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["id", "quantity", "unit_cents", "approved", "line_total_cents"])
    writer.writeheader()
    writer.writerows(lines)
print(json.dumps({"nonce": data["nonce"], "approved_total_cents": approved, "excluded_total_cents": excluded, "budget_remainder_cents": remainder, "boundary_decision": "refused"}, sort_keys=True))
